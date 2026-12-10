# FitoPharma License - Quiz Preparazione Esame Fitosanitari

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://python.org)
[![PySide6](https://img.shields.io/badge/GUI-PySide6%20(Qt6)-green.svg)](https://wiki.qt.io/Qt_for_Python)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-lightgrey.svg)](https://microsoft.com/windows)

Applicazione desktop standalone per la preparazione all'esame di abilitazione all'acquisto e utilizzo dei **prodotti fitosanitari** (Patentino Fitosanitario).

---

## 🎯 Panoramica

L'applicazione estrae le domande dal PDF ufficiale ministeriale e genera quiz casuali di 20 domande con punteggio totale compreso tra 20 e 60 punti, simulando l'esame reale.

### ✨ Caratteristiche principali

| Funzionalità | Descrizione |
|--------------|-------------|
| **📝 Modalità Esame** | Risultato mostrato solo alla fine, come l'esame reale |
| **📚 Modalità Allenamento** | Feedback immediato dopo ogni risposta con spiegazione |
| **🎲 Quiz personalizzabili** | 10-50 domande, range punteggio 20-60 |
| **📊 Statistiche complete** | Cronologia, medie, migliori risultati, export CSV |
| **🔍 Revisione risposte** | Visualizzazione dettagliata corrette/errate |
| **⏱️ Timer integrato** | Traccia durata di ogni quiz |
| **🌙 Tema scuro/chiaro** | Interfaccia adattabile per studio prolungato |
| **🖨️ Modalità Stampa (PDF)** | Genera quiz cartaceo 5 pagine + soluzioni |
| **📦 Eseguibile standalone** | `dist/QuizFitoPharma.exe` ~47 MB, nessun Python richiesto |

---

## 🚀 Avvio Rapido

### Utente Finale (Windows - SENZA Python)

```bash
# Doppio click sull'eseguibile
dist\QuizFitoPharma.exe
```

### Sviluppatore (da sorgente)

```bash
# 1. Clona la repo
git clone https://github.com/elcorsinip-ui/FitoPharmaLicense.git
cd FitoPharmaLicense/QuizApp

# 2. Installa dipendenze
pip install -r requirements.txt

# 3. Avvia (usa Python Windows Store per evitare problemi DLL)
C:\Users\paolo.corsini\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.12_qbz5n2kfra8p0\python.exe main.py
```

> ⚠️ **Importante**: Su Windows usa **Python da Windows Store** (non python.org) per evitare errori `DLL load failed` con PySide6.

---

## 📁 Struttura Progetto

```
FitoPharmaLicense/
├── README.md                    # Questo file (root)
├── LICENSE                      # Licenza MIT
├── .gitignore
├── 01.Document/                 # PDF sorgente ufficiale (escluso da git)
│   └── domande_patentini_dd_689_0.pdf
├── 02.Software/                 # Prototipi/test vari
└── QuizApp/                     # Applicazione principale
    ├── main.py                  # Entry point
    ├── parser_pdf.py            # Estrazione domande da PDF (prime 24 pagine)
    ├── quiz_engine.py           # Motore quiz: selezione, punteggio, logica
    ├── stats_manager.py         # Statistiche: salvataggio JSON, export CSV
    ├── pdf_generator.py         # Generazione PDF per stampa (6 pagine)
    ├── build_exe.py             # Script build PyInstaller (Python)
    ├── build_exe.bat            # Script build PyInstaller (Batch Windows)
    ├── requirements.txt         # Dipendenze: pymupdf, PySide6, reportlab
    ├── README.md                # Documentazione tecnica dettagliata
    ├── GUIDA_UTILIZZO.txt       # Guida utente completa
    ├── data/
    │   └── questions.json       # Database 173 domande uniche
    ├── results/
    │   └── quiz_history.json    # Cronologia quiz (auto-generato)
    ├── output/                  # PDF generati (escluso da git)
    └── gui/
        ├── __init__.py
        ├── main_window.py       # Finestra principale (6 schermate stacked)
        └── widgets.py           # Widget custom: bottoni, card, progress, ecc.
```

---

## 🔨 Build Eseguibile Windows

### Metodo 1: Script batch (consigliato)
```bash
cd QuizApp
build_exe.bat
```

### Metodo 2: Python script
```bash
cd QuizApp
python build_exe.py
```

### Metodo 3: PyInstaller diretto
```bash
cd QuizApp
pip install pyinstaller
pyinstaller --name=QuizFitoPharma --onefile --windowed --clean --add-data="data;data" main.py
```

L'eseguibile sarà creato in `QuizApp/dist/QuizFitoPharma.exe` (~47 MB).

---

## 📋 Regole del Quiz

- **Database**: 173 domande uniche estratte dalle prime 24 pagine del PDF ufficiale
- **Punteggio domande**: 1, 2 o 3 punti
- **Quiz standard**: 20 domande casuali (configurabile 10-50)
- **Vincolo punteggio totale**: 20-60 punti (configurabile)
- **Ordine risposte**: SEMPRE A, B, C (fisso come nel PDF, NO shuffle)
- **Ordine domande**: Casuale (opzione "Mescola ordine domande" attiva di default)

---

## ⚙️ Configurazione (⚙️ Icona ingranaggio)

| Parametro | Default | Range |
|-----------|---------|-------|
| Numero domande | 20 | 10 - 50 |
| Punteggio minimo quiz | 20 | 20 - 50 |
| Punteggio massimo quiz | 60 | 30 - 60 |
| Mescola ordine domande | ✅ Sì | On/Off |
| Mostra spiegazione (allenamento) | ✅ Sì | On/Off |
| Tema | Scuro | Scuro / Chiaro |

---

## 📊 Statistiche Tracciate

- Totale quiz svolti
- Punteggio medio e percentuale media
- Miglior risultato (punteggio e %)
- Ultimo quiz svolto
- Conteggio per modalità (Esame vs Allenamento)
- **Export CSV** per analisi esterne

---

## 🔧 Rigenerare Database Domande

Se il PDF sorgente viene aggiornato:

```bash
cd QuizApp
# 1. Sostituisci il PDF in: ../01.Document/domande_patentini_dd_689_0.pdf
# 2. Esegui estrazione
python parser_pdf.py
# 3. Verifica: "Domande uniche: XXX"
# 4. Ricompila se serve
python build_exe.py
```

---

## 🛠️ Stack Tecnologico

| Componente | Tecnologia | Versione |
|------------|------------|----------|
| Linguaggio | Python | 3.10+ (3.12 consigliato) |
| GUI Framework | PySide6 (Qt6) | 6.12.1 |
| PDF Parsing | pymupdf (fitz) | 1.28.2 |
| PDF Generation | reportlab | 4.2.5 |
| Build | PyInstaller | Latest |
| Persistenza | JSON | Standard library |

---

## 🐛 Risoluzione Problemi Comuni

| Problema | Soluzione |
|----------|-----------|
| `DLL load failed` all'avvio | Usa Python Windows Store (vedi sezione Avvio) |
| `ModuleNotFoundError: PySide6` | `pip install --force-reinstall PySide6` |
| `ModuleNotFoundError: statistics` | File rinominato in `stats_manager.py` (conflitto stdlib) |
| L'EXE non parte | Verifica Windows 10/11 64-bit, antivirus non blocca |
| Quiz non genera (punteggio) | Aumenta range min/max o diminuisci num. domande |

---

## 📄 Licenza

**MIT License** - Vedi file [LICENSE](LICENSE) per dettagli.

> ⚠️ **Nota**: Il PDF delle domande (`domande_patentini_dd_689_0.pdf`) è proprietà dell'ente certificatore ministeriale e **NON** è incluso in questo repository (escluso da `.gitignore`).

---

## 📞 Contatti / Note

- **Autore**: elcorsinip-ui
- **Repository**: https://github.com/elcorsinip-ui/FitoPharmaLicense
- **Uso**: Personale / Educativo
- **Versione**: 1.1.0
- **Data**: Dicembre 2024

---

## 📚 Documentazione Aggiuntiva

- [QuizApp/README.md](QuizApp/README.md) - Documentazione tecnica completa
- [QuizApp/GUIDA_UTILIZZO.txt](QuizApp/GUIDA_UTILIZZO.txt) - Guida utente dettagliata