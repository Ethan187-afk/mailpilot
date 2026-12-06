import unittest
from datetime import date
from pathlib import Path

from mailpilot.analyzer import analyze, extract_json, normalize
from mailpilot.config import AgentConfig, load_config
from mailpilot.digest import build_digest
from mailpilot.models import Analysis, Deadline
from mailpilot.reminders import to_ics
from mailpilot.sources import fetch_folder
from mailpilot.store import Store

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "emails"
CATS = AgentConfig().categories


class StubLLM:
    def __init__(self, *replies):
        self.replies, self.calls = list(replies), []

    def complete(self, system, user):
        self.calls.append((system, user))
        return self.replies.pop(0)


class ParseTests(unittest.TestCase):
    def test_folder_source_parses_plain_and_html(self):
        mails = list(fetch_folder(str(EXAMPLES)))
        self.assertEqual(len(mails), 3)
        self.assertIn("15 décembre", mails[0].body)
        self.assertNotIn("<b>", mails[2].body)  # HTML nettoyé
        self.assertIn("-40 %", mails[2].body)
        self.assertTrue(mails[0].key)


class AnalyzerTests(unittest.TestCase):
    def test_extract_json_handles_fences_and_chatter(self):
        self.assertEqual(extract_json('Voici :\n```json\n{"a": 1}\n```'), {"a": 1})
        with self.assertRaises(ValueError):
            extract_json("pas de json")

    def test_normalize_sanitizes_model_output(self):
        a = normalize(
            {"category": "INCONNUE", "priority": 99, "summary": " ok ", "action_required": 1,
             "deadlines": [{"due": "2026-12-15", "description": "payer"},
                           {"due": "pas une date", "description": "x"}, {"description": "sans date"}]},
            CATS,
        )
        self.assertEqual((a.category, a.priority, a.summary), ("autre", 5, "ok"))
        self.assertEqual([d.due for d in a.deadlines], ["2026-12-15"])

    def test_priority_capped_by_category_against_injection(self):
        a = normalize({"category": "newsletter", "priority": 5}, CATS)
        self.assertEqual(a.priority, 2)
        self.assertEqual(normalize({"category": "finance", "priority": 5}, CATS).priority, 5)

    def test_newsletter_never_requires_action(self):
        self.assertFalse(normalize({"category": "newsletter", "action_required": True}, CATS).action_required)
        self.assertTrue(normalize({"category": "finance", "action_required": True}, CATS).action_required)

    def test_prompt_has_calendar_with_weekdays(self):
        from mailpilot.analyzer import build_system_prompt
        sp = build_system_prompt(AgentConfig(), date(2026, 12, 6))
        self.assertIn("dimanche (2026-12-06)", sp.replace("dimanche 2026-12-06", "dimanche (2026-12-06)"))
        self.assertIn("mercredi 2026-12-09", sp)

    def test_retry_once_on_bad_json_then_succeeds(self):
        llm = StubLLM("n'importe quoi", '{"category": "finance", "priority": 4, "summary": "s"}')
        mail = next(fetch_folder(str(EXAMPLES)))
        a = analyze(llm, mail, AgentConfig(), today=date(2026, 12, 6))
        self.assertEqual(a.category, "finance")
        self.assertEqual(len(llm.calls), 2)

    def test_prompt_contains_today_and_injection_guard(self):
        llm = StubLLM('{"category": "finance"}')
        mail = next(fetch_folder(str(EXAMPLES)))
        analyze(llm, mail, AgentConfig(instructions="Mon patron = priorité 5"), today=date(2026, 12, 6))
        system, user = llm.calls[0]
        self.assertIn("2026-12-06", system)
        self.assertIn("DONNÉE", system)
        self.assertIn("Mon patron", system)
        self.assertIn("Facture", user)

    def test_gives_up_after_two_failures(self):
        mail = next(fetch_folder(str(EXAMPLES)))
        with self.assertRaises(ValueError):
            analyze(StubLLM("x", "y"), mail, AgentConfig())


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.mail = next(fetch_folder(str(EXAMPLES)))
        self.analysis = Analysis("finance", 4, "Facture à payer", True,
                                 [Deadline("2026-12-15", "Payer la facture"), Deadline("2026-11-30", "Ancien")])

    def test_dedupe_and_deadline_windows(self):
        self.assertFalse(self.store.seen(self.mail.key))
        self.store.save(self.mail, self.analysis)
        self.store.save(self.mail, self.analysis)  # idempotent
        self.assertTrue(self.store.seen(self.mail.key))
        today = date(2026, 12, 6)
        near = self.store.deadlines(3, today)  # en retard seulement
        self.assertEqual([r["due"] for r in near], ["2026-11-30"])
        far = self.store.deadlines(10, today)
        self.assertEqual([r["due"] for r in far], ["2026-11-30", "2026-12-15"])

    def test_reanalysis_replaces_open_deadlines(self):
        self.store.save(self.mail, self.analysis)
        self.store.save(self.mail, Analysis("finance", 4, "s", True, [Deadline("2026-12-20", "Nouvelle")]))
        dues = [r["due"] for r in self.store.deadlines(30, date(2026, 12, 6))]
        self.assertEqual(dues, ["2026-12-20"])

    def test_mark_done_hides_deadline(self):
        self.store.save(self.mail, self.analysis)
        rows = self.store.deadlines(30, date(2026, 12, 6))
        self.assertTrue(self.store.mark_done(rows[0]["id"]))
        self.assertEqual(len(self.store.deadlines(30, date(2026, 12, 6))), 1)
        self.assertFalse(self.store.mark_done(9999))

    def test_digest_and_ics(self):
        self.store.save(self.mail, self.analysis)
        today = date(2026, 12, 6)
        text = build_digest(self.store.recent(1), self.store.deadlines(10, today), today)
        self.assertIn("EN RETARD", text)
        self.assertIn("Payer la facture", text)
        ics = to_ics(self.store.deadlines(10, today))
        self.assertIn("DTSTART;VALUE=DATE:20261215", ics)
        self.assertTrue(ics.startswith("BEGIN:VCALENDAR") and ics.endswith("END:VCALENDAR\r\n"))


