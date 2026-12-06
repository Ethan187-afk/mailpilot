"""Emplacements des fichiers selon le système. `MAILPILOT_HOME` force un dossier unique
(version portable, tests)."""
from __future__ import annotations

import os
import sys
from pathlib import Path


def _home_override() -> Path | None:
    v = os.environ.get("MAILPILOT_HOME")
    return Path(v).expanduser() if v else None


def config_dir() -> Path:
    if (h := _home_override()):
        return h
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "mailpilot"
    if sys.platform == "win32":
        return Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming") / "mailpilot"
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "mailpilot"


def data_dir() -> Path:
    if (h := _home_override()):
        return h
    if sys.platform == "darwin":
        return config_dir()
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "mailpilot"
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "mailpilot"


def default_config_path() -> Path:
    return config_dir() / "config.toml"


def default_db_path() -> Path:
    return data_dir() / "mailpilot.db"


def log_path() -> Path:
    if sys.platform == "darwin" and not _home_override():
        return Path.home() / "Library" / "Logs" / "mailpilot.log"
    return data_dir() / "mailpilot.log"
