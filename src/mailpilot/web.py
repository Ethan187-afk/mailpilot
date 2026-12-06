"""Interface web locale : bibliothèque standard uniquement.

Sécurité : écoute sur la boucle locale uniquement ; l'en-tête Host est vérifié (anti DNS-rebinding) ;
les requêtes qui modifient quelque chose exigent un jeton aléatoire servi avec la page (anti CSRF) ;
le contenu des mails n'est jamais injecté en HTML (la page n'utilise que textContent) ;
les secrets ne sont jamais renvoyés à la page (seulement « présent / absent »)."""
from __future__ import annotations

import json
import secrets as _secrets
import threading
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import __version__, actions, ollama, schedule, settings
from .config import DEFAULT_CATEGORIES, Config, save_config
from .demo import demo_emails
from .errors import friendly_error
from .i18n import msg
from .llm import LLMError, make_llm
from .providers import DEFAULT_MODELS, MAIL_PROVIDERS
from .reminders import to_ics
from .runner import run_once
from .secrets import delete_secret, get_password, has_secret, llm_secret_name, set_secret
from .sources import check_imap
from .store import Store
from .web_ui import INDEX_HTML

MAX_BODY = 64 * 1024
Resp = tuple[int, str, bytes, dict]


def _json(obj, status: int = 200) -> Resp:
    return status, "application/json; charset=utf-8", json.dumps(obj, ensure_ascii=False).encode(), {}


def _int(v, default: int, lo: int, hi: int) -> int:
    try:
        return min(hi, max(lo, int(v)))
    except (TypeError, ValueError):
        return default


