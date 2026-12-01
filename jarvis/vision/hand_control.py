from __future__ import annotations

import threading
import time


class HandController:
    def __init__(self, sensitivity: float = 0.5) -> None:
        self.running = False
        self.paused = False
        self.sensitivity = sensitivity
        self._thread: threading.Thread | None = None
        self._status_callback = None

    def set_status_callback(self, callback) -> None:
        self._status_callback = callback

    def start(self) -> bool:
        if self.running:
            return True
        try:
            import cv2
            import mediapipe as mp
            import pyautogui
        except Exception as exc:
            self._emit(f"Unavailable: {exc}")
            return False
        self.running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return True

    def stop(self) -> None:
        self.running = False

    def set_sensitivity(self, value: float) -> None:
        self.sensitivity = max(0.1, min(1.0, value))

    def _emit(self, text: str) -> None:
        if self._status_callback:
            self._status_callback(text)

    def _run(self) -> None:
        try:
            import cv2
            import mediapipe as mp
            import pyautogui
        except Exception:
            self.running = False
            return
        pyautogui.FAILSAFE = True
        capture = cv2.VideoCapture(0)
        if not capture.isOpened():
            self._emit("Camera unavailable")
            self.running = False
            return
        hands_solution = mp.solutions.hands
        click_cooldown = 0.0
        previous_y = None
        smoothed_x = pyautogui.position()[0]
        smoothed_y = pyautogui.position()[1]
        smoothing = 0.25 + (1.0 - self.sensitivity) * 0.55
        with hands_solution.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7) as hands:
            while self.running:
                ok, frame = capture.read()
                if not ok:
                    time.sleep(0.1)
                    continue
                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = hands.process(rgb)
                if not result.multi_hand_landmarks:
                    self.paused = True
                    self._emit("Waiting for hand")
                    continue
                hand = result.multi_hand_landmarks[0]
                lm = hand.landmark
                h, w = frame.shape[:2]
                index_up = lm[8].y < lm[6].y
                middle_up = lm[12].y < lm[10].y
                ring_up = lm[16].y < lm[14].y
                pinky_up = lm[20].y < lm[18].y
                if index_up and middle_up and ring_up and pinky_up:
                    self.paused = True
                    self._emit("Paused by open palm")
                    previous_y = None
                    continue
                self.paused = False
                ix, iy = int(lm[8].x * w), int(lm[8].y * h)
                target_x = lm[8].x * pyautogui.size()[0]
                target_y = lm[8].y * pyautogui.size()[1]
                smoothed_x = smoothed_x * smoothing + target_x * (1 - smoothing)
                smoothed_y = smoothed_y * smoothing + target_y * (1 - smoothing)
                pyautogui.moveTo(int(smoothed_x), int(smoothed_y), duration=0)
                thumb_index = ((lm[4].x-lm[8].x)**2 + (lm[4].y-lm[8].y)**2) ** 0.5
                now = time.monotonic()
                if thumb_index < 0.035 and now - click_cooldown > 0.9:
                    pyautogui.click()
                    click_cooldown = now
                    self._emit("Pinch click")
                if index_up and middle_up:
                    if previous_y is not None:
                        delta = iy - previous_y
                        if abs(delta) > 8:
                            pyautogui.scroll(-int(delta * 12 * self.sensitivity))
                    previous_y = iy
                    self._emit("Scroll mode")
                else:
                    previous_y = None
                    self._emit("Cursor control active")
                time.sleep(0.025)
        capture.release()
        self._emit("Hand control stopped")
