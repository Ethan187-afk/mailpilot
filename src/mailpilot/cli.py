from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from . import __version__
from .config import load_config
from .digest import build_digest, format_deadlines
from . import notify, schedule, secrets
from .llm import LLMError
from .reminders import to_ics
from .runner import run_once
from .store import Store

EXAMPLE = Path(__file__).resolve().parents[2] / "config.example.toml"


def cmd_init(args, cfg):
    dest = Path("mailpilot.toml")
    if dest.exists():
        print("mailpilot.toml existe déjà, rien écrit.")
        return 1
    if not EXAMPLE.exists():
        print("config.example.toml introuvable (installation non éditable).", file=sys.stderr)
        return 1
    shutil.copy(EXAMPLE, dest)
    print("Créé mailpilot.toml : édite-le, puis `export MAILPILOT_PASSWORD=...` et `mailpilot run`.")
    return 0


def cmd_run(args, cfg):
    store = Store(cfg.db_path if not args.db else args.db)

    def show(email, a):
        flag = "!" if a.action_required else " "
        print(f"{flag} P{a.priority} [{a.category}] {email.subject}\n    {a.summary}")
        for d in a.deadlines:
            print(f"    ⏰ {d.due} — {d.description}")

    try:
        c = run_once(cfg, store, folder=args.folder, force=args.force, on_mail=show,
                     on_error=lambda m: print(f"! {m}", file=sys.stderr))
    except LLMError as e:
        print(f"! {e}", file=sys.stderr)
        return 2  # LLM injoignable : inutile d'insister sur chaque mail
    print(f"\n{c['new']} analysé(s), {c['skipped']} déjà vu(s), {c['failed']} échec(s).")
    return 0 if not c["failed"] else 1


def cmd_digest(args, cfg):
    store = Store(args.db or cfg.db_path)
    text = build_digest(store.recent(args.days), store.deadlines(args.within or cfg.reminders.default_warn_days))
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Digest écrit dans {args.out}")
    else:
        print(text)
    return 0


def cmd_deadlines(args, cfg):
    store = Store(args.db or cfg.db_path)
    rows = store.deadlines(args.within if args.within is not None else cfg.reminders.default_warn_days)
    print("\n".join(format_deadlines(rows)) or "Aucune échéance proche.")
    return 0


def cmd_done(args, cfg):
    ok = Store(args.db or cfg.db_path).mark_done(args.id)
    print("Marquée comme faite." if ok else "Identifiant inconnu.")
    return 0 if ok else 1


def cmd_ics(args, cfg):
    store = Store(args.db or cfg.db_path)
    rows = store.deadlines(args.within)
    Path(args.out).write_text(to_ics(rows), encoding="utf-8")
    print(f"{len(rows)} échéance(s) exportée(s) dans {args.out}")
    return 0


def cmd_set_password(args, cfg):
    if not cfg.mail.username:
        print("Renseigne mail.username dans mailpilot.toml d'abord.", file=sys.stderr)
        return 1
    print(f"Colle le mot de passe d'application pour {cfg.mail.username} (saisie masquée) :")
    return secrets.keychain_set(cfg.mail.username)


def cmd_notify(args, cfg):
    store = Store(args.db or cfg.db_path)
    msg = notify.build_message(store.deadlines(args.within if args.within is not None else cfg.reminders.default_warn_days), lang=cfg.app.language)
    if not msg:
        print("Aucune échéance proche.")
        return 0
    print(f"{msg[0]}\n{msg[1]}")
    return 0 if notify.send(*msg) else 1


def cmd_daily(args, cfg):
    args.folder, args.force = None, False
    code = cmd_run(args, cfg)
    cmd_notify(args, cfg)  # notifie même si certains mails ont échoué
    return code


def cmd_schedule(args, cfg):
    from .paths import default_config_path
    if args.action == "install":
        cfg_path = args.config or (str(cfg.source) if cfg.source else str(default_config_path()))
        if not Path(cfg_path).exists():
            from .config import save_config
            save_config(cfg, cfg_path)
        schedule.install(args.at, cfg_path)
        print(f"Tâche installée : `mailpilot daily` chaque jour à {args.at}. Journal : {schedule.LOG}")
        print("Si l'ordinateur est éteint à cette heure, elle ne s'exécutera pas. Ollama doit tourner.")
    else:
        print("Tâche supprimée." if schedule.uninstall() else "Aucune tâche installée.")
    return 0


def _ping(port: int) -> dict:
    import json
    import urllib.request
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/ping", timeout=1) as r:
            return json.load(r)
    except Exception:  # noqa: BLE001 - port libre, autre programme, etc.
        return {}


