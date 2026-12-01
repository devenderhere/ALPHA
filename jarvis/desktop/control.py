from __future__ import annotations

import subprocess
import shutil
from pathlib import Path


class DesktopController:
    def __init__(self, automation_enabled: bool = False, confirm=None) -> None:
        self.automation_enabled = automation_enabled
        self.confirm = confirm

    def set_enabled(self, enabled: bool) -> None:
        self.automation_enabled = enabled

    def minimize(self) -> bool:
        if not shutil.which("xdotool"):
            return False
        return subprocess.run(["xdotool", "getactivewindow", "windowminimize"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0

    def launch(self, app: str) -> bool:
        apps = {"firefox": ["firefox"], "code": ["code", "code-insiders", "codium"], "terminal": ["xfce4-terminal", "konsole", "gnome-terminal", "x-terminal-emulator"]}
        for executable in apps.get(app, []):
            path = shutil.which(executable)
            if path:
                subprocess.Popen([path], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True
        return False

    def open_folder(self, name: str) -> bool:
        folders = {"downloads": Path.home() / "Downloads", "documents": Path.home() / "Documents", "pictures": Path.home() / "Pictures", "videos": Path.home() / "Videos", "home": Path.home()}
        path = folders.get(name.lower())
        if not path:
            candidate = (Path.home() / name).expanduser()
            if candidate.exists() and candidate.is_dir():
                path = candidate
        if not path or not path.is_dir():
            return False
        return subprocess.run(["xdg-open", str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0

    def web_search(self, query: str) -> bool:
        if not shutil.which("firefox"):
            return False
        import urllib.parse
        url = "https://duckduckgo.com/?q=" + urllib.parse.quote(query)
        subprocess.Popen(["firefox", "--new-tab", url], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True

    def type_text(self, text: str) -> bool:
        if not self.automation_enabled or not shutil.which("xdotool"):
            return False
        return subprocess.run(["xdotool", "type", "--clearmodifiers", "--delay", "12", text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0

    def capture_screen(self) -> str:
        path = "/tmp/jarvis-screen.png"
        tool = shutil.which("gnome-screenshot") or shutil.which("xfce4-screenshooter") or shutil.which("import")
        if tool and "gnome-screenshot" in tool:
            subprocess.run([tool, "-f", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif tool and "xfce4-screenshooter" in tool:
            subprocess.run([tool, "-f", path, "-r"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif tool and "import" in tool:
            subprocess.run([tool, "-window", "root", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return path if Path(path).exists() else ""

    def screen_text(self) -> str:
        path = self.capture_screen()
        if not path:
            return "I could not capture the screen. Install gnome-screenshot, xfce4-screenshooter, or ImageMagick."
        try:
            import pytesseract
            from PIL import Image
            text = pytesseract.image_to_string(Image.open(path)).strip()
            return "I found this text on the screen: " + (text[:700] if text else "No readable text was detected.")
        except Exception:
            return "The screenshot was captured, but OCR is unavailable."
