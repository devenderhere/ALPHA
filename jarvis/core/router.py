from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from typing import Callable


@dataclass
class CommandResult:
    text: str
    spoken: bool = True
    close_app: bool = False


class CommandRouter:
    def __init__(self, desktop, camera, hands, speak: Callable[[str], None], set_listening: Callable[[bool], None], confirm: Callable[[str], bool], screen_context: Callable[[], str]) -> None:
        self.desktop = desktop
        self.camera = camera
        self.hands = hands
        self.speak = speak
        self.set_listening = set_listening
        self.confirm = confirm
        self.screen_context = screen_context

    def route(self, text: str) -> CommandResult:
        value = re.sub(r"^\s*(?:jarvis[, ]*)", "", text.strip(), flags=re.I)
        low = value.lower()
        if re.search(r"\b(stop speaking|be quiet|shut up)\b", low):
            self.speak("Stopping.")
            return CommandResult("Speech stopped", spoken=False)
        if re.search(r"\b(stop listening|disable continuous listening)\b", low):
            self.set_listening(False)
            return CommandResult("Listening disabled.")
        if re.search(r"\b(start listening|enable continuous listening)\b", low):
            self.set_listening(True)
            return CommandResult("Listening enabled.")
        if re.search(r"\b(activate|enable) hand (control|tracking)\b", low):
            self.hands.start()
            return CommandResult("Hand control enabled. Keep one hand in camera view; open your palm to pause.")
        if re.search(r"\b(disable|deactivate|stop) hand (control|tracking)\b", low):
            self.hands.stop()
            return CommandResult("Hand control disabled.")
        if re.search(r"\bturn (on|enable) (?:the )?camera\b", low):
            self.camera.start()
            return CommandResult("Camera enabled.")
        if re.search(r"\bturn (off|disable) (?:the )?camera\b", low):
            self.camera.stop()
            return CommandResult("Camera disabled.")
        if re.search(r"\bwhat do (?:you )?see|camera description|look at (?:the )?camera\b", low):
            return CommandResult(self.camera.describe())
        if re.search(r"\b(explain|describe).*(screen|desktop)|what.*(screen|desktop)\b", low):
            return CommandResult(self.screen_context())
        if re.search(r"\b(minimize|iconify)(?: this window)?\b", low):
            self.desktop.minimize()
            return CommandResult("Window minimized.")
        if re.search(r"\bclose (?:the )?(assistant|jarvis|application)\b", low):
            return CommandResult("Goodbye.", close_app=True)
        if re.search(r"\b(open|launch|start)\b.*\b(firefox|browser)\b", low):
            return CommandResult("Opening Firefox." if self.desktop.launch("firefox") else "Firefox could not be launched.")
        if re.search(r"\b(open|launch|start)\b.*\b(vscode|vs code|visual studio code)\b", low):
            return CommandResult("Opening Visual Studio Code." if self.desktop.launch("code") else "Visual Studio Code is not installed.")
        if re.search(r"\b(open|launch|start)\b.*\b(terminal|console)\b", low):
            return CommandResult("Opening terminal." if self.desktop.launch("terminal") else "Terminal could not be opened.")
        match = re.search(r"\bopen (?:my )?(.+?)(?: folder)?$", low)
        if match:
            folder = match.group(1).strip()
            if folder:
                return CommandResult("Opening folder." if self.desktop.open_folder(folder) else "Could not open that folder.")
        if re.search(r"\b(search|google)\b", low):
            query = re.sub(r"^(?:search|google)(?: for)?\b", "", value, flags=re.I).strip()
            if query:
                return CommandResult("Searching." if self.desktop.web_search(query) else "Search could not be opened.")
        if re.search(r"\b(type|enter)\b", low):
            text_to_type = re.sub(r"^.*?\b(?:type|enter)\b", "", value, flags=re.I).strip(" :")
            if text_to_type:
                ok = self.desktop.type_text(text_to_type)
                return CommandResult("Text typed." if ok else "Desktop typing is disabled or unavailable.")
        if re.search(r"\b(what|tell me).*time\b", low):
            now = datetime.datetime.now().strftime("%I:%M %p")
            return CommandResult(f"The time is {now}.")
        if re.search(r"\bwhat(?:'s| is) the date\b", low):
            today = datetime.datetime.now().strftime("%A, %B %d, %Y")
            return CommandResult(f"Today is {today}.")
        return CommandResult("", spoken=False)
