from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from .models import Analysis, Email

SCHEMA = """
CREATE TABLE IF NOT EXISTS emails (
    key TEXT PRIMARY KEY, sender TEXT, subject TEXT, date TEXT,
    category TEXT, priority INTEGER, summary TEXT, action_required INTEGER,
    analyzed_at TEXT, handled INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS deadlines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email_key TEXT NOT NULL, due TEXT NOT NULL, description TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0,
    UNIQUE(email_key, due, description)
);
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT NOT NULL, email_key TEXT NOT NULL,
    account TEXT NOT NULL, op TEXT NOT NULL, src TEXT NOT NULL, dest TEXT NOT NULL,
    message_id TEXT NOT NULL DEFAULT '', subject TEXT NOT NULL DEFAULT '',
    undone INTEGER NOT NULL DEFAULT 0
);
"""
_NEW_EMAIL_COLS = {"account": "TEXT NOT NULL DEFAULT ''", "uid": "TEXT NOT NULL DEFAULT ''",
                   "folder": "TEXT NOT NULL DEFAULT ''", "message_id": "TEXT NOT NULL DEFAULT ''",
                   "organized": "INTEGER NOT NULL DEFAULT 0"}

MANUAL = "manual"  # email_key des échéances ajoutées à la main

_DEADLINE_COLS = """d.id, d.due, d.description, d.done, d.email_key,
    COALESCE(e.subject, 'Ajoutée manuellement') AS subject, COALESCE(e.sender, '') AS sender"""


