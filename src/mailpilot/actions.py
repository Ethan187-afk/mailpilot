"""Actions sur la boîte mail : ranger dans des dossiers, mettre les pubs à la corbeille, annuler.

Garde-fous (voir SECURITY.md) :
- désactivé par défaut ; chaque action est écrite dans un journal et peut être annulée ;
- jamais de suppression définitive : « corbeille » = déplacer dans le dossier Corbeille du serveur ;
- un mail important (priorité haute, « à traiter », catégorie protégée, expéditeur protégé)
  n'est jamais déplacé, quoi que dise le modèle : la décision finale est du code, pas du modèle ;
- un plafond d'actions par exécution."""
from __future__ import annotations

import base64
import imaplib
import re
from dataclasses import dataclass

from .analyzer import PRIORITY_CAPS
from .config import MailConfig, OrganizeConfig
from .errors import MailError, classify_imap
from .sources import connect
from .store import Store

TRASH_FALLBACK = ["Trash", "[Gmail]/Trash", "[Gmail]/Corbeille", "Deleted Items", "Deleted Messages",
                  "INBOX.Trash", "Corbeille"]
ARCHIVE_FALLBACK = ["Archive", "Archives", "[Gmail]/All Mail", "[Gmail]/Tous les messages"]


# ---- noms de dossiers IMAP (UTF-7 modifié, RFC 3501) -----------------------------
def utf7_encode(s: str) -> str:
    out, buf = [], ""

    def flush():
        nonlocal buf
        if buf:
            b64 = base64.b64encode(buf.encode("utf-16-be")).decode().rstrip("=").replace("/", ",")
            out.append(f"&{b64}-")
            buf = ""

    for ch in s:
        if 0x20 <= ord(ch) <= 0x7E:
            flush()
            out.append("&-" if ch == "&" else ch)
        else:
            buf += ch
    flush()
    return "".join(out)


def utf7_decode(s: str) -> str:
    def rep(m):
        if not m.group(1):
            return "&"
        b64 = m.group(1).replace(",", "/")
        b64 += "=" * (-len(b64) % 4)
        return base64.b64decode(b64).decode("utf-16-be")
    return re.sub(r"&([^-]*)-", rep, s)


def _quote(name: str) -> str:
    return '"' + name.replace("\\", "\\\\").replace('"', '\\"') + '"'


@dataclass
class Folder:
    name: str          # nom brut tel que le serveur l'envoie (UTF-7)
    delim: str
    flags: set[str]

    @property
    def display(self) -> str:
        return utf7_decode(self.name)


_LIST_RE = re.compile(rb'\((?P<fl>[^)]*)\) (?P<d>"(?:[^"\\]|\\.)*"|NIL) (?P<n>.+)$')


def list_folders(conn) -> list[Folder]:
    typ, data = conn.list()
    folders = []
    for raw in data or []:
        if not isinstance(raw, bytes):
            continue
        m = _LIST_RE.match(raw)
        if not m:
            continue
        name = m["n"].decode(errors="replace").strip()
        if name.startswith('"') and name.endswith('"'):
            name = re.sub(r"\\(.)", r"\1", name[1:-1])
        delim = m["d"].decode().strip('"') if m["d"] != b"NIL" else "/"
        flags = {f.decode().lower() for f in m["fl"].split()}
        folders.append(Folder(name, delim, flags))
    return folders


def find_special(folders: list[Folder], flag: str, fallbacks: list[str]) -> Folder | None:
    for f in folders:
        if flag in f.flags:
            return f
    lowered = {f.display.lower(): f for f in folders}
    for name in fallbacks:
        if name.lower() in lowered:
            return lowered[name.lower()]
    return None


# ---- décision (pure, sans réseau) -------------------------------------------------
@dataclass
class Plan:
    key: str
    subject: str
    sender: str
    op: str            # "trash" | "archive" | "folder"
    dest: str          # nom d'affichage du dossier visé ("" = à déterminer sur le serveur)


def _folder_name(category: str, org: OrganizeConfig) -> str:
    clean = re.sub(r'[\\"*%\r\n/.]', "-", category.strip()).strip("-")
    return f"{org.folder_prefix}{clean.capitalize()}"


def decide(row: dict, org: OrganizeConfig) -> Plan | None:
    """Que faire de ce mail ? None = ne pas y toucher."""
    if not row.get("message_id"):
        return None  # sans Message-ID on ne pourrait pas annuler : on ne touche pas
    sender = (row.get("sender") or "").lower()
    if any(p.strip().lower() in sender for p in org.never_touch if p.strip()):
        return None
    cat, prio = row["category"], int(row["priority"])
    base = dict(key=row["key"], subject=row["subject"] or "", sender=row["sender"] or "")
    if cat in PRIORITY_CAPS and prio <= PRIORITY_CAPS[cat] and not row["action_required"]:
        if org.promos == "trash":
            return Plan(**base, op="trash", dest="")
        if org.promos == "archive":
            return Plan(**base, op="archive", dest="")
        return None
    if prio >= org.keep_priority or row["action_required"] or cat in org.keep_in_inbox:
        return None
    if org.use_folders and cat not in PRIORITY_CAPS:
        return Plan(**base, op="folder", dest=_folder_name(cat, org))
    return None


