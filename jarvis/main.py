import sys

from PySide6.QtWidgets import QApplication

from jarvis.app import JarvisApplication


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("JARVIS")
    app.setOrganizationName("JARVIS")
    window = JarvisApplication()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