class Store:
    def __init__(self, path: str | Path):
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path))
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        # migration : bases créées avant l'ajout de `handled`
        cols = {r["name"] for r in self.db.execute("PRAGMA table_info(emails)")}
        if "handled" not in cols:
            self.db.execute("ALTER TABLE emails ADD COLUMN handled INTEGER NOT NULL DEFAULT 0")
        for name, decl in _NEW_EMAIL_COLS.items():
            if name not in cols:
                self.db.execute(f"ALTER TABLE emails ADD COLUMN {name} {decl}")
        self.db.commit()

    def close(self) -> None:
        self.db.close()

    # --- mails -------------------------------------------------------------
    def seen(self, key: str) -> bool:
        return self.db.execute("SELECT 1 FROM emails WHERE key=?", (key,)).fetchone() is not None

    def save(self, email: Email, a: Analysis) -> None:
        with self.db:
            self.db.execute(
                """INSERT INTO emails (key, sender, subject, date, category, priority, summary,
                                       action_required, analyzed_at, account, uid, folder, message_id)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(key) DO UPDATE SET sender=excluded.sender, subject=excluded.subject,
                     date=excluded.date, category=excluded.category, priority=excluded.priority,
                     summary=excluded.summary, action_required=excluded.action_required,
                     analyzed_at=excluded.analyzed_at, account=excluded.account, uid=excluded.uid,
                     folder=excluded.folder, message_id=excluded.message_id""",  # `handled`, `organized` conservés
                (email.key, email.sender, email.subject,
                 email.date.isoformat() if email.date else None,
                 a.category, a.priority, a.summary, int(a.action_required),
                 datetime.now().isoformat(timespec="seconds"),
                 email.account, email.uid, email.folder, email.message_id),
            )
            # réanalyse : les anciennes échéances non terminées sont remplacées, pas cumulées
            self.db.execute("DELETE FROM deadlines WHERE email_key = ? AND done = 0", (email.key,))
            for d in a.deadlines:
                self.db.execute(
                    "INSERT OR IGNORE INTO deadlines (email_key, due, description) VALUES (?,?,?)",
                    (email.key, d.due, d.description),
                )

    def recent(self, days: int) -> list[sqlite3.Row]:
        since = (datetime.now() - timedelta(days=days)).isoformat(timespec="seconds")
        return self.db.execute(
            "SELECT * FROM emails WHERE analyzed_at >= ? ORDER BY priority DESC, date DESC", (since,)
        ).fetchall()

    def list_emails(self, q: str = "", category: str = "", min_priority: int = 1,
                    todo_only: bool = False, days: int = 0, sort: str = "date",
                    limit: int = 300, account: str = "") -> list[dict]:
        sql, args = ["SELECT * FROM emails WHERE priority >= ?"], [min_priority]
        if account:
            sql.append("AND account = ?")
            args.append(account)
        if q.strip():
            like = "%" + q.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
            sql.append("AND (subject LIKE ? ESCAPE '\\' OR sender LIKE ? ESCAPE '\\' OR summary LIKE ? ESCAPE '\\')")
            args += [like] * 3
        if category:
            sql.append("AND category = ?")
            args.append(category)
        if todo_only:
            sql.append("AND action_required = 1 AND handled = 0")
        if days:
            sql.append("AND substr(COALESCE(date, analyzed_at), 1, 10) >= ?")
            args.append((date.today() - timedelta(days=days)).isoformat())
        order = "priority DESC, COALESCE(date, analyzed_at) DESC" if sort == "priority" \
            else "COALESCE(date, analyzed_at) DESC"
        sql.append(f"ORDER BY {order} LIMIT ?")
        args.append(limit)
        rows = [dict(r) for r in self.db.execute(" ".join(sql), args)]
        if rows:
            marks = ",".join("?" * len(rows))
            by_key: dict[str, list] = {}
            for d in self.db.execute(
                f"SELECT id, due, description, done, email_key FROM deadlines "
                f"WHERE email_key IN ({marks}) ORDER BY due", [r["key"] for r in rows]
            ):
                by_key.setdefault(d["email_key"], []).append(dict(d))
            for r in rows:
                r["deadlines"] = by_key.get(r["key"], [])
        return rows

    def update_email(self, key: str, *, category: str | None = None,
                     priority: int | None = None, handled: bool | None = None) -> bool:
        sets, args = [], []
        if category is not None:
            sets.append("category = ?"); args.append(category)
        if priority is not None:
            sets.append("priority = ?"); args.append(min(5, max(1, int(priority))))
        if handled is not None:
            sets.append("handled = ?"); args.append(int(handled))
        if not sets:
            return False
        with self.db:
            cur = self.db.execute(f"UPDATE emails SET {', '.join(sets)} WHERE key = ?", [*args, key])
        return cur.rowcount > 0

    # --- actions sur la boîte (rangement, corbeille) --------------------------
    def to_organize(self, account: str) -> list[dict]:
        """Mails d'un compte lus dans leur dossier d'origine et pas encore rangés."""
        return [dict(r) for r in self.db.execute(
            "SELECT * FROM emails WHERE account = ? AND organized = 0 AND uid != '' ORDER BY priority DESC",
            (account,))]

    def mark_organized(self, key: str, folder: str) -> None:
        with self.db:
            self.db.execute("UPDATE emails SET organized = 1, folder = ? WHERE key = ?", (folder, key))

    def log_action(self, *, email_key: str, account: str, op: str, src: str, dest: str,
                   message_id: str, subject: str) -> int:
        with self.db:
            cur = self.db.execute(
                "INSERT INTO actions (ts, email_key, account, op, src, dest, message_id, subject) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (datetime.now().isoformat(timespec="seconds"), email_key, account, op, src, dest,
                 message_id, subject[:200]))
        return cur.lastrowid

    def list_actions(self, limit: int = 100) -> list[dict]:
        return [dict(r) for r in self.db.execute(
            "SELECT * FROM actions ORDER BY id DESC LIMIT ?", (limit,))]

    def get_action(self, action_id: int) -> dict | None:
        r = self.db.execute("SELECT * FROM actions WHERE id = ?", (action_id,)).fetchone()
        return dict(r) if r else None

    def mark_undone(self, action_id: int) -> None:
        with self.db:
            a = self.db.execute("SELECT email_key, src FROM actions WHERE id = ?", (action_id,)).fetchone()
            self.db.execute("UPDATE actions SET undone = 1 WHERE id = ?", (action_id,))
            if a:  # le mail est de retour : il pourra être rangé à nouveau
                self.db.execute("UPDATE emails SET organized = 0, folder = ? WHERE key = ?",
                                (a["src"], a["email_key"]))

    # --- échéances ---------------------------------------------------------
    def deadlines(self, within_days: int, today: date | None = None) -> list[sqlite3.Row]:
        """Échéances non terminées : en retard + celles des `within_days` prochains jours."""
        today = today or date.today()
        limit = (today + timedelta(days=within_days)).isoformat()
        return self.db.execute(
            f"""SELECT {_DEADLINE_COLS} FROM deadlines d LEFT JOIN emails e ON e.key = d.email_key
                WHERE d.done = 0 AND d.due <= ? ORDER BY d.due""",
            (limit,),
        ).fetchall()

    def list_deadlines(self, include_done: bool = False) -> list[dict]:
        return [dict(r) for r in self.db.execute(
            f"""SELECT {_DEADLINE_COLS} FROM deadlines d LEFT JOIN emails e ON e.key = d.email_key
                WHERE (? OR d.done = 0) ORDER BY d.done, d.due""",
            (int(include_done),),
        )]

    def mark_done(self, deadline_id: int, done: bool = True) -> bool:
        with self.db:
            cur = self.db.execute("UPDATE deadlines SET done=? WHERE id=?", (int(done), deadline_id))
        return cur.rowcount > 0

    def add_deadline(self, due: str, description: str, email_key: str = MANUAL) -> int:
        due = date.fromisoformat(due).isoformat()  # ValueError si invalide
        description = description.strip()[:200]
        if not description:
            raise ValueError("Description vide.")
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO deadlines (email_key, due, description) VALUES (?,?,?)",
                (email_key, due, description),
            )
        return self.db.execute(
            "SELECT id FROM deadlines WHERE email_key=? AND due=? AND description=?",
            (email_key, due, description),
        ).fetchone()["id"]

    def snooze(self, deadline_id: int, days: int, today: date | None = None) -> bool:
        """Reporte de `days` jours à partir de max(échéance, aujourd'hui)."""
        today = today or date.today()
        row = self.db.execute("SELECT due FROM deadlines WHERE id=?", (deadline_id,)).fetchone()
        if not row:
            return False
        new_due = (max(date.fromisoformat(row["due"]), today) + timedelta(days=days)).isoformat()
        try:
            with self.db:
                self.db.execute("UPDATE deadlines SET due=? WHERE id=?", (new_due, deadline_id))
        except sqlite3.IntegrityError:  # même échéance déjà présente à cette date
            return False
        return True

    def delete_deadline(self, deadline_id: int) -> bool:
        with self.db:
            cur = self.db.execute("DELETE FROM deadlines WHERE id=?", (deadline_id,))
        return cur.rowcount > 0

    def clear_demo(self) -> int:
        """Supprime les mails d'exemple (et leurs échéances)."""
        with self.db:
            self.db.execute("DELETE FROM deadlines WHERE email_key LIKE '<demo-%'")
            cur = self.db.execute("DELETE FROM emails WHERE key LIKE '<demo-%'")
        return cur.rowcount

    # --- méta / stats ------------------------------------------------------
    def set_meta(self, k: str, v: str) -> None:
        with self.db:
            self.db.execute("INSERT INTO meta (k, v) VALUES (?, ?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, v))

    def get_meta(self, k: str, default: str = "") -> str:
        row = self.db.execute("SELECT v FROM meta WHERE k=?", (k,)).fetchone()
        return row["v"] if row else default

    def summary(self, today: date | None = None) -> dict:
        today = today or date.today()
        iso = today.isoformat()
        one = lambda sql, *a: self.db.execute(sql, a).fetchone()[0]  # noqa: E731
        return {
            "overdue": one("SELECT COUNT(*) FROM deadlines WHERE done=0 AND due < ?", iso),
            "week": one("SELECT COUNT(*) FROM deadlines WHERE done=0 AND due >= ? AND due <= ?",
                        iso, (today + timedelta(days=7)).isoformat()),
            "todo": one("SELECT COUNT(*) FROM emails WHERE action_required=1 AND handled=0"),
            "today": one("SELECT COUNT(*) FROM emails WHERE substr(analyzed_at,1,10) = ?", iso),
            "total": one("SELECT COUNT(*) FROM emails"),
            "organized": one("SELECT COUNT(*) FROM actions WHERE undone = 0"),
        }
