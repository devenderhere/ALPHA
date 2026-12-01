from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class Settings:
    wake_word: str = "jarvis"
    ai_provider: str = "openai"
    ai_model: str = "gpt-4o-mini"
    ai_base_url: str = "https://api.openai.com/v1"
    stt_engine: str = "google"
    whisper_model: str = "base"
    tts_engine: str = "pyttsx3"
    piper_voice: str = ""
    camera_enabled: bool = False
    hand_control_enabled: bool = False
    continuous_listening: bool = True
    gesture_sensitivity: float = 0.5
    desktop_automation_enabled: bool = False
    show_camera_preview: bool = True


class SettingsStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or (Path.home() / ".config" / "jarvis" / "settings.json")

    def load(self) -> Settings:
        if not self.path.exists():
            return Settings()
        try:
            data: dict[str, Any] = json.loads(self.path.read_text(encoding="utf-8"))
            return Settings(**{key: data[key] for key in Settings.__dataclass_fields__ if key in data})
        except (json.JSONDecodeError, OSError, TypeError):
            return Settings()

    def save(self, settings: Settings) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
        temporary.replace(self.path)
