"""Boucle d'analyse partagée par la CLI (`run`, `daily`) et l'interface web."""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from typing import Callable

from .actions import organize_account
from .analyzer import analyze
from .errors import MailError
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
    account: str = "",
) -> dict:
    """Analyse les nouveaux mails de tous les comptes (ou d'un seul : `account`), puis range la boîte
    si l'utilisateur l'a activé. Lève LLMError si le modèle est injoignable. Une boîte en panne
    n'empêche pas les autres : l'erreur n'est levée que si TOUS les comptes échouent."""
    llm = make_llm(cfg.llm)
    counts = {"new": 0, "skipped": 0, "failed": 0, "organized": 0}
    if source is not None:
        jobs = [(None, source)]
    elif folder:
        jobs = [(None, fetch(replace(cfg.mail, type="folder", path=folder)))]
    else:
        accts = [a for a in cfg.accounts if (a.type == "folder" or a.username) and (not account or a.username == account)]
        jobs = [(a, None) for a in accts]
    first_error: Exception | None = None
    ok_accounts = 0
    try:
        for acct, src in jobs:
            try:
                for email in (src if src is not None else fetch(acct)):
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
                ok_accounts += 1
            except (MailError, OSError, RuntimeError) as e:
                first_error = first_error or e
                if on_error:
                    on_error(f"{acct.label if acct else ''}: {e}")
                continue
            if acct is not None and acct.type == "imap" and cfg.organize.enabled and source is None and not folder:
                try:
                    counts["organized"] += organize_account(acct, cfg.organize, store)["done"]
                except (MailError, OSError) as e:
                    if on_error:
                        on_error(f"{acct.label}: {e}")
        if jobs and ok_accounts == 0 and first_error is not None:
            raise first_error
    finally:
        store.set_meta("last_run", datetime.now().isoformat(timespec="seconds"))
        store.set_meta("last_counts", f"{counts['new']} nouveau(x), {counts['skipped']} déjà vu(s), "
                                      f"{counts['failed']} échec(s), {counts['organized']} rangé(s)")
    return counts
