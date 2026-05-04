"""
main.py — Ponto de entrada do Mouse Automator.

Execução:
    python main.py
"""
import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from src.ui.main_window import MainWindow


def main() -> None:
    # Habilita DPI alto no Windows (escala automática)
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Mouse Automator")
    app.setOrganizationName("LocalTools")
    app.setApplicationVersion("1.0.0")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
