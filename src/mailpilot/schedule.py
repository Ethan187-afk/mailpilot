"""Exécution quotidienne automatique : launchd (macOS), Planificateur de tâches (Windows),
cron (Linux). La commande lancée est `mailpilot daily`."""
from __future__ import annotations

import os
import plistlib
import re
import subprocess
import sys
from pathlib import Path

from .paths import log_path

LABEL = "com.mailpilot.daily"
TASK = "mailpilot"
CRON_MARK = "# mailpilot"
PLIST = Path("~/Library/LaunchAgents").expanduser() / f"{LABEL}.plist"
LOG = log_path()


class ScheduleError(RuntimeError):
    pass


def daily_command(config: str) -> list[str]:
    """Commande à exécuter : l'exécutable packagé tel quel, ou `python -m mailpilot` en dev."""
    base = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, "-m", "mailpilot"]
    return [*base, "-c", config, "daily"]


def parse_time(at: str) -> tuple[int, int]:
    m = re.fullmatch(r"([01]?\d|2[0-3]):([0-5]\d)", at.strip())
    if not m:
        raise ValueError(f"Heure invalide : {at!r} (attendu HH:MM)")
    return int(m.group(1)), int(m.group(2))


def build_plist(hour: int, minute: int, config: str, workdir: str) -> bytes:
    return plistlib.dumps({
        "Label": LABEL,
        "ProgramArguments": daily_command(config),
        "WorkingDirectory": workdir,
        "StartCalendarInterval": {"Hour": hour, "Minute": minute},
        "StandardOutPath": str(LOG),
        "StandardErrorPath": str(LOG),
    })


def _run(*args: str, input: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(list(args), capture_output=True, text=True, input=input)


def supported() -> bool:
    return sys.platform in ("darwin", "win32") or sys.platform.startswith("linux")


def install(at: str, config: str) -> None:
    hour, minute = parse_time(at)
    config_path = Path(config).expanduser().resolve()
    if not config_path.exists():
        raise FileNotFoundError(f"Config introuvable : {config_path}")
    cmd = daily_command(str(config_path))
    LOG.parent.mkdir(parents=True, exist_ok=True)
    if sys.platform == "darwin":
        PLIST.parent.mkdir(parents=True, exist_ok=True)
        PLIST.write_bytes(build_plist(hour, minute, str(config_path), str(config_path.parent)))
        domain = f"gui/{os.getuid()}"
        _run("launchctl", "bootout", domain, str(PLIST))  # ignore l'erreur si pas encore chargé
        r = _run("launchctl", "bootstrap", domain, str(PLIST))
        if r.returncode != 0:
            raise ScheduleError(r.stderr.strip() or "launchctl a échoué")
    elif sys.platform == "win32":
        r = _run("schtasks", "/Create", "/SC", "DAILY", "/TN", TASK, "/TR", subprocess.list2cmdline(cmd),
                 "/ST", f"{hour:02d}:{minute:02d}", "/F")
        if r.returncode != 0:
            raise ScheduleError((r.stderr or r.stdout).strip())
    elif sys.platform.startswith("linux"):
        line = f"{minute} {hour} * * * {' '.join(_shq(c) for c in cmd)} >> {_shq(str(LOG))} 2>&1 {CRON_MARK}"
        existing = _run("crontab", "-l")
        current = existing.stdout if existing.returncode == 0 else ""
        kept = [ln for ln in current.splitlines() if CRON_MARK not in ln]
        r = _run("crontab", "-", input="\n".join([*kept, line]) + "\n")
        if r.returncode != 0:
            raise ScheduleError(r.stderr.strip() or "crontab a échoué")
    else:
        raise ScheduleError("système non supporté")


def _shq(s: str) -> str:
    import shlex
    return shlex.quote(s)


def uninstall() -> bool:
    if sys.platform == "darwin":
        if not PLIST.exists():
            return False
        _run("launchctl", "bootout", f"gui/{os.getuid()}", str(PLIST))
        PLIST.unlink()
        return True
    if sys.platform == "win32":
        return _run("schtasks", "/Delete", "/TN", TASK, "/F").returncode == 0
    if sys.platform.startswith("linux"):
        r = _run("crontab", "-l")
        if r.returncode != 0 or CRON_MARK not in r.stdout:
            return False
        kept = [ln for ln in r.stdout.splitlines() if CRON_MARK not in ln]
        _run("crontab", "-", input="\n".join(kept) + ("\n" if kept else ""))
        return True
    return False


def is_installed() -> bool:
    if sys.platform == "darwin":
        return PLIST.exists()
    if sys.platform == "win32":
        return _run("schtasks", "/Query", "/TN", TASK).returncode == 0
    if sys.platform.startswith("linux"):
        r = _run("crontab", "-l")
        return r.returncode == 0 and CRON_MARK in r.stdout
    return False
