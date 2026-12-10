@echo off
REM Build script per Quiz FitoPharma - Eseguibile Windows
REM Usa Python Windows Store installato

set PYTHON_EXE=C:\Users\paolo.corsini\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.12_qbz5n2kfra8p0\python.exe

echo Installazione PyInstaller...
%PYTHON_EXE% -m pip install pyinstaller

echo Avvio build...
%PYTHON_EXE% build_exe.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo Build completata con successo!
    echo Eseguibile: dist\QuizFitoPharma.exe
) else (
    echo.
    echo Errore durante la build!
)

pause