"""Export des échéances en .ics : s'importe dans Apple Calendar, Google Agenda, Outlook,
avec une alarme la veille à 9h."""
from __future__ import annotations

from datetime import date, datetime, timedelta


def _esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def to_ics(rows) -> str:
    stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//mailpilot//FR", "CALSCALE:GREGORIAN"]
    for r in rows:
        d = date.fromisoformat(r["due"])
        lines += [
            "BEGIN:VEVENT",
            f"UID:mailpilot-{r['id']}-{r['due']}@mailpilot",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{d.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{(d + timedelta(days=1)).strftime('%Y%m%d')}",
            f"SUMMARY:{_esc(r['description'])}",
            f"DESCRIPTION:{_esc('Mail : ' + r['subject'])}",
            "BEGIN:VALARM", "ACTION:DISPLAY", "TRIGGER:-PT15H",
            f"DESCRIPTION:{_esc(r['description'])}", "END:VALARM",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"
