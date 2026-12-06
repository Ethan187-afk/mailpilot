from __future__ import annotations

import email
import re
from email import policy
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser

from .models import Email


class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        elif tag in ("br", "p", "div", "tr", "li"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def html_to_text(html: str) -> str:
    p = _Text()
    p.feed(html)
    return "".join(p.parts)


def _clean(text: str) -> str:
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()


def parse_message(raw: bytes, uid: str) -> Email:
    msg = email.message_from_bytes(raw, policy=policy.default)
    body_part = msg.get_body(preferencelist=("plain", "html"))
    body = ""
    if body_part is not None:
        try:
            body = body_part.get_content()
        except (LookupError, UnicodeDecodeError):
            body = ""
        if body_part.get_content_type() == "text/html":
            body = html_to_text(body)
    try:
        date = parsedate_to_datetime(msg["Date"]) if msg["Date"] else None
    except (TypeError, ValueError):
        date = None
    return Email(
        uid=str(uid),
        sender=str(msg["From"] or ""),
        subject=str(msg["Subject"] or "(sans objet)"),
        date=date,
        body=_clean(body),
        message_id=str(msg["Message-ID"] or "").strip(),
    )
