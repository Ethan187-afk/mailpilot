import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from mailpilot.config import Config
from mailpilot.demo import demo_emails
from mailpilot.models import Analysis, Deadline
from mailpilot.store import Store
from mailpilot.web import Api
from mailpilot.web_ui import INDEX_HTML

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("node"), "node absent : test de l'interface ignoré")
class UiSmokeTest(unittest.TestCase):
    def test_ui_runs_in_fake_dom(self):
        tmp = Path(tempfile.mkdtemp())
        os.environ["MAILPILOT_HOME"] = str(tmp)
        os.environ["MAILPILOT_PASSWORD"] = "x"
        self.addCleanup(lambda: (os.environ.pop("MAILPILOT_HOME", None), os.environ.pop("MAILPILOT_PASSWORD", None)))
        db = str(tmp / "t.db")
        s = Store(db)
        for i, e in enumerate(demo_emails("fr")):
            s.save(e, Analysis("finance", 4 - i, "Résumé", i < 2, [Deadline((datetime.now() + timedelta(days=3 + i)).date().isoformat(), "Échéance")]))
        s.log_action(email_key="<demo-x>", account="me@gmail.com", op="folder", src="INBOX", dest="Famille", message_id="<m>", subject="Un mail rangé")
        s.close()
        cfg = Config()
        cfg.mail.username = "me@gmail.com"
        cfg.mail.host = "imap.gmail.com"
        api = Api(cfg, db, 8765, token="tok")
        H = {"Host": "127.0.0.1:8765"}

        def get(path):
            return json.loads(api.handle("GET", path, H)[2])

        fx = {p: get(p) for p in ["/api/summary", "/api/deadlines", "/api/config", "/api/ollama", "/api/emails", "/api/actions"]}
        fx["/api/ollama"].update(running=True, has_model=True)
        fx["/api/status"] = get("/api/status")            # setup_done = False -> assistant
        cfg.app.setup_done = True
        fx["__statusDone"] = get("/api/status")           # application
        (tmp / "fx.json").write_text(json.dumps(fx))
        js = re.search(r"<script>(.*)</script>", INDEX_HTML, re.S).group(1)
        (tmp / "ui.js").write_text(js)
        r = subprocess.run(["node", str(ROOT / "tests" / "ui_smoke.js"), str(tmp / "ui.js"), str(tmp / "fx.json")],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