def preview(store: Store, account: str, org: OrganizeConfig) -> list[Plan]:
    plans = [p for r in store.to_organize(account) if (p := decide(r, org))]
    return plans[: org.max_per_run]


# ---- exécution ---------------------------------------------------------------------
def _has(conn, cap: str) -> bool:
    return cap in (getattr(conn, "capabilities", ()) or ())


def _move(conn, uid: str, dest_raw: str) -> None:
    typ, _ = conn.uid("COPY", uid, _quote(dest_raw))
    if typ != "OK":
        raise MailError("copy failed", "folder")
    conn.uid("STORE", uid, "+FLAGS.SILENT", r"(\Deleted)")
    if _has(conn, "UIDPLUS"):
        conn.uid("EXPUNGE", uid)  # ne retire QUE ce mail (sans UIDPLUS il reste simplement marqué)


def _ensure_folder(conn, folders: list[Folder], display: str, delim: str) -> str:
    wanted = display.replace("/", delim) if delim != "/" else display
    for f in folders:
        if f.display.lower() == wanted.lower():
            return f.name
    raw = utf7_encode(wanted)
    typ, _ = conn.create(_quote(raw))
    if typ != "OK":
        raise MailError(f"cannot create {wanted}", "folder")
    folders.append(Folder(raw, delim, set()))
    return raw


def apply_plans(acct: MailConfig, plans: list[Plan], store: Store, *, rows_by_key: dict | None = None) -> dict:
    """Exécute les actions décidées sur UN compte. Retourne {done, failed, skipped}."""
    result = {"done": 0, "failed": 0, "skipped": 0}
    if not plans:
        return result
    rows = rows_by_key or {r["key"]: r for r in store.to_organize(acct.username)}
    conn = connect(acct, readonly=False)
    try:
        folders = list_folders(conn)
        delim = folders[0].delim if folders else "/"
        trash = find_special(folders, "\\trash", TRASH_FALLBACK)
        archive = find_special(folders, "\\archive", ARCHIVE_FALLBACK) or find_special(folders, "\\all", [])
        for p in plans:
            row = rows.get(p.key)
            if row is None:
                result["skipped"] += 1
                continue
            try:
                if p.op == "trash":
                    target = trash
                elif p.op == "archive":
                    target = archive
                else:
                    target = Folder(_ensure_folder(conn, folders, p.dest, delim), delim, set())
                if target is None:
                    result["skipped"] += 1  # pas de corbeille / archive connue : on ne devine pas
                    continue
                _move(conn, row["uid"], target.name)
                store.log_action(email_key=p.key, account=acct.username, op=p.op, src=acct.folder,
                                 dest=target.display, message_id=row["message_id"], subject=p.subject)
                store.mark_organized(p.key, target.display)
                result["done"] += 1
            except (imaplib.IMAP4.error, OSError, MailError):
                result["failed"] += 1
        return result
    except (imaplib.IMAP4.error, OSError) as e:
        raise classify_imap(e, acct.host) from e
    finally:
        try:
            conn.close()
        except Exception:  # noqa: BLE001
            pass
        try:
            conn.logout()
        except Exception:  # noqa: BLE001
            pass


def organize_account(acct: MailConfig, org: OrganizeConfig, store: Store) -> dict:
    return apply_plans(acct, preview(store, acct.username, org), store)


def undo(acct: MailConfig, action: dict, store: Store) -> bool:
    """Remet le mail à sa place d'origine (retrouvé grâce à son Message-ID)."""
    if action["undone"] or not action["message_id"]:
        return False
    conn = connect(MailConfig(**{**acct.__dict__, "folder": utf7_encode(action["dest"])}), readonly=False)
    try:
        typ, data = conn.uid("SEARCH", None, "HEADER", "Message-ID", _quote(action["message_id"]))
        uids = data[0].split() if typ == "OK" and data and data[0] else []
        if not uids:
            return False
        for uid in uids:
            _move(conn, uid.decode(), utf7_encode(action["src"]))
        store.mark_undone(action["id"])
        return True
    except (imaplib.IMAP4.error, OSError) as e:
        raise classify_imap(e, acct.host) from e
    finally:
        try:
            conn.close()
        except Exception:  # noqa: BLE001
            pass
        try:
            conn.logout()
        except Exception:  # noqa: BLE001
            pass
