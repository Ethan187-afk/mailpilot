"""Point d'entrée des applications packagées (PyInstaller) : double-clic -> ouvre l'interface.
Les applications « fenêtrées » n'ont pas de console : toute erreur est écrite dans un journal
que l'utilisateur peut joindre à un signalement de bug."""
import sys
import traceback

from mailpilot.cli import main
from mailpilot.paths import log_path

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except BaseException:  # noqa: BLE001
        try:
            log = log_path()
            log.parent.mkdir(parents=True, exist_ok=True)
            with log.open("a", encoding="utf-8") as f:
                f.write(traceback.format_exc() + "\n")
        finally:
            sys.exit(1)
