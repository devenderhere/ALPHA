from __future__ import annotations

import json
import os
from typing import Iterator

import requests


class AIError(RuntimeError):
    pass


class AIProvider:
    def __init__(self, provider: str, model: str, base_url: str) -> None:
        self.provider = provider.lower()
        self.model = model
        self.base_url = base_url.rstrip("/")

    def complete(self, messages: list[dict[str, str]]) -> Iterator[str]:
        if self.provider in {"openai", "local", "lmstudio", "openai-compatible"}:
            return self._openai_stream(messages)
        if self.provider == "ollama":
            return self._ollama_stream(messages)
        raise AIError(f"Unsupported AI provider: {self.provider}")

    def _openai_stream(self, messages: list[dict[str, str]]) -> Iterator[str]:
        key = os.getenv("OPENAI_API_KEY", "")
        if self.provider == "openai" and not key:
            raise AIError("OPENAI_API_KEY is not configured")
        headers = {"Content-Type": "application/json"}
        if key:
            headers["Authorization"] = f"Bearer {key}"
        payload = {"model": self.model, "messages": messages, "stream": True}
        try:
            response = requests.post(f"{self.base_url}/chat/completions", headers=headers, json=payload, timeout=(10, 180), stream=True)
            response.raise_for_status()
            for line in response.iter_lines(decode_unicode=True):
                if not line or not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                payload_data = json.loads(data)
                delta = payload_data["choices"][0].get("delta", {}).get("content")
                if delta:
                    yield delta
        except requests.RequestException as exc:
            raise AIError(f"AI connection failed: {exc}") from exc

    def _ollama_stream(self, messages: list[dict[str, str]]) -> Iterator[str]:
        payload = {"model": self.model, "messages": messages, "stream": True}
        try:
            response = requests.post(f"{self.base_url}/api/chat", json=payload, timeout=(10, 180), stream=True)
            response.raise_for_status()
            for line in response.iter_lines(decode_unicode=True):
                if line:
                    data = json.loads(line)
                    content = data.get("message", {}).get("content")
                    if content:
                        yield content
        except requests.RequestException as exc:
            raise AIError(f"AI connection failed: {exc}") from exc
