"""Backends LLM. Un seul contrat : complete(system, user) -> str.
Stdlib uniquement (urllib), donc aucune dépendance à installer."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Protocol

from .config import LLMConfig
from .secrets import get_secret, llm_secret_name


class LLMError(RuntimeError):
    """`kind` : unreachable | model_missing | nokey | http ; sert à afficher un message clair."""

    def __init__(self, text: str, kind: str = "", status: int = 0):
        super().__init__(text)
        self.kind, self.status = kind, status


class LLM(Protocol):
    def complete(self, system: str, user: str) -> str: ...


def _post(url: str, payload: dict, headers: dict, timeout: int) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", **headers},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:300]
        kind = "model_missing" if e.code == 404 and "not found" in body.lower() else "http"
        raise LLMError(f"HTTP {e.code} sur {url} : {body}", kind, e.code) from e
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        raise LLMError(f"Impossible de joindre {url} : {e}", "unreachable") from e


def _key(cfg: LLMConfig, default_env: str) -> str:
    env = cfg.api_key_env or default_env
    key = os.environ.get(env, "") or get_secret(llm_secret_name(cfg.provider))
    if not key:
        raise LLMError(f"Clé API absente : colle-la dans les Réglages ou définis {env}.", "nokey")
    return key


class Ollama:
    def __init__(self, cfg: LLMConfig):
        self.cfg = cfg
        self.url = (cfg.base_url or "http://localhost:11434").rstrip("/")

    def complete(self, system: str, user: str) -> str:
        data = _post(
            f"{self.url}/api/chat",
            {
                "model": self.cfg.model,
                "stream": False,
                "format": "json",
                "options": {"temperature": 0},
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
            {},
            self.cfg.timeout,
        )
        return data["message"]["content"]


class Anthropic:
    def __init__(self, cfg: LLMConfig):
        self.cfg = cfg
        self.url = (cfg.base_url or "https://api.anthropic.com").rstrip("/")
        self.key = _key(cfg, "ANTHROPIC_API_KEY")

    def complete(self, system: str, user: str) -> str:
        data = _post(
            f"{self.url}/v1/messages",
            {
                "model": self.cfg.model,
                "max_tokens": 1024,
                "system": system,
                "messages": [{"role": "user", "content": user}],
            },
            {"x-api-key": self.key, "anthropic-version": "2023-06-01"},
            self.cfg.timeout,
        )
        return "".join(b.get("text", "") for b in data["content"])


class OpenAICompat:
    def __init__(self, cfg: LLMConfig):
        self.cfg = cfg
        self.url = (cfg.base_url or "https://api.openai.com/v1").rstrip("/")
        local = "localhost" in self.url or "127.0.0.1" in self.url
        self.key = os.environ.get(cfg.api_key_env or "OPENAI_API_KEY", "") if local else _key(cfg, "OPENAI_API_KEY")

    def complete(self, system: str, user: str) -> str:
        headers = {"Authorization": f"Bearer {self.key}"} if self.key else {}
        data = _post(
            f"{self.url}/chat/completions",
            {
                "model": self.cfg.model,
                "temperature": 0,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
            headers,
            self.cfg.timeout,
        )
        return data["choices"][0]["message"]["content"]


PROVIDERS = {"ollama": Ollama, "anthropic": Anthropic, "openai": OpenAICompat}


def make_llm(cfg: LLMConfig) -> LLM:
    try:
        return PROVIDERS[cfg.provider](cfg)
    except KeyError:
        raise LLMError(f"llm.provider inconnu : {cfg.provider!r} ({' | '.join(PROVIDERS)})") from None
