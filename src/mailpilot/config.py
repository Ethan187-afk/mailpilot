from __future__ import annotations

import json
import os
import tomllib
from dataclasses import asdict, dataclass, field
from pathlib import Path

DEFAULT_CATEGORIES = [
    "travail", "personnel", "finance", "administratif",
    "commande", "newsletter", "notification", "spam", "autre",
]

def search_paths() -> list[Path]:
    from .paths import default_config_path
    return [Path("mailpilot.toml"), default_config_path(), Path("~/.config/mailpilot/config.toml").expanduser()]


@dataclass
class MailConfig:
    type: str = "imap"
    host: str = "imap.gmail.com"
    port: int = 993
    username: str = ""
    password_env: str = "MAILPILOT_PASSWORD"
    folder: str = "INBOX"
    since_days: int = 7
    max_emails: int = 50
    path: str = ""
    preset: str = ""               # fournisseur choisi dans l'assistant (gmail, icloud, yahoo, other)
    name: str = ""                 # libellé affiché (vide = l'adresse)

    @property
    def label(self) -> str:
        return self.name or self.username or "(sans nom)"


@dataclass
class LLMConfig:
    provider: str = "ollama"
    model: str = "llama3.1:8b"
    base_url: str = ""
    api_key_env: str = ""
    timeout: int = 120


@dataclass
class AgentConfig:
    language: str = "français"
    categories: list[str] = field(default_factory=lambda: list(DEFAULT_CATEGORIES))
    body_max_chars: int = 4000
    instructions: str = ""


@dataclass
class RemindersConfig:
    default_warn_days: int = 3
    db_path: str = ""              # vide = dossier de données du système (voir paths.py)
    daily_enabled: bool = False    # analyse + notification automatiques chaque jour
    daily_time: str = "08:00"


@dataclass
class OrganizeConfig:
    """Actions de mailpilot SUR la boîte (déplacer, corbeille). Désactivé par défaut."""
    enabled: bool = False          # agir automatiquement après chaque analyse
    promos: str = "trash"          # pubs / spam : "trash" (corbeille, récupérable) | "archive" | "keep"
    use_folders: bool = True       # ranger les autres mails dans un dossier par catégorie
    folder_prefix: str = ""        # ex. "mailpilot/" pour regrouper les dossiers créés
    keep_in_inbox: list[str] = field(default_factory=lambda: ["finance", "administratif"])  # jamais déplacées
    keep_priority: int = 4         # un mail de priorité >= N ou « à traiter » reste dans la boîte de réception
    never_touch: list[str] = field(default_factory=list)  # expéditeurs (morceau d'adresse) à ne jamais toucher
    max_per_run: int = 100         # plafond d'actions par exécution


@dataclass
class AppConfig:
    language: str = "fr"           # langue de l'interface : "fr" ou "en"
    setup_done: bool = False       # assistant de démarrage terminé


@dataclass
class Config:
    accounts: list[MailConfig] = field(default_factory=lambda: [MailConfig()])
    llm: LLMConfig = field(default_factory=LLMConfig)
    agent: AgentConfig = field(default_factory=AgentConfig)
    reminders: RemindersConfig = field(default_factory=RemindersConfig)
    app: AppConfig = field(default_factory=AppConfig)
    organize: OrganizeConfig = field(default_factory=OrganizeConfig)
    source: Path | None = None     # fichier dont la config provient (None = valeurs par défaut)

    @property
    def mail(self) -> MailConfig:
        """Premier compte (compatibilité : l'ancienne config n'en avait qu'un)."""
        if not self.accounts:
            self.accounts.append(MailConfig())
        return self.accounts[0]

    @property
    def db_path(self) -> Path:
        from .paths import default_db_path
        return Path(self.reminders.db_path).expanduser() if self.reminders.db_path else default_db_path()


def _fill(obj, data: dict):
    for key, value in (data or {}).items():
        if not hasattr(obj, key):
            raise ValueError(f"Option inconnue dans la config : {type(obj).__name__}.{key}")
        setattr(obj, key, value)
    return obj


def load_config(path: str | os.PathLike | None = None) -> Config:
    candidates = [Path(path).expanduser()] if path else search_paths()
    for p in candidates:
        if p.is_file():
            with p.open("rb") as f:
                raw = tomllib.load(f)
            cfg = Config(source=p.resolve())
            for section in ("llm", "agent", "reminders", "app", "organize"):
                _fill(getattr(cfg, section), raw.get(section))
            tables = raw.get("accounts") or ([raw["mail"]] if "mail" in raw else [])
            if tables:
                cfg.accounts = [_fill(MailConfig(), t) for t in tables]
            if "app" not in raw and cfg.mail.username not in ("", "toi@example.com"):
                cfg.app.setup_done = True  # config d'avant l'assistant : déjà configurée, on ne le relance pas
            return cfg
    if path:
        raise FileNotFoundError(f"Config introuvable : {path}")
    return Config()  # valeurs par défaut : l'assistant de l'interface web la créera


def _toml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(_toml_value(x) for x in v) + "]"
    return json.dumps(str(v), ensure_ascii=False)  # chaîne TOML de base = échappements JSON


def save_config(cfg: Config, path: str | os.PathLike | None = None) -> Path:
    """Écrit la config en TOML (atomique). Le mot de passe n'y figure jamais."""
    from .paths import default_config_path
    dest = Path(path) if path else (cfg.source or default_config_path())
    dest.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Généré par mailpilot. Tu peux l'éditer, ou tout régler depuis l'interface (onglet Réglages).", ""]
    for name in ("llm", "agent", "reminders", "app", "organize"):
        lines.append(f"[{name}]")
        for k, v in asdict(getattr(cfg, name)).items():
            lines.append(f"{k} = {_toml_value(v)}")
        lines.append("")
    for acct in cfg.accounts:
        lines.append("[[accounts]]")
        for k, v in asdict(acct).items():
            lines.append(f"{k} = {_toml_value(v)}")
        lines.append("")
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    tmp.write_text("\n".join(lines), encoding="utf-8")
    os.replace(tmp, dest)
    cfg.source = dest.resolve()
    return dest
