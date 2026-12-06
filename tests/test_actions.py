import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from mailpilot import actions
from mailpilot.config import Config, MailConfig, OrganizeConfig, load_config, save_config
from mailpilot.models import Analysis, Email
from mailpilot.runner import run_once
from mailpilot.settings import apply_settings, export_settings
from mailpilot.store import Store


def row(**kw):
    base = dict(key="<a@x>", message_id="<a@x>", sender="Bob <bob@x.com>", subject="Salut", category="personnel",
                priority=2, action_required=0, uid="7", account="me@x.com")
    return {**base, **kw}


class DecideTests(unittest.TestCase):
    def setUp(self):
        self.org = OrganizeConfig()

    def test_promos_go_to_trash(self):
        self.assertEqual(actions.decide(row(category="newsletter", priority=1), self.org).op, "trash")
        self.assertEqual(actions.decide(row(category="spam", priority=1), self.org).op, "trash")

    def test_promo_options(self):
        self.assertEqual(actions.decide(row(category="newsletter"), OrganizeConfig(promos="archive")).op, "archive")
        self.assertIsNone(actions.decide(row(category="newsletter"), OrganizeConfig(promos="keep")))

    def test_important_mail_is_never_moved(self):
        self.assertIsNone(actions.decide(row(priority=4), self.org))
        self.assertIsNone(actions.decide(row(action_required=1), self.org))
        self.assertIsNone(actions.decide(row(category="finance"), self.org))
        self.assertIsNone(actions.decide(row(category="newsletter", action_required=1), self.org))

    def test_protected_sender_and_missing_message_id(self):
        org = OrganizeConfig(never_touch=["bob@x.com"])
        self.assertIsNone(actions.decide(row(category="newsletter"), org))
        self.assertIsNone(actions.decide(row(message_id="", category="newsletter"), self.org))

    def test_folder_per_category(self):
        p = actions.decide(row(category="famille"), OrganizeConfig(folder_prefix="mp/"))
        self.assertEqual((p.op, p.dest), ("folder", "mp/Famille"))
        self.assertIsNone(actions.decide(row(category="famille"), OrganizeConfig(use_folders=False)))

    def test_utf7_roundtrip(self):
        for name in ["Famille", "Écoles & co", "日本語", "a/b"]:
            self.assertEqual(actions.utf7_decode(actions.utf7_encode(name)), name)
        self.assertEqual(actions.utf7_encode("Échéances"), "&AMk-ch&AOk-ances")


class FakeConn:
    capabilities = ("IMAP4REV1", "UIDPLUS")

    def __init__(self):
        self.calls, self.created = [], []

    def list(self):
        return "OK", [b'(\\HasNoChildren) "/" "INBOX"', b'(\\HasNoChildren \\Trash) "/" "[Gmail]/Trash"',
                      b'(\\HasNoChildren) "/" "Travail"']

    def create(self, name):
        self.created.append(name)
        return "OK", []

    def uid(self, *a):
        self.calls.append(a)
        if a[0] == "SEARCH":
            return "OK", [b"41"]
        return "OK", []

    def close(self): pass
    def logout(self): pass


class ApplyTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.acct = MailConfig(username="me@x.com")
        for key, cat, prio in [("<1>", "newsletter", 1), ("<2>", "travail", 2), ("<3>", "famille", 2), ("<4>", "travail", 5)]:
            e = Email(uid=key[1], sender="s@x.com", subject=f"m{key}", date=None, body="", message_id=key,
                      account="me@x.com", folder="INBOX")
            self.store.save(e, Analysis(cat, prio, "s", False))

    def run_apply(self):
        conn = FakeConn()
        with mock.patch("mailpilot.actions.connect", return_value=conn):
            res = actions.organize_account(self.acct, OrganizeConfig(), self.store)
        return conn, res

    def test_moves_trash_and_folders_and_logs(self):
        conn, res = self.run_apply()
        self.assertEqual(res, {"done": 3, "failed": 0, "skipped": 0})  # <4> (P5) reste en place
        copies = [(c[1], c[2]) for c in conn.calls if c[0] == "COPY"]
        self.assertIn(("1", '"[Gmail]/Trash"'), copies)   # jamais de suppression définitive : copie vers la corbeille
        self.assertIn(("2", '"Travail"'), copies)
        self.assertIn(("3", '"Famille"'), copies)
        self.assertEqual(conn.created, ['"Famille"'])    # Travail existait déjà
        self.assertTrue(any(c[0] == "EXPUNGE" and c[1] == "1" for c in conn.calls))  # UID EXPUNGE ciblé
        self.assertEqual(len(self.store.list_actions()), 3)
        self.assertEqual(self.store.to_organize("me@x.com")[0]["key"], "<4>")
        _, again = self.run_apply()
        self.assertEqual(again["done"], 0)  # idempotent

    def test_undo_moves_back_and_reenables(self):
        self.run_apply()
        act = next(a for a in self.store.list_actions() if a["op"] == "trash")
        conn = FakeConn()
        with mock.patch("mailpilot.actions.connect", return_value=conn):
            self.assertTrue(actions.undo(self.acct, act, self.store))
            self.assertFalse(actions.undo(self.acct, self.store.get_action(act["id"]), self.store))
        self.assertIn(("COPY", "41", '"INBOX"'), conn.calls)
        self.assertEqual(self.store.get_action(act["id"])["undone"], 1)


class MultiAccountTests(unittest.TestCase):
    def test_config_roundtrip_and_legacy(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = Config(accounts=[MailConfig(username="a@x.com", name="Perso"), MailConfig(username="b@x.com")])
            cfg.organize.enabled = True
            cfg.organize.never_touch = ["boss@"]
            p = Path(d) / "c.toml"
            save_config(cfg, p)
            back = load_config(p)
            self.assertEqual([a.username for a in back.accounts], ["a@x.com", "b@x.com"])
            self.assertEqual(back.accounts[0].label, "Perso")
            self.assertTrue(back.organize.enabled and back.organize.never_touch == ["boss@"])
            old = Path(d) / "old.toml"
            old.write_text('[mail]\nusername = "old@x.com"\n', encoding="utf-8")
            self.assertEqual([a.username for a in load_config(old).accounts], ["old@x.com"])

    def test_settings_accounts(self):
        cfg = Config(accounts=[MailConfig(username="a@x.com", type="imap")])
        apply_settings(cfg, {"accounts": [{"username": "a@x.com", "name": "Perso"}, {"username": "b@x.com", "host": "imap.mail.me.com"}]})
        self.assertEqual([(a.username, a.host) for a in cfg.accounts], [("a@x.com", "imap.gmail.com"), ("b@x.com", "imap.mail.me.com")])
        with self.assertRaises(ValueError):
            apply_settings(cfg, {"accounts": [{"username": "x", "port": 0}]})
        with self.assertRaises(ValueError):
            apply_settings(cfg, {"organize": {"folder_prefix": 'a"b'}})
        self.assertEqual(len(export_settings(cfg)["accounts"]), 2)

    def test_one_broken_account_does_not_stop_others(self):
        cfg = Config(accounts=[MailConfig(username="a@x.com"), MailConfig(username="b@x.com")])
        good = [Email(uid="1", sender="s", subject="ok", date=None, body="x", message_id="<g>", account="b@x.com")]

        def fake_fetch(acct):
            if acct.username == "a@x.com":
                raise RuntimeError("down")
            return iter(good)

        class LLM:
            def complete(self, s, u):
                return '{"category":"autre","priority":2,"summary":"s"}'

        store, errs = Store(":memory:"), []
        with mock.patch("mailpilot.runner.fetch", fake_fetch), mock.patch("mailpilot.runner.make_llm", return_value=LLM()):
            c = run_once(cfg, store, on_error=errs.append)
        self.assertEqual(c["new"], 1)
        self.assertEqual(len(errs), 1)
        with mock.patch("mailpilot.runner.fetch", side_effect=RuntimeError("down")), \
                mock.patch("mailpilot.runner.make_llm", return_value=LLM()):
            with self.assertRaises(RuntimeError):
                run_once(cfg, Store(":memory:"))


if __name__ == "__main__":
    unittest.main()
