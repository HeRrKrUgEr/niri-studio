#!/usr/bin/env python3
"""
Niri Studio — Éditeur graphique de la configuration de Niri.
Lancement : python3 main.py
"""

import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt

from niri_gui.ui.main_window import MainWindow

APP_ID = "niri-studio"
APP_NAME = "Niri Studio"


def main():
    # Nécessaire pour que le WM associe la fenêtre au .desktop
    os.environ.setdefault("QT_QPA_PLATFORM", os.environ.get("QT_QPA_PLATFORM", ""))
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationDisplayName(APP_NAME)
    app.setOrganizationName(APP_ID)
    app.setDesktopFileName(APP_ID)  # lie la fenêtre au fichier .desktop

    # Icône depuis le thème système ou le dossier assets/
    icon = QIcon.fromTheme(APP_ID)
    if icon.isNull():
        assets_dir = os.path.join(os.path.dirname(__file__), "assets")
        icon = QIcon(os.path.join(assets_dir, f"{APP_ID}.svg"))
    app.setWindowIcon(icon)

    from niri_gui.ui.style import STYLESHEET
    app.setStyleSheet(STYLESHEET)

    window = MainWindow()
    window.setWindowTitle(APP_NAME)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
