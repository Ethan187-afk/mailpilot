"""Stockage des secrets (mot de passe d'application, clé API) dans le coffre du système :
macOS = Trousseau, Windows = fichier chiffré par DPAPI (lié à ton compte Windows), Linux = fichier
privé (chmod 600) NON chiffré pour l'instant. Jamais dans mailpilot.toml.

Les noms : le mot de passe mail est rangé sous l'adresse e-mail (compatible avec l'ancienne
commande `set-password`), la clé d'une IA sous « llm:<fournisseur> »."""
from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import sys

from .config import MailConfig
from .paths import config_dir

SERVICE = "mailpilot"
KEYCHAIN_SERVICE = SERVICE  # nom historique


def llm_secret_name(provider: str) -> str:
    return f"llm:{provider}"


# ---- macOS ------------------------------------------------------------------
def _mac_get(name: str) -> str:
    r = subprocess.run(["security", "find-generic-password", "-s", SERVICE, "-a", name, "-w"],
                       capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def _mac_set(name: str, value: str) -> bool:
    # `security` n'accepte le secret qu'en argument (visible une fraction de seconde dans `ps`
    # pour les autres processus de CE compte) : acceptable pour un poste personnel.
    r = subprocess.run(["security", "add-generic-password", "-U", "-s", SERVICE, "-a", name, "-w", value],
                       capture_output=True, text=True)
    return r.returncode == 0


def _mac_delete(name: str) -> None:
    subprocess.run(["security", "delete-generic-password", "-s", SERVICE, "-a", name], capture_output=True)


# ---- fichier (Windows chiffré DPAPI, sinon chmod 600) ------------------------------
def _file() -> "os.PathLike":
    return config_dir() / "secrets.json"


def _load() -> dict:
    try:
        return json.loads(_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save(data: dict) -> None:
    f = _file()
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(data), encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    os.replace(tmp, f)


def _dpapi(data: bytes, protect: bool) -> bytes:
    import ctypes
    from ctypes import wintypes

    class Blob(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]

    buf = ctypes.create_string_buffer(data, len(data))
    src, out = Blob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), Blob()
    fn = ctypes.windll.crypt32.CryptProtectData if protect else ctypes.windll.crypt32.CryptUnprotectData
    if not fn(ctypes.byref(src), None, None, None, None, 0, ctypes.byref(out)):
        raise OSError("DPAPI a échoué")
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(out.pbData)


def _file_get(name: str) -> str:
    raw = _load().get(name, "")
    if not raw:
        return ""
    try:
        if sys.platform == "win32":
            return _dpapi(base64.b64decode(raw), False).decode()
        return base64.b64decode(raw).decode()
    except (OSError, ValueError):
        return ""


def _file_set(name: str, value: str) -> bool:
    data = _load()
    blob = value.encode()
    data[name] = base64.b64encode(_dpapi(blob, True) if sys.platform == "win32" else blob).decode()
    _save(data)
    return True


def _file_delete(name: str) -> None:
    data = _load()
    if data.pop(name, None) is not None:
        _save(data)


# ---- API --------------------------------------------------------------------
def _use_mac() -> bool:
    return sys.platform == "darwin" and not os.environ.get("MAILPILOT_HOME") and shutil.which("security") is not None


def get_secret(name: str) -> str:
    return _mac_get(name) if _use_mac() else _file_get(name)


def set_secret(name: str, value: str) -> bool:
    if not value:
        delete_secret(name)
        return True
    return _mac_set(name, value) if _use_mac() else _file_set(name, value)


def delete_secret(name: str) -> None:
    _mac_delete(name) if _use_mac() else _file_delete(name)


def has_secret(name: str) -> bool:
    return bool(get_secret(name))


# ---- raccourcis ---------------------------------------------------------------
def get_password(cfg: MailConfig) -> str:
    return os.environ.get(cfg.password_env, "") or (get_secret(cfg.username) if cfg.username else "")


# compat CLI : `mailpilot set-password`
def keychain_get(account: str) -> str:
    return get_secret(account)


def keychain_set(account: str) -> int:
    import getpass
    value = getpass.getpass()
    return 0 if set_secret(account, value) else 1