class ReminderTests(unittest.TestCase):
    def test_notification_message(self):
        from mailpilot.notify import build_message
        self.assertIsNone(build_message([]))
        rows = [{"due": "2026-12-01", "description": "A"}, {"due": "2026-12-08", "description": "B"},
                {"due": "2026-12-09", "description": "C"}, {"due": "2026-12-10", "description": "D"}]
        title, text = build_message(rows, date(2026, 12, 6))
        self.assertIn("4 échéance(s), 1 en retard", title)
        self.assertIn("+ 1 autre(s)", text)

    def test_plist_runs_daily_command_at_time(self):
        import plistlib
        from mailpilot.schedule import build_plist
        d = plistlib.loads(build_plist(8, 30, "/x/mailpilot.toml", "/x"))
        self.assertEqual(d["StartCalendarInterval"], {"Hour": 8, "Minute": 30})
        self.assertEqual(d["ProgramArguments"][-3:], ["-c", "/x/mailpilot.toml", "daily"][-3:])
        self.assertEqual(d["ProgramArguments"][-1], "daily")

    def test_priority_cap_leaves_notifications_free(self):
        self.assertEqual(normalize({"category": "notification", "priority": 5}, CATS).priority, 5)


class WebTests(unittest.TestCase):
    def setUp(self):
        import json, tempfile
        from mailpilot.web import Api
        self.json = json
        self.db = str(Path(tempfile.mkdtemp()) / "t.db")
        self.cfg = load_config(Path(__file__).resolve().parents[1] / "config.example.toml")
        self.api = Api(self.cfg, self.db, 8765, token="tok")
        self.H = {"Host": "127.0.0.1:8765"}
        s = Store(self.db)
        s.save(next(fetch_folder(str(EXAMPLES))),
               Analysis("finance", 4, "Facture à payer", True, [Deadline("2026-12-15", "Payer")]))
        s.close()

    def get(self, path, headers=None):
        st, ct, body, _ = self.api.handle("GET", path, headers or self.H)
        return st, body

    def post(self, path, data, token="tok", extra=None):
        h = {**self.H, "X-Mailpilot-Token": token, **(extra or {})}
        st, _, body, _ = self.api.handle("POST", path, h, self.json.dumps(data).encode())
        return st, self.json.loads(body)

    def test_page_embeds_token_and_never_inlines_mail_content(self):
        st, body = self.get("/")
        self.assertEqual(st, 200)
        self.assertIn(b'content="tok"', body)
        self.assertNotIn(b"Facture", body)

    def test_rejects_foreign_host_dns_rebinding(self):
        self.assertEqual(self.get("/api/emails", {"Host": "evil.example:8765"})[0], 403)

    def test_post_needs_token_and_same_origin(self):
        self.assertEqual(self.post("/api/deadlines/add", {"due": "2026-12-20", "description": "x"}, token="bad")[0], 403)
        st, _ = self.post("/api/deadlines/add", {"due": "2026-12-20", "description": "x"},
                          extra={"Origin": "http://evil.example"})
        self.assertEqual(st, 403)

    def test_emails_filters_and_search(self):
        st, body = self.get("/api/emails?q=facture&category=finance&min_priority=4")
        rows = self.json.loads(body)["emails"]
        self.assertEqual((st, len(rows)), (200, 1))
        self.assertEqual(rows[0]["deadlines"][0]["due"], "2026-12-15")
        self.assertEqual(self.json.loads(self.get("/api/emails?q=zzz")[1])["emails"], [])
        self.assertEqual(self.json.loads(self.get("/api/emails?q=%25")[1])["emails"], [])  # % littéral, pas joker

    def test_deadline_actions_roundtrip(self):
        st, r = self.post("/api/deadlines/add", {"due": "2026-12-20", "description": "Assurance"})
        self.assertEqual(st, 200)
        st, _ = self.post("/api/deadlines/add", {"due": "pas-une-date", "description": "x"})
        self.assertEqual(st, 400)
        self.assertTrue(self.post("/api/deadlines/done", {"id": r["id"]})[1]["ok"])
        rows = self.json.loads(self.get("/api/deadlines")[1])["deadlines"]
        self.assertNotIn("Assurance", [d["description"] for d in rows])
        rows = self.json.loads(self.get("/api/deadlines?done=1")[1])["deadlines"]
        self.assertIn("Assurance", [d["description"] for d in rows])
        self.assertTrue(self.post("/api/deadlines/delete", {"id": r["id"]})[1]["ok"])

    def test_update_email_validates_category_and_handled_survives_reanalysis(self):
        key = next(fetch_folder(str(EXAMPLES))).key
        self.assertEqual(self.post("/api/emails/update", {"key": key, "category": "bidon"})[0], 400)
        self.assertTrue(self.post("/api/emails/update", {"key": key, "handled": True, "priority": 9})[1]["ok"])
        s = Store(self.db)
        s.save(next(fetch_folder(str(EXAMPLES))), Analysis("finance", 4, "r", True, []))
        row = s.list_emails()[0]
        s.close()
        self.assertEqual((row["handled"], row["priority"]), (1, 4))  # traité conservé, priorité ré-analysée

    def test_snooze_moves_from_today_when_overdue(self):
        s = Store(":memory:")
        did = s.add_deadline("2026-11-01", "vieux")
        s.snooze(did, 1, today=date(2026, 12, 6))
        self.assertEqual(s.list_deadlines()[0]["due"], "2026-12-07")

    def test_ics_download(self):
        st, ct, body, hdr = self.api.handle("GET", "/api/ics", self.H)
        self.assertTrue(body.startswith(b"BEGIN:VCALENDAR"))
        self.assertIn("attachment", hdr["Content-Disposition"])

    def test_run_job_reports_unreachable_llm(self):
        import time
        self.cfg.mail.type, self.cfg.mail.path = "folder", str(EXAMPLES)
        self.cfg.llm.base_url = "http://127.0.0.1:9"  # port fermé
        self.cfg.llm.timeout = 2
        self.assertEqual(self.post("/api/run", {})[1], {"started": True})
        for _ in range(100):
            snap = self.api.job.snapshot()
            if not snap["running"]:
                break
            time.sleep(0.1)
        self.assertIn("ollama", snap["error"].lower())


class ConfigTests(unittest.TestCase):
    def test_example_config_loads(self):
        cfg = load_config(Path(__file__).resolve().parents[1] / "config.example.toml")
        self.assertEqual(cfg.llm.provider, "ollama")
        self.assertIn("finance", cfg.agent.categories)

    def test_unknown_option_is_rejected(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".toml", delete=False) as f:
            f.write("[llm]\nprovidr = 'x'\n")
        with self.assertRaises(ValueError):
            load_config(f.name)


if __name__ == "__main__":
    unittest.main()
