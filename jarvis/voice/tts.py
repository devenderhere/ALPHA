from __future__ import annotations

import shutil
import subprocess
import tempfile


class TextToSpeech:
    def __init__(self, engine: str = "pyttsx3", piper_voice: str = "") -> None:
        self.engine = engine
        self.piper_voice = piper_voice
        self._engine = None
        self._speaking = False
        self._stop_requested = False

    def configure(self) -> str:
        if self.engine == "pyttsx3":
            try:
                import pyttsx3
                self._engine = pyttsx3.init()
                return "ready"
            except Exception as exc:
                return f"pyttsx3 unavailable: {exc}"
        if self.engine == "piper" and shutil.which("piper"):
            return "ready"
        return "TTS unavailable"

    def stop(self) -> None:
        self._stop_requested = True
        if self._engine:
            try:
                self._engine.stop()
            except Exception:
                pass
        self._speaking = False

    def speak(self, text: str) -> None:
        if not text:
            return
        self._stop_requested = False
        self._speaking = True
        try:
            if self.engine == "pyttsx3" and self._engine:
                self._engine.say(text)
                self._engine.runAndWait()
            elif self.engine == "piper" and shutil.which("piper"):
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as wav:
                    wav_path = wav.name
                command = ["piper", "--output_file", wav_path]
                if self.piper_voice:
                    command += ["--model", self.piper_voice]
                subprocess.run(command, input=text.encode(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if not self._stop_requested:
                    player = shutil.which("aplay") or shutil.which("paplay")
                    if player:
                        subprocess.run([player, wav_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        finally:
            self._speaking = False

    @property
    def speaking(self) -> bool:
        return self._speaking
