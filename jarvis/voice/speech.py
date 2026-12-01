from __future__ import annotations

import threading


class SpeechToText:
    def __init__(self, engine: str = "google", wake_word: str = "jarvis") -> None:
        self.engine = engine
        self.wake_word = wake_word.lower()
        self._lock = threading.Lock()
        self.recognizer = None
        self.microphone = None

    def configure(self) -> str:
        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.7)
            return "ready"
        except Exception as exc:
            return f"microphone unavailable: {exc}"

    def listen_once(self, timeout: float = 8.0, phrase_time_limit: float = 12.0) -> str:
        if self.recognizer is None or self.microphone is None:
            if self.configure() != "ready":
                return ""
        import speech_recognition as sr
        with self._lock:
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                if self.engine == "whisper":
                    return self.recognizer.recognize_whisper(audio, language="en")
                return self.recognizer.recognize_google(audio)
            except sr.WaitTimeoutError:
                return ""
            except sr.UnknownValueError:
                return ""
            except sr.RequestError as exc:
                raise RuntimeError(f"Speech recognition service failed: {exc}")

    def strip_wake_word(self, text: str) -> str:
        low = text.lower().strip()
        if low == self.wake_word:
            return ""
        if low.startswith(self.wake_word):
            return text[len(self.wake_word):].strip(" ,:-")
        return text
