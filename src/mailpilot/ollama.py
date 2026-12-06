"""Aide pour Ollama (IA locale) : détecter s'il tourne, lister/télécharger les modèles."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

from .config import Config

DEFAULT_URL = "http://localhost:11434"


def base_url(cfg: Config) -> str:
    return (cfg.llm.base_url if cfg.llm.provider == "ollama" and cfg.llm.base_url else DEFAULT_URL).rstrip("/")


def list_models(url: str, timeout: float = 2.0) -> list[str] | None:
    """Noms des modèles installés, ou None si Ollama ne répond pas."""
    try:
        with urllib.request.urlopen(url + "/api/tags", timeout=timeout) as r:
            return [m["name"] for m in json.load(r).get("models", [])]
    except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError, OSError):
        return None


def has_model(models: list[str], wanted: str) -> bool:
    names = set(models)
    return wanted in names or (":" not in wanted and f"{wanted}:latest" in names)


class PullJob:
    """Téléchargement d'un modèle en arrière-plan, avec progression consultable."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.reset()

    def reset(self) -> None:
        self.state = {"running": False, "percent": 0, "status": "", "error": "", "done": False}
        self._layers: dict[str, list[int]] = {}

    def snapshot(self) -> dict:
        with self.lock:
            return dict(self.state)

    def feed(self, ev: dict) -> None:
        """Intègre une ligne de la réponse en flux d'Ollama (/api/pull)."""
        with self.lock:
            if "error" in ev:
                self.state["error"] = str(ev["error"])
                return
            self.state["status"] = str(ev.get("status", ""))
            if ev.get("digest") and ev.get("total"):
                self._layers[ev["digest"]] = [int(ev.get("completed", 0)), int(ev["total"])]
                done = sum(c for c, _ in self._layers.values())
                total = sum(t for _, t in self._layers.values())
                self.state["percent"] = min(99, int(100 * done / total)) if total else 0
            if ev.get("status") == "success":
                self.state.update(percent=100, done=True)

    def start(self, url: str, model: str, on_error=lambda e: str(e)) -> bool:
        with self.lock:
            if self.state["running"]:
                return False
            self.reset()
            self.state["running"] = True
        threading.Thread(target=self._work, args=(url, model, on_error), daemon=True).start()
        return True

    def _work(self, url: str, model: str, on_error) -> None:
        req = urllib.request.Request(url + "/api/pull", data=json.dumps({"name": model, "stream": True}).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                for line in resp:
                    if line.strip():
                        self.feed(json.loads(line))
        except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError, OSError) as e:
            with self.lock:
                self.state["error"] = on_error(e)
        finally:
            with self.lock:
                self.state["running"] = False
