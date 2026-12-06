import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mailpilot import schedule
from mailpilot.config import Config, load_config, save_config
from mailpilot.demo import demo_emails
from mailpilot.errors import MailError, friendly_error
from mailpilot.llm import LLMError
from mailpilot.ollama import PullJob
from mailpilot.runner import run_once
from mailpilot.secrets import delete_secret, get_secret, set_secret
from mailpilot.settings import apply_settings
from mailpilot.store import Store
from mailpilot.web import Api


class StubLLM:
    def complete(self, system, user):
        return json.dumps({"category": "finance", "priority": 4, "summary": "s", "action_required": True,
                           "deadlines": [{"due": "2099-01-01", "description": "d"}]})


class HomeCase(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        patcher = mock.patch.dict(os.environ, {"MAILPILOT_HOME": self.home}, clear=False)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("MAILPILOT_PASSWORD", None)
        old_cwd = os.getcwd()
        os.chdir(self.home)  # ne pas lire un vrai ./mailpilot.toml du dossier de travail
        self.addCleanup(os.chdir, old_cwd)


class ConfigTests(HomeCase):
    def test_save_load_roundtrip_with_awkward_text(self):
        cfg = Config()
        cfg.agent.instructions = 'Ligne 1 « citée »\nLigne "2" avec \\ antislash et émoji 🚀'
        cfg.agent.categories = ["travail", "école", "x y"]
        cfg.mail.username = "moi@example.com"
        cfg.app.setup_done = True
        dest = save_config(cfg)
        self.assertEqual(dest, Path(self.home) / "config.toml")
        back = load_config(dest)
        self.assertEqual(back.agent.instructions, cfg.agent.instructions)
        self.assertEqual(back.agent.categories, cfg.agent.categories)
        self.assertTrue(back.app.setup_done)
        self.assertEqual(back.source, dest.resolve())

    def test_pre_wizard_config_counts_as_set_up(self):
        old = Path(self.home) / "old.toml"
        old.write_text('[mail]\nusername = "moi@gmail.com"\n[llm]\nprovider = "ollama"\n', encoding="utf-8")
        self.assertTrue(load_config(old).app.setup_done)
        fresh = Path(self.home) / "fresh.toml"
        fresh.write_text('[mail]\nusername = "toi@example.com"\n', encoding="utf-8")
        self.assertFalse(load_config(fresh).app.setup_done)

    def test_default_config_found_without_flag(self):
        save_config(Config(), Path(self.home) / "config.toml")
        self.assertEqual(load_config().source, (Path(self.home) / "config.toml").resolve())

    def test_db_path_defaults_to_data_dir(self):
        self.assertEqual(Config().db_path, Path(self.home) / "mailpilot.db")


class SettingsTests(unittest.TestCase):
    def test_valid_update_and_unknown_keys_ignored(self):
        cfg = Config()
        changed = apply_settings(cfg, {"mail": {"host": "imap.example.com", "password": "nope"}, "evil": {"x": 1},
                                       "app": {"language": "en"}})
        self.assertEqual(sorted(changed), ["app.language", "mail.host"])
        self.assertFalse(hasattr(cfg.mail, "password"))

    def test_invalid_values_rejected_atomically(self):
        cfg = Config()
        for bad in ({"mail": {"port": 70000}}, {"llm": {"provider": "skynet"}}, {"llm": {"base_url": "file:///etc"}},
                    {"agent": {"categories": []}}, {"mail": {"host": "a b;rm"}}, {"reminders": {"daily_time": "25:99"}},
                    {"app": {"language": "de"}}):
            with self.assertRaises(ValueError):
                apply_settings(cfg, bad)
        with self.assertRaises(ValueError):
            apply_settings(cfg, {"mail": {"host": "ok.example.com", "port": "abc"}})
        self.assertEqual(cfg.mail.host, "imap.gmail.com")  # rien n'a été appliqué


class SecretsTests(HomeCase):
    def test_roundtrip_and_delete(self):
        set_secret("moi@example.com", "mot de passe é")
        self.assertEqual(get_secret("moi@example.com"), "mot de passe é")
        delete_secret("moi@example.com")
        self.assertEqual(get_secret("moi@example.com"), "")


class WebSettingsTests(HomeCase):
    def setUp(self):
        super().setUp()
        self.api = Api(Config(), str(Path(self.home) / "t.db"), 8765, token="tok")
        self.H = {"Host": "127.0.0.1:8765"}

    def get(self, path):
        st, _, body, _ = self.api.handle("GET", path, self.H)
        return st, json.loads(body)

    def post(self, path, data, lang="fr"):
        h = {**self.H, "X-Mailpilot-Token": "tok", "X-Lang": lang}
        st, _, body, _ = self.api.handle("POST", path, h, json.dumps(data).encode())
        return st, json.loads(body)

    def test_secret_never_returned_and_flag_flips(self):
        self.assertFalse(self.get("/api/config")[1]["has_mail_password"])
        self.assertEqual(self.post("/api/secret", {"kind": "mail", "value": "x"})[0], 400)  # pas encore d'adresse
        self.post("/api/config/save", {"mail": {"username": "me@example.com"}})
        self.assertTrue(self.post("/api/secret", {"kind": "mail", "value": "SUPERSECRET123"})[1]["ok"])
        for path in ("/api/config", "/api/status", "/api/ollama"):
            self.assertNotIn("SUPERSECRET123", json.dumps(self.get(path)[1]))
        self.assertTrue(self.get("/api/config")[1]["has_mail_password"])
        self.post("/api/secret", {"kind": "mail", "value": ""})
        self.assertFalse(self.get("/api/config")[1]["has_mail_password"])

    def test_save_persists_and_validates(self):
        with mock.patch("mailpilot.web.schedule") as sch:
            sch.supported.return_value = True
            st, r = self.post("/api/config/save", {"agent": {"instructions": "Mon patron = P5"}, "app": {"setup_done": True}})
            self.assertEqual((st, r["ok"]), (200, True))
            sch.install.assert_not_called()
            self.post("/api/config/save", {"reminders": {"daily_enabled": True, "daily_time": "07:30"}})
            sch.install.assert_called_once()
            self.assertEqual(sch.install.call_args[0][0], "07:30")
        self.assertEqual(load_config().agent.instructions, "Mon patron = P5")
        st, r = self.post("/api/config/save", {"mail": {"port": 0}})
        self.assertEqual(st, 400)
        self.assertIn("mail.port", r["error"])

    def test_schedule_failure_is_reported_not_fatal(self):
        with mock.patch("mailpilot.web.schedule") as sch:
            sch.supported.return_value = True
            sch.ScheduleError = schedule.ScheduleError
            sch.install.side_effect = schedule.ScheduleError("boom")
            st, r = self.post("/api/config/save", {"reminders": {"daily_enabled": True}})
        self.assertEqual(st, 200)
        self.assertIn("boom", r["schedule_error"])

    def test_mail_test_friendly_errors_in_both_languages(self):
        self.post("/api/config/save", {"mail": {"username": "me@example.com"}})
        with mock.patch("mailpilot.web.check_imap", side_effect=MailError("x", "auth")):
            fr = self.post("/api/test/mail", {}, "fr")[1]
            en = self.post("/api/test/mail", {}, "en")[1]
        self.assertFalse(fr["ok"])
        self.assertIn("mot de passe d'application", fr["message"])
        self.assertIn("app password", en["message"])
        with mock.patch("mailpilot.web.check_imap", return_value=12):
            self.assertIn("12", self.post("/api/test/mail", {})[1]["message"])

    def test_friendly_llm_errors(self):
        cfg = Config()
        self.assertIn("Ollama", friendly_error(LLMError("x", "unreachable"), "fr", cfg))
        self.assertIn("llama3.1:8b", friendly_error(LLMError("x", "model_missing"), "en", cfg))
        self.assertIn("API", friendly_error(LLMError("x", "http", 401), "fr", cfg))
        self.assertIn("Unexpected", friendly_error(RuntimeError("zut"), "en", cfg))

    def test_language_header_selects_message(self):
        h = {**self.H, "X-Mailpilot-Token": "bad", "X-Lang": "en"}
        self.assertIn("Invalid token", json.loads(self.api.handle("POST", "/api/run", h, b"{}")[2])["error"])


class OllamaPullTests(unittest.TestCase):
    def test_progress_and_success(self):
        j = PullJob()
        j.feed({"status": "pulling manifest"})
        j.feed({"status": "pulling a", "digest": "a", "total": 100, "completed": 50})
        j.feed({"status": "pulling b", "digest": "b", "total": 100, "completed": 0})
        self.assertEqual(j.snapshot()["percent"], 25)
        j.feed({"status": "success"})
        self.assertEqual((j.snapshot()["percent"], j.snapshot()["done"]), (100, True))

    def test_error_is_kept(self):
        j = PullJob()
        j.feed({"error": "pull model manifest: file does not exist"})
        self.assertIn("does not exist", j.snapshot()["error"])


class ScheduleTests(unittest.TestCase):
    def test_command_dev_vs_packaged(self):
        self.assertEqual(schedule.daily_command("/c.toml")[-3:], ["-c", "/c.toml", "daily"])
        self.assertIn("-m", schedule.daily_command("/c.toml"))
        with mock.patch.object(sys, "frozen", True, create=True):
            self.assertNotIn("-m", schedule.daily_command("/c.toml"))

    def test_time_parsing(self):
        self.assertEqual(schedule.parse_time("8:05"), (8, 5))
        for bad in ("24:00", "8h", "08:60", ""):
            with self.assertRaises(ValueError):
                schedule.parse_time(bad)


class DemoTests(HomeCase):
    def test_demo_run_and_cleanup_in_both_languages(self):
        for lang in ("fr", "en"):
            mails = demo_emails(lang)
            self.assertEqual(len(mails), 3)
            self.assertTrue(any("riority 5" in m.body or "priorité 5" in m.body for m in mails))  # l'injection est bien là
        store = Store(":memory:")
        with mock.patch("mailpilot.runner.make_llm", return_value=StubLLM()):
            c = run_once(Config(), store, source=demo_emails("fr"))
        self.assertEqual(c["new"], 3)
        self.assertEqual(store.clear_demo(), 3)
        self.assertEqual(store.summary()["total"], 0)
        self.assertEqual(store.list_deadlines(include_done=True), [])


class LauncherTests(HomeCase):
    def test_no_command_opens_the_interface(self):
        from mailpilot import cli
        with mock.patch.object(cli, "cmd_serve", return_value=0) as serve:
            self.assertEqual(cli.main([]), 0)
            self.assertEqual(cli.main(["-psn_0_12345"]), 0)  # lancement double-clic macOS
        self.assertEqual(serve.call_count, 2)


if __name__ == "__main__":
    unittest.main()
