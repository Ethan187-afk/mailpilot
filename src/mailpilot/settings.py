"""Lecture/écriture validée des réglages depuis l'interface (liste blanche : rien d'autre
ne peut être modifié, et jamais de secret)."""
from __future__ import annotations

import re
from dataclasses import asdict

from .config import Config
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


def _time(v):
    parse_time(str(v))
    return str(v).strip()


SCHEMA = {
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
    for section, values in data.items():
        if section not in SCHEMA or not isinstance(values, dict):
            continue
        target = getattr(cfg, section)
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
    return changed


def export_settings(cfg: Config) -> dict:
    out = {s: {k: v for k, v in asdict(getattr(cfg, s)).items() if k in SCHEMA[s]} for s in SCHEMA}
    out["mail"].pop("type", None)
    return out