class Job:
    """Une seule analyse à la fois, dans un thread, avec un état consultable."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.state: dict = {"running": False, "log": [], "error": "", "result": ""}

    def snapshot(self) -> dict:
        with self.lock:
            return {**self.state, "log": list(self.state["log"])}

    def start(self, cfg: Config, db_path: str, force: bool, lang: str, demo: bool = False) -> bool:
        with self.lock:
            if self.state["running"]:
                return False
            self.state = {"running": True, "log": [], "error": "", "result": "", "demo": demo,
                          "started": datetime.now().isoformat(timespec="seconds")}
        threading.Thread(target=self._work, args=(cfg, db_path, force, lang, demo), daemon=True).start()
        return True

    def _add(self, line: str) -> None:
        with self.lock:
            self.state["log"] = (self.state["log"] + [line])[-30:]

    def _work(self, cfg: Config, db_path: str, force: bool, lang: str, demo: bool) -> None:
        store = Store(db_path)  # connexion propre à ce thread
        error = result = ""
        try:
            c = run_once(
                cfg, store, force=force or demo, source=demo_emails(lang) if demo else None,
                on_mail=lambda e, a: self._add(f"P{a.priority} [{a.category}] {e.subject}"),
                on_error=lambda m: self._add(f"! {m}"),
            )
            result = msg(lang, "demo_result" if demo else "run_result", **c)
        except Exception as e:  # noqa: BLE001 - ne jamais laisser le thread mourir sans état
            error = friendly_error(e, lang, cfg)
        finally:
            store.close()
            with self.lock:
                self.state.update(running=False, error=error, result=result)


class Api:
    def __init__(self, cfg: Config, db_path: str, port: int, token: str | None = None, shutdown=None) -> None:
        self.cfg, self.db_path, self.port = cfg, db_path, port
        self.token = token or _secrets.token_urlsafe(24)
        self.job, self.pull = Job(), ollama.PullJob()
        self.shutdown = shutdown
        self.hosts = {f"127.0.0.1:{port}", f"localhost:{port}", f"[::1]:{port}"}

    # ---- entrée unique, testable sans socket --------------------------------
    def handle(self, method: str, raw_path: str, headers: dict, body: bytes = b"") -> Resp:
        h = {k.lower(): v for k, v in headers.items()}
        lang = h.get("x-lang") if h.get("x-lang") in ("fr", "en") else self.cfg.app.language
        err = lambda key, status=400, **kw: _json({"error": msg(lang, key, **kw)}, status)  # noqa: E731
        if h.get("host", "") not in self.hosts:
            return err("forbidden_host", 403)
        url = urlparse(raw_path)
        q = {k: v[-1] for k, v in parse_qs(url.query).items()}
        if method == "GET":
            return self._get(url.path, q, lang, err)
        if method == "POST":
            if h.get("x-mailpilot-token") != self.token:
                return err("bad_token", 403)
            origin = h.get("origin")
            if origin and origin.split("://", 1)[-1] not in self.hosts:
                return err("bad_origin", 403)
            if len(body) > MAX_BODY:
                return err("too_big", 413)
            try:
                data = json.loads(body or b"{}")
                if not isinstance(data, dict):
                    raise ValueError
            except ValueError:
                return err("bad_json")
            return self._post(url.path, data, lang, err)
        return err("bad_method", 405)

    # ---- lecture ------------------------------------------------------------
    def _get(self, path: str, q: dict, lang: str, err) -> Resp:
        cfg = self.cfg
        if path == "/":
            return 200, "text/html; charset=utf-8", INDEX_HTML.replace("__TOKEN__", self.token).encode(), {}
        if path == "/api/ping":
            return _json({"app": "mailpilot", "version": __version__})
        if path == "/api/config":
            return _json({
                **settings.export_settings(cfg),
                "has_mail_password": bool(get_password(cfg.mail)),
                "accounts_has_password": [bool(get_password(a)) for a in cfg.accounts],
                "has_api_key": {p: has_secret(llm_secret_name(p)) for p in ("anthropic", "openai")},
                "schedule": {"supported": schedule.supported(), "installed": schedule.is_installed()},
                "presets": MAIL_PROVIDERS, "default_models": DEFAULT_MODELS,
                "default_categories": DEFAULT_CATEGORIES, "config_path": str(cfg.source or ""),
            })
        if path == "/api/ollama":
            url = ollama.base_url(cfg)
            models = ollama.list_models(url)
            return _json({"running": models is not None, "models": models or [], "url": url,
                          "has_model": models is not None and ollama.has_model(models, cfg.llm.model),
                          "pull": self.pull.snapshot()})
        s = Store(self.db_path)
        try:
            if path == "/api/status":
                return _json({
                    "version": __version__, "provider": cfg.llm.provider, "model": cfg.llm.model,
                    "mail_type": cfg.mail.type, "gmail": "gmail" in cfg.mail.host.lower(),
                    "accounts": [{"username": a.username, "label": a.label, "gmail": "gmail" in a.host.lower()}
                                 for a in cfg.accounts if a.username],
                    "organize_enabled": cfg.organize.enabled,
                    "categories": cfg.agent.categories, "last_run": s.get_meta("last_run"),
                    "last_counts": s.get_meta("last_counts"), "job": self.job.snapshot(),
                    "today": date.today().isoformat(), "language": cfg.app.language,
                    "setup_done": cfg.app.setup_done,
                    "demo_count": s.db.execute("SELECT COUNT(*) FROM emails WHERE key LIKE '<demo-%'").fetchone()[0],
                })
            if path == "/api/summary":
                return _json(s.summary())
            if path == "/api/emails":
                return _json({"emails": s.list_emails(
                    q=q.get("q", "")[:100], category=q.get("category", ""),
                    min_priority=_int(q.get("min_priority"), 1, 1, 5),
                    todo_only=q.get("todo") == "1", days=_int(q.get("days"), 0, 0, 3650),
                    sort="priority" if q.get("sort") == "priority" else "date",
                    account=q.get("account", "")[:254],
                )})
            if path == "/api/actions":
                return _json({"actions": s.list_actions()})
            if path == "/api/deadlines":
                return _json({"deadlines": s.list_deadlines(include_done=q.get("done") == "1")})
            if path == "/api/ics":
                return 200, "text/calendar; charset=utf-8", to_ics(s.list_deadlines()).encode(), {
                    "Content-Disposition": 'attachment; filename="mailpilot.ics"'}
        finally:
            s.close()
        return err("not_found", 404)

    # ---- écriture -----------------------------------------------------------
    def _post(self, path: str, d: dict, lang: str, err) -> Resp:
        cfg = self.cfg
        if path == "/api/run":
            demo = bool(d.get("demo"))
            if not demo and not any(a.username or a.type == "folder" for a in cfg.accounts):
                return err("no_username")
            return _json({"started": self.job.start(cfg, self.db_path, bool(d.get("force")), lang, demo)})
        if path == "/api/quit":
            if self.shutdown:
                threading.Timer(0.3, self.shutdown).start()
            return _json({"ok": True})
        if path == "/api/config/save":
            return self._save_config(d, lang, err)
        if path == "/api/secret":
            value = d.get("value", "")
            if not isinstance(value, str) or len(value) > 512:
                return err("bad_setting", detail="value")
            if d.get("kind") == "mail":
                acct = self._account(d.get("account"))
                if acct is None or not acct.username:
                    return err("no_username")
                name = acct.username
            elif d.get("kind") == "llm":
                name = llm_secret_name(cfg.llm.provider)
            else:
                return err("bad_setting", detail="kind")
            set_secret(name, value.strip()) if value.strip() else delete_secret(name)
            return _json({"ok": True})
        if path == "/api/test/mail":
            acct = self._account(d.get("account"))
            if acct is None or not acct.username:
                return err("no_username")
            try:
                n = check_imap(acct)
            except Exception as e:  # noqa: BLE001
                return _json({"ok": False, "message": friendly_error(e, lang, cfg)})
            return _json({"ok": True, "message": msg(lang, "mail_ok", n=n, days=acct.since_days)})
        if path == "/api/test/llm":
            try:
                make_llm(cfg.llm).complete('Reply with the JSON {"ok": true}', "ping")
            except Exception as e:  # noqa: BLE001
                return _json({"ok": False, "message": friendly_error(e, lang, cfg)})
            return _json({"ok": True, "message": msg(lang, "llm_ok")})
        if path == "/api/ollama/pull":
            model = d.get("model") or cfg.llm.model
            if not isinstance(model, str) or not model.strip() or len(model) > 100:
                return err("bad_setting", detail="model")
            started = self.pull.start(ollama.base_url(cfg), model.strip(),
                                      on_error=lambda e: msg(lang, "pull_failed", detail=str(e)[:200]))
            return _json({"started": started})
        if path == "/api/demo/clear":
            s = Store(self.db_path)
            try:
                return _json({"removed": s.clear_demo()})
            finally:
                s.close()
        s = Store(self.db_path)
        try:
            if path.startswith("/api/organize/") or path == "/api/actions/undo":
                return self._organize(s, path, d, lang, err)
            return self._post_data(s, path, d, err)
        finally:
            s.close()

    def _account(self, username):
        """Compte désigné par son adresse (le premier si non précisé)."""
        if not username:
            return self.cfg.mail
        return next((a for a in self.cfg.accounts if a.username == username), None)

    def _organize(self, s: Store, path: str, d: dict, lang: str, err) -> Resp:
        cfg = self.cfg
        imap = [a for a in cfg.accounts if a.type == "imap" and a.username]
        if path == "/api/organize/preview":
            plans = []
            for a in imap:
                plans += [{"account": a.username, **vars(p)} for p in actions.preview(s, a.username, cfg.organize)]
            return _json({"plans": plans[:300], "total": len(plans)})
        if path == "/api/organize/apply":
            done = failed = skipped = 0
            errors = []
            for a in imap:
                try:
                    r = actions.organize_account(a, cfg.organize, s)
                    done, failed, skipped = done + r["done"], failed + r["failed"], skipped + r["skipped"]
                except Exception as e:  # noqa: BLE001
                    errors.append(f"{a.label} : {friendly_error(e, lang, cfg)}")
            return _json({"done": done, "failed": failed, "skipped": skipped, "errors": errors})
        if path == "/api/actions/undo":
            act = s.get_action(_int(d.get("id"), 0, 0, 10**9))
            acct = self._account(act["account"]) if act else None
            if act is None or acct is None:
                return err("not_found", 404)
            try:
                ok = actions.undo(acct, act, s)
            except Exception as e:  # noqa: BLE001
                return _json({"ok": False, "message": friendly_error(e, lang, cfg)})
            return _json({"ok": ok, "message": "" if ok else msg(lang, "undo_failed")})
        return err("not_found", 404)

    def _save_config(self, d: dict, lang: str, err) -> Resp:
        cfg = self.cfg
        before = (cfg.reminders.daily_enabled, cfg.reminders.daily_time)
        users_before = {a.username for a in cfg.accounts}
        try:
            changed = settings.apply_settings(cfg, d)
        except ValueError as e:
            return err("bad_setting", detail=str(e))
        dest = save_config(cfg)
        for gone in users_before - {a.username for a in cfg.accounts}:
            if gone:
                delete_secret(gone)  # compte retiré : son mot de passe disparaît du coffre
        sched_error = ""
        if (cfg.reminders.daily_enabled, cfg.reminders.daily_time) != before or "reminders.daily_enabled" in changed:
            try:
                if cfg.reminders.daily_enabled:
                    if not schedule.supported():
                        raise schedule.ScheduleError(msg(lang, "schedule_unsupported"))
                    schedule.install(cfg.reminders.daily_time, str(dest))
                else:
                    schedule.uninstall()
            except Exception as e:  # noqa: BLE001
                sched_error = msg(lang, "schedule_failed", detail=str(e)[:200])
        return _json({"ok": True, "changed": changed, "schedule_error": sched_error})

    def _post_data(self, s: Store, path: str, d: dict, err) -> Resp:
        cfg = self.cfg
        if path == "/api/emails/update":
            kw: dict = {}
            if "priority" in d:
                kw["priority"] = _int(d["priority"], 2, 1, 5)
            if "category" in d:
                if d["category"] not in cfg.agent.categories:
                    return err("bad_category")
                kw["category"] = d["category"]
            if "handled" in d:
                kw["handled"] = bool(d["handled"])
            return _json({"ok": s.update_email(str(d.get("key", "")), **kw)})
        if path == "/api/deadlines/add":
            try:
                return _json({"id": s.add_deadline(str(d.get("due", "")), str(d.get("description", "")))})
            except ValueError as e:
                return err("bad_deadline", detail=str(e))
        did = _int(d.get("id"), 0, 0, 10**9)
        if path == "/api/deadlines/done":
            return _json({"ok": s.mark_done(did, bool(d.get("done", True)))})
        if path == "/api/deadlines/snooze":
            ok = s.snooze(did, _int(d.get("days"), 1, 1, 365))
            return _json({"ok": ok}) if ok else err("snooze_failed")
        if path == "/api/deadlines/delete":
            return _json({"ok": s.delete_deadline(did)})
        return err("not_found", 404)


def make_server(api: Api, port: int) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def _serve(self, method: str) -> None:
            length = min(int(self.headers.get("Content-Length") or 0), MAX_BODY + 1)
            body = self.rfile.read(length) if length else b""
            status, ctype, payload, extra = api.handle(method, self.path, dict(self.headers), body)
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy",
                             "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                             "connect-src 'self'; img-src data:; base-uri 'none'; form-action 'none'")
            for k, v in extra.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self) -> None:  # noqa: N802
            self._serve("GET")

        def do_POST(self) -> None:  # noqa: N802
            self._serve("POST")

        def log_message(self, *a) -> None:  # silencieux
            pass

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    api.shutdown = server.shutdown
    return server
