"""Fournisseurs de mail proposés par l'assistant, avec les liens et étapes pour créer
le mot de passe d'application (la partie la plus déroutante pour un débutant)."""
from __future__ import annotations

MAIL_PROVIDERS = {
    "gmail": {
        "host": "imap.gmail.com", "port": 993,
        "url": "https://myaccount.google.com/apppasswords",
        "needs_2fa": True,
    },
    "icloud": {
        "host": "imap.mail.me.com", "port": 993,
        "url": "https://account.apple.com/account/manage",
        "needs_2fa": True,
    },
    "yahoo": {
        "host": "imap.mail.yahoo.com", "port": 993,
        "url": "https://login.yahoo.com/account/security",
        "needs_2fa": True,
    },
    "outlook": {  # expérimental : Microsoft a coupé les mots de passe pour IMAP sur beaucoup de comptes
        "host": "outlook.office365.com", "port": 993,
        "url": "https://account.microsoft.com/security",
        "needs_2fa": True, "experimental": True,
    },
    "other": {"host": "", "port": 993, "url": "", "needs_2fa": False},
}

DEFAULT_MODELS = {"ollama": "llama3.1:8b", "anthropic": "claude-haiku-5-5", "openai": "gpt-4o-mini"}
