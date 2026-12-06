"""Sources de mails. La lecture est toujours en lecture seule (IMAP readonly, BODY.PEEK).
Les actions (ranger, corbeille) sont dans actions.py et ne se font que si l'utilisateur les active."""
from __future__ import annotations

import imaplib
from collections.abc import Iterator
from datetime import date, timedelta
from pathlib import Path

from .config import MailConfig
from .errors import MailError, classify_imap
from .secrets import get_password
from .models import Email
from .parse import parse_message

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _imap_date(d: date) -> str:  # indépendant de la locale
    return f"{d.day:02d}-{_MONTHS[d.month - 1]}-{d.year}"


def connect(cfg: MailConfig, readonly: bool = True) -> imaplib.IMAP4_SSL:
    password = get_password(cfg)
    if not password:
        raise MailError("Aucun mot de passe enregistré.", "nopassword")
    try:
        conn = imaplib.IMAP4_SSL(cfg.host, cfg.port, timeout=30)
        conn.login(cfg.username, password)
        typ, _ = conn.select(f'"{cfg.folder}"', readonly=readonly)
    except (imaplib.IMAP4.error, OSError) as e:
        raise classify_imap(e, cfg.host) from e
    if typ != "OK":
        raise MailError(f"Dossier introuvable : {cfg.folder}", "folder")
    return conn


def _search(conn, cfg: MailConfig) -> list[bytes]:
    since = _imap_date(date.today() - timedelta(days=cfg.since_days))
    _, data = conn.uid("SEARCH", None, "SINCE", since)
    return data[0].split()


def check_imap(cfg: MailConfig) -> int:
    """Teste la connexion (sans rien télécharger) ; retourne le nombre de mails de la période."""
    conn = connect(cfg)
    try:
        return len(_search(conn, cfg))
    except (imaplib.IMAP4.error, OSError) as e:
        raise classify_imap(e, cfg.host) from e
    finally:
        try:
            conn.logout()
        except Exception:
            pass


def fetch_imap(cfg: MailConfig) -> Iterator[Email]:
    conn = connect(cfg)
    try:
        for uid in _search(conn, cfg)[-cfg.max_emails:]:
            _, msg = conn.uid("FETCH", uid, "(BODY.PEEK[])")
            if msg and isinstance(msg[0], tuple):
                m = parse_message(msg[0][1], uid.decode())
                m.account, m.folder = cfg.username, cfg.folder
                yield m
    except (imaplib.IMAP4.error, OSError) as e:
        raise classify_imap(e, cfg.host) from e
    finally:
        try:
            conn.logout()
        except Exception:
            pass


def fetch_folder(path: str, limit: int = 50) -> Iterator[Email]:
    files = sorted(Path(path).expanduser().glob("*.eml"))[:limit]
    if not files:
        raise FileNotFoundError(f"Aucun fichier .eml dans {path}")
    for f in files:
        yield parse_message(f.read_bytes(), f.name)


def fetch(cfg: MailConfig) -> Iterator[Email]:
    if cfg.type == "imap":
        return fetch_imap(cfg)
    if cfg.type == "folder":
        return fetch_folder(cfg.path, cfg.max_emails)
    raise ValueError(f"mail.type inconnu : {cfg.type!r} (imap | folder)")
