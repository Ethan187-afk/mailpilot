from __future__ import annotations

import os
import shutil
import subprocess
import sys

_WIN_SCRIPT = (
    "Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing;"
    "$n = New-Object System.Windows.Forms.NotifyIcon; $n.Icon = [System.Drawing.SystemIcons]::Information;"
    "$n.Visible = $true; $n.ShowBalloonTip(10000, $env:MP_TITLE, $env:MP_TEXT, [System.Windows.Forms.ToolTipIcon]::None);"
    "Start-Sleep -Seconds 8; $n.Dispose()"
)


def _applescript_quote(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def build_message(rows, today=None, lang: str = "fr") -> tuple[str, str] | None:
    """(titre, texte) d'une notification d'échéances, ou None s'il n'y a rien à dire."""
    from datetime import date
    today = today or date.today()
    if not rows:
        return None
    late = [r for r in rows if r["due"] < today.isoformat()]
    if lang == "en":
        title = f"mailpilot: {len(rows)} deadline(s)" + (f", {len(late)} overdue" if late else "")
        more = lambda n: f"+ {n} more"  # noqa: E731
    else:
        title = f"mailpilot : {len(rows)} échéance(s)" + (f", {len(late)} en retard" if late else "")
        more = lambda n: f"+ {n} autre(s)"  # noqa: E731
    lines = [f"{r['due'][5:]} {r['description']}" for r in rows[:3]]
    if len(rows) > 3:
        lines.append(more(len(rows) - 3))
    return title, " · ".join(lines)


def send(title: str, text: str) -> bool:
    """Notification native ; retourne False si aucun mécanisme dispo."""
    if sys.platform == "darwin":
        script = f'display notification "{_applescript_quote(text)}" with title "{_applescript_quote(title)}"'
        return subprocess.run(["osascript", "-e", script], capture_output=True).returncode == 0
    if sys.platform == "win32":
        # le texte passe par l'environnement (jamais dans le script) : pas d'injection possible
        env = {**os.environ, "MP_TITLE": title, "MP_TEXT": text}
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        return subprocess.run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", _WIN_SCRIPT],
                              env=env, capture_output=True, creationflags=flags).returncode == 0
    if shutil.which("notify-send"):
        return subprocess.run(["notify-send", title, text]).returncode == 0
    return False
