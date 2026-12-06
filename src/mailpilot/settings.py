"""Lecture/écriture validée des réglages depuis l'interface (liste blanche : rien d'autre
ne peut être modifié, et jamais de secret)."""
from __future__ import annotations

import re
from dataclasses import asdict

from .config import Config, MailConfig
from .llm import PROVIDERS
from .schedule import parse_time

def _str(v, maxlen: int) -> str:
    if not isinstance(v, str):
        raise ValueError("texte attendu")
    v = v.strip()
    if len(v) > maxlen:
        raise ValueError(f"trop long (max {maxlen})")
    return v


def _int(lo: int, hi: int):
    def f(v):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or int(v) != v:
            raise ValueError("nombre entier attendu")
        if not lo <= int(v) <= hi:
            raise ValueError(f"entre {lo} et {hi}")
        return int(v)
    return f


def _bool(v):
    if not isinstance(v, bool):
        raise ValueError("oui/non attendu")
    return v


def _choice(*options):
    def f(v):
        if v not in options:
            raise ValueError("valeur inconnue")
        return v
    return f


def _hostname(v):
    v = _str(v, 253)
    if v and not re.fullmatch(r"[A-Za-z0-9.\-]+", v):
        raise ValueError("nom de serveur invalide")
    return v


def _url(v):
    v = _str(v, 300)
    if v and not re.match(r"https?://", v):
        raise ValueError("adresse http(s) attendue")
    return v


def _categories(v):
    if not isinstance(v, list) or not 1 <= len(v) <= 30:
        raise ValueError("1 à 30 catégories")
    out = []
    for c in v:
        c = _str(c, 40).lower()
        if c and c not in out:
            out.append(c)
    if not out:
        raise ValueError("au moins une catégorie")
    return out


def _str_list(maxn: int, maxlen: int, lower: bool = True):
    def f(v):
        if not isinstance(v, list) or len(v) > maxn:
            raise ValueError(f"liste de {maxn} éléments maximum")
        out = []
        for x in v:
            x = _str(x, maxlen)
            x = x.lower() if lower else x
            if x and x not in out:
                out.append(x)
        return out
    return f


def _folder_prefix(v):
    v = _str(v, 40)
    if re.search(r'["\\*%\r\n]', v):
        raise ValueError("caractères interdits")
    return v


def _time(v):
    parse_time(str(v))
    return str(v).strip()


ACCOUNT_SCHEMA = {"host": _hostname, "port": _int(1, 65535), "username": lambda v: _str(v, 254),
                  "name": lambda v: _str(v, 60), "folder": lambda v: _str(v, 100) or "INBOX",
                  "since_days": _int(1, 90), "max_emails": _int(1, 500),
                  "preset": _choice("", "gmail", "icloud", "yahoo", "outlook", "other")}

SCHEMA = {
    "organize": {"enabled": _bool, "promos": _choice("trash", "archive", "keep"), "use_folders": _bool,
                 "folder_prefix": _folder_prefix, "keep_in_inbox": _str_list(30, 40),
                 "keep_priority": _int(2, 5), "never_touch": _str_list(50, 100), "max_per_run": _int(1, 500)},
    "mail": {"host": _hostname, "port": _int(1, 65535), "username": lambda v: _str(v, 254),
             "folder": lambda v: _str(v, 100) or "INBOX", "since_days": _int(1, 90),
             "max_emails": _int(1, 500), "preset": _choice("", "gmail", "icloud", "yahoo", "outlook", "other")},
    "llm": {"provider": _choice(*PROVIDERS), "model": lambda v: _str(v, 100), "base_url": _url,
            "timeout": _int(10, 900)},
    "agent": {"language": lambda v: _str(v, 30) or "français", "categories": _categories,
              "instructions": lambda v: _str(v, 2000), "body_max_chars": _int(500, 20000)},
    "reminders": {"default_warn_days": _int(0, 30), "daily_enabled": _bool, "daily_time": _time},
    "app": {"language": _choice("fr", "en"), "setup_done": _bool},
}


def apply_settings(cfg: Config, data: dict) -> list[str]:
    """Applique les réglages reçus ; lève ValueError('section.clé : raison') si l'un est invalide.
    Rien n'est modifié si une valeur est invalide. Retourne les clés changées."""
    staged: list[tuple[object, str, object]] = []
    new_accounts = _accounts(cfg, data["accounts"]) if "accounts" in data else None
    for section, values in data.items():
        if section not in SCHEMA or not isinstance(values, dict):
            continue
        target = cfg.mail if section == "mail" else getattr(cfg, section)
        for key, raw in values.items():
            check = SCHEMA[section].get(key)
            if check is None:
                continue
            try:
                staged.append((target, key, check(raw), f"{section}.{key}"))
            except ValueError as e:
                raise ValueError(f"{section}.{key} : {e}") from None
    changed = []
    for target, key, value, name in staged:
        if getattr(target, key) != value:
            setattr(target, key, value)
            changed.append(name)
    if new_accounts is not None and [asdict(a) for a in new_accounts] != [asdict(a) for a in cfg.accounts]:
        cfg.accounts = new_accounts
        changed.append("accounts")
    return changed


def _accounts(cfg: Config, raw) -> list[MailConfig]:
    if not isinstance(raw, list) or not 1 <= len(raw) <= 10:
        raise ValueError("accounts : 1 à 10 comptes")
    by_user = {a.username: a for a in cfg.accounts}
    out = []
    for i, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError(f"accounts[{i}] : objet attendu")
        base = by_user.get(str(item.get("username", "")).strip())
        acct = MailConfig(**asdict(base)) if base else MailConfig()  # garde type/password_env/path
        for key, check in ACCOUNT_SCHEMA.items():
            if key in item:
                try:
                    setattr(acct, key, check(item[key]))
                except ValueError as e:
                    raise ValueError(f"accounts[{i}].{key} : {e}") from None
        out.append(acct)
    return out


def export_settings(cfg: Config) -> dict:
    out = {s: {k: v for k, v in asdict(getattr(cfg, s)).items() if k in SCHEMA[s]} for s in SCHEMA}
    out.pop("mail", None)
    out["accounts"] = [{k: v for k, v in asdict(a).items() if k in ACCOUNT_SCHEMA} for a in cfg.accounts]
    return out
