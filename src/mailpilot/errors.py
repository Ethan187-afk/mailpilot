from __future__ import annotations

import imaplib
import socket

from .config import Config
from .i18n import msg


class MailError(RuntimeError):
    """Erreur de la boîte mail ; `kind` permet un message clair pour l'utilisateur."""

    def __init__(self, text: str, kind: str = "", detail: str = ""):
        super().__init__(text)
        self.kind, self.detail = kind, detail


def classify_imap(e: Exception, cfg_host: str = "") -> MailError:
    text = str(e)
    low = text.lower()
    if isinstance(e, imaplib.IMAP4.error):
        if any(w in low for w in ("authenticationfailed", "invalid credentials", "login failed", "authentication failed", "invalid login")):
            return MailError(text, "auth", text)
        if "imap" in low and ("disabled" in low or "not enabled" in low):
            return MailError(text, "imap_disabled", text)
        return MailError(text, "imap", text)
    if isinstance(e, (socket.gaierror, TimeoutError, ConnectionError, OSError)):
        return MailError(text, "network", cfg_host or text)
    return MailError(text, "imap", text)


def friendly_error(exc: Exception, lang: str, cfg: Config) -> str:
    """Traduit une exception technique en phrase compréhensible, dans la langue de l'utilisateur."""
    from .llm import LLMError
    if isinstance(exc, MailError):
        k = exc.kind
        if k == "nopassword":
            return msg(lang, "err.nopassword")
        if k == "network":
            return msg(lang, "err.network", host=cfg.mail.host)
        if k == "folder":
            return msg(lang, "err.folder", folder=cfg.mail.folder)
        if k in ("auth", "imap_disabled"):
            return msg(lang, "err." + k)
        return msg(lang, "err.imap", detail=exc.detail or str(exc))
    if isinstance(exc, LLMError):
        k = exc.kind
        if k == "unreachable":
            if cfg.llm.provider == "ollama":
                return msg(lang, "err.llm_unreachable_ollama")
            return msg(lang, "err.llm_unreachable", url=cfg.llm.base_url or cfg.llm.provider)
        if k == "model_missing":
            return msg(lang, "err.llm_model_missing", model=cfg.llm.model)
        if k == "nokey":
            return msg(lang, "err.llm_nokey")
        if k == "http" and exc.status in (401, 403):
            return msg(lang, "err.llm_auth")
        return msg(lang, "err.llm_http", detail=str(exc)[:300])
    if isinstance(exc, FileNotFoundError):
        return str(exc)
    return msg(lang, "err.generic", detail=str(exc)[:300])
