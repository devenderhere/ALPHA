from __future__ import annotations

import threading
import time
import cv2


class CameraService:
    def __init__(self) -> None:
        self.running = False
        self._thread: threading.Thread | None = None
        self._capture: cv2.VideoCapture | None = None
        self._frame = None
        self._faces = 0
        self._on_frame = None
        self._lock = threading.Lock()
        try:
            self._cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        except Exception:
            self._cascade = None

    def start(self) -> bool:
        if self.running:
            return True
        self.running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return True

    def stop(self) -> None:
        self.running = False

    def set_frame_callback(self, callback) -> None:
        self._on_frame = callback

    def _run(self) -> None:
        self._capture = cv2.VideoCapture(0)
        if not self._capture.isOpened():
            self.running = False
            return
        while self.running:
            ok, frame = self._capture.read()
            if not ok:
                time.sleep(0.1)
                continue
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = 0
            if self._cascade:
                found = self._cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))
                faces = len(found)
                for x, y, w, h in found:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 255), 2)
            with self._lock:
                self._frame = frame.copy()
                self._faces = faces
            if self._on_frame:
                self._on_frame(frame)
            time.sleep(0.08)
        self._capture.release()

    def describe(self) -> str:
        if not self.running:
            return "The camera is off."
        with self._lock:
            faces = self._faces
        if faces:
            return f"I see {faces} visible face{'s' if faces != 1 else ''}. Human presence appears to be detected."
        return "The camera is active, but I do not detect a face."
