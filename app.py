import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

BASE_DIR = Path(__file__).resolve().parent
QSS_PATH = BASE_DIR / "styles" / "dark.qss"

from config.settings import Settings
from gui.main_window import MainWindow


def load_stylesheet(app: QApplication) -> None:
    if QSS_PATH.exists():
        app.setStyleSheet(QSS_PATH.read_text(encoding="utf-8"))


def main() -> None:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("WebP Forge")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("WebP Forge")

    settings = Settings()
    load_stylesheet(app)

    window = MainWindow(settings)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
