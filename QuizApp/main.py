#!/usr/bin/env python3
"""
Quiz FitoPharma - Applicazione desktop per preparazione esame abilitazione prodotti fitosanitari.
Punto di ingresso principale dell'applicazione.
"""

import sys
import os
from pathlib import Path

# Aggiungi la directory corrente al path per import locali
sys.path.insert(0, str(Path(__file__).parent))

# Imposta variabili d'ambiente per Qt prima di importare PySide6
os.environ.setdefault('QT_QPA_PLATFORM_PLUGIN_PATH',
    r'C:\Users\paolo.corsini\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.12_qbz5n2kfra8p0\LocalCache\local-packages\Python312\site-packages\PySide6\plugins')

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon

from gui.main_window import MainWindow


def setup_application():
    """Configura l'applicazione Qt."""
    app = QApplication(sys.argv)

    # Imposta font di default
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Attributi per alta risoluzione
    app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    # Info applicazione
    app.setApplicationName("Quiz FitoPharma")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("FitoPharma")

    return app


def main():
    """Funzione principale."""
    app = setup_application()

    # Crea e mostra la finestra principale
    window = MainWindow()
    window.show()

    # Esegui loop principale
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())