def _is_mailpilot(port: int) -> bool:
    """Une instance de CETTE version tourne-t-elle déjà ? (une ancienne version ne compte pas :
    on ne rouvrirait sinon que l'ancienne interface après une mise à jour)"""
    info = _ping(port)
    return info.get("app") == "mailpilot" and info.get("version") == __version__


def cmd_serve(args, cfg):
    import webbrowser

    from .web import Api, make_server
    db = str(args.db or cfg.db_path)
    server = port = None
    for p in range(args.port, args.port + 10):
        if _is_mailpilot(p):  # déjà lancé : on rouvre simplement la page
            print(f"mailpilot tourne déjà : http://127.0.0.1:{p}/")
            if not args.no_open:
                webbrowser.open(f"http://127.0.0.1:{p}/")
            return 0
        try:
            server, port = make_server(Api(cfg, db, p), p), p
            break
        except OSError:
            old = _ping(p)
            if old.get("app") == "mailpilot":  # une ancienne version occupe ce port
                print(f"(une ancienne version de mailpilot tourne sur le port {p} : on en prend un autre)")
            continue
    if server is None:
        print(f"Aucun port libre entre {args.port} et {args.port + 9}.", file=sys.stderr)
        return 1
    url = f"http://127.0.0.1:{port}/"
    print(f"Interface sur {url} (accessible uniquement depuis cet ordinateur). Ctrl+C pour arrêter.")
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt.")
    finally:
        server.server_close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="mailpilot", description="Agent IA pour trier et résumer tes mails.")
    p.add_argument("--version", action="version", version=__version__)
    p.add_argument("-c", "--config", help="chemin du fichier de config (défaut : ./mailpilot.toml)")
    p.add_argument("--db", help="chemin de la base SQLite (défaut : celui de la config)")
    sub = p.add_subparsers(dest="cmd")  # sans commande : ouvre l'interface (double-clic)

    sub.add_parser("init", help="crée mailpilot.toml").set_defaults(fn=cmd_init)

    r = sub.add_parser("run", help="lit les nouveaux mails et les analyse")
    r.add_argument("--folder", help="lire un dossier de .eml au lieu d'IMAP (test/démo)")
    r.add_argument("--force", action="store_true", help="ré-analyser les mails déjà vus")
    r.set_defaults(fn=cmd_run)

    d = sub.add_parser("digest", help="résumé markdown des mails récents")
    d.add_argument("--days", type=int, default=1, help="fenêtre d'analyse en jours (défaut 1)")
    d.add_argument("--within", type=int, help="inclure les échéances des N prochains jours")
    d.add_argument("--out", help="écrire dans un fichier")
    d.set_defaults(fn=cmd_digest)

    dl = sub.add_parser("deadlines", help="liste les échéances proches ou en retard")
    dl.add_argument("--within", type=int, help="horizon en jours")
    dl.set_defaults(fn=cmd_deadlines)

    dn = sub.add_parser("done", help="marque une échéance comme faite")
    dn.add_argument("id", type=int)
    dn.set_defaults(fn=cmd_done)

    ics = sub.add_parser("ics", help="exporte les échéances en .ics (calendrier)")
    ics.add_argument("--within", type=int, default=60)
    ics.add_argument("--out", default="mailpilot.ics")
    ics.set_defaults(fn=cmd_ics)

    sub.add_parser("set-password", help="stocke le mot de passe dans le Trousseau macOS").set_defaults(fn=cmd_set_password)

    n = sub.add_parser("notify", help="notification native des échéances proches")
    n.add_argument("--within", type=int, help="horizon en jours")
    n.set_defaults(fn=cmd_notify)

    dy = sub.add_parser("daily", help="run + notification (pour la planification)")
    dy.add_argument("--within", type=int, help="horizon en jours")
    dy.set_defaults(fn=cmd_daily)

    sc = sub.add_parser("schedule", help="installe/supprime l'exécution quotidienne (macOS)")
    sc.add_argument("action", choices=["install", "uninstall"])
    sc.add_argument("--at", default="08:00", help="heure HH:MM (défaut 08:00)")
    sc.set_defaults(fn=cmd_schedule)

    sv = sub.add_parser("serve", help="interface web locale")
    sv.add_argument("--port", type=int, default=8765)
    sv.add_argument("--no-open", action="store_true", help="ne pas ouvrir le navigateur")
    sv.set_defaults(fn=cmd_serve)
    return p


def main(argv: list[str] | None = None) -> int:
    argv = [a for a in (sys.argv[1:] if argv is None else argv) if not a.startswith("-psn")]  # macOS double-clic
    args = build_parser().parse_args(argv)
    if not getattr(args, "fn", None):  # aucune commande : interface web
        args = build_parser().parse_args([*argv, "serve"])
    try:
        cfg = load_config(args.config)
        return args.fn(args, cfg)
    except (FileNotFoundError, RuntimeError, ValueError, LLMError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
