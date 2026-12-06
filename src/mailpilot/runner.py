"""Boucle d'analyse partagée par la CLI (`run`, `daily`) et l'interface web."""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from typing import Callable

from .analyzer import analyze
from .config import Config
from .llm import LLMError, make_llm
from .sources import fetch
from .store import Store


def run_once(
    cfg: Config,
    store: Store,
    *,
    folder: str | None = None,
    force: bool = False,
    source=None,
    on_mail: Callable | None = None,
    on_error: Callable[[str], None] | None = None,
) -> dict:
    """Analyse les nouveaux mails. Lève LLMError si le modèle est injoignable,
    RuntimeError/ValueError si la source mail est inutilisable."""
    mail = replace(cfg.mail, type="folder", path=folder) if folder else cfg.mail  # noqa
    llm = make_llm(cfg.llm)
    counts = {"new": 0, "skipped": 0, "failed": 0}
    try:
        for email in (source if source is not None else fetch(mail)):
            if store.seen(email.key) and not force:
                counts["skipped"] += 1
                continue
            try:
                a = analyze(llm, email, cfg.agent)
            except ValueError as e:  # JSON illisible après retry : on passe au suivant
                counts["failed"] += 1
                if on_error:
                    on_error(str(e))
                continue
            store.save(email, a)
            counts["new"] += 1
            if on_mail:
                on_mail(email, a)
    finally:
        store.set_meta("last_run", datetime.now().isoformat(timespec="seconds"))
        store.set_meta("last_counts", f"{counts['new']} nouveau(x), {counts['skipped']} déjà vu(s), {counts['failed']} échec(s)")
    return counts
