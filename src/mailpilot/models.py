from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Email:
    uid: str
    sender: str
    subject: str
    date: datetime | None
    body: str
    message_id: str = ""
    account: str = ""   # adresse du compte d'où vient le mail
    folder: str = ""    # dossier IMAP où il a été lu

    @property
    def key(self) -> str:
        """Identifiant stable servant à ne pas ré-analyser un mail déjà vu."""
        return self.message_id or self.uid


@dataclass
class Deadline:
    due: str  # date ISO AAAA-MM-JJ
    description: str


@dataclass
class Analysis:
    category: str
    priority: int  # 1 (ignorable) .. 5 (urgent)
    summary: str
    action_required: bool
    deadlines: list[Deadline] = field(default_factory=list)
