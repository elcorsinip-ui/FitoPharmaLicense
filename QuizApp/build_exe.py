#!/usr/bin/env python3
"""
Script di build PyInstaller per Quiz FitoPharma.
Genera un eseguibile standalone per Windows.
"""

import subprocess
import sys
from pathlib import Path


def build_exe():
    """Esegue PyInstaller per creare l'eseguibile."""
    project_root = Path(__file__).parent
    main_script = project_root / "main.py"
    data_dir = project_root / "data"

    # Comando PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=QuizFitoPharma",
        "--onefile",                    # Singolo file eseguibile
        "--windowed",                   # Nasconde console (GUI app)
        "--clean",                      # Pulisce cache prima di build
        "--noconfirm",                  # Sovrascrive senza chiedere
        f"--add-data={data_dir};data",  # Include cartella data
        f"--icon={project_root / 'icon.ico' if (project_root / 'icon.ico').exists() else 'NONE'}",
        str(main_script)
    ]

    # Rimuovi icon se non esiste
    if not (project_root / "icon.ico").exists():
        cmd = [c for c in cmd if not c.startswith("--icon")]

    print("Avvio build PyInstaller...")
    print(f"Comando: {' '.join(cmd)}")

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("Build completata con successo!")
        print(f"Eseguibile in: {project_root / 'dist' / 'QuizFitoPharma.exe'}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Errore durante la build:")
        print(e.stdout)
        print(e.stderr)
        return False


if __name__ == "__main__":
    success = build_exe()
    sys.exit(0 if success else 1)