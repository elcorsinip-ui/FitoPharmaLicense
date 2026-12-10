# Quiz FitoPharma

Applicazione desktop per la preparazione all'esame di abilitazione all'acquisto e utilizzo dei prodotti fitosanitari.

## 📋 Descrizione

L'applicazione estrae le domande dal PDF ufficiale (`domande_patentini_dd_689_0.pdf`) e genera quiz casuali di 20 domande con punteggio totale compreso tra 20 e 60 punti.

## ✨ Funzionalità

- **Due modalità di gioco:**
  - 📝 **Modalità Esame**: risultato mostrato solo alla fine
  - 📚 **Modalità Allenamento**: feedback immediato dopo ogni risposta
- **Quiz personalizzabili**: numero domande (10-50), range punteggio (20-60)
- **Statistiche complete**: cronologia, medie, migliori risultati, export CSV
- **Revisione risposte**: visualizzazione dettagliata con evidenziazione corrette/errate
- **Timer integrato**: traccia la durata di ogni quiz
- **Tema scuro moderno**: interfaccia ottimizzata per studio prolungato
- **Eseguibile standalone**: nessun Python richiesto per l'utente finale

## 🚀 Avvio rapido

### Prerequisiti (solo per sviluppo)
- Python 3.10+
- Windows 10/11

### Installazione dipendenze
```bash
pip install -r requirements.txt
```

### Esecuzione da sorgente
```bash
python main.py
```

## 🔨 Build eseguibile Windows

### Metodo 1: Script batch (consigliato)
```bash
build_exe.bat
```

### Metodo 2: Python script
```bash
python build_exe.py
```

### Metodo 3: PyInstaller diretto
```bash
pip install pyinstaller
pyinstaller --name=QuizFitoPharma --onefile --windowed --clean --add-data="data;data" main.py
```

L'eseguibile sarà creato in `dist/QuizFitoPharma.exe`

## 📁 Struttura progetto

```
QuizApp/
├── main.py                 # Punto di ingresso
├── parser_pdf.py           # Estrazione domande da PDF
├── quiz_engine.py          # Logica quiz, selezione domande, punteggio
├── stats_manager.py        # Gestione statistiche e cronologia
├── requirements.txt        # Dipendenze Python
├── build_exe.py            # Script build PyInstaller
├── build_exe.bat           # Script build Windows
├── data/
│   └── questions.json      # Database domande (173 uniche da prime 24 pagine PDF)
├── results/
│   └── quiz_history.json   # Cronologia quiz (creata automaticamente)
└── gui/
    ├── __init__.py
    ├── main_window.py      # Finestra principale con stacked widget
    └── widgets.py          # Widget personalizzati (bottoni, card, progress, ecc.)
```

## ⚙️ Configurazione quiz

Dalle **Impostazioni** (⚙️) puoi modificare:

| Parametro | Default | Range |
|-----------|---------|-------|
| Numero domande | 20 | 10-50 |
| Punteggio minimo | 20 | 20-50 |
| Punteggio massimo | 60 | 30-60 |
| Mescola domande | ✅ | - |
| Mescola opzioni | ✅ | - |
| Mostra spiegazione (allenamento) | ✅ | - |

## 📊 Statistiche tracciate

- Totale quiz svolti
- Punteggio medio e percentuale media
- Miglior risultato (punteggio e %)
- Ultimo quiz svolto
- Conteggio per modalità (Esame vs Allenamento)
- Export CSV per analisi esterne

## 🔧 Rigenerare database domande

Se il PDF sorgente viene aggiornato:

```bash
python parser_pdf.py
```

Questo legge le prime 24 pagine del PDF in `../01.Document/domande_patentini_dd_689_0.pdf` ed estrae le domande uniche in `data/questions.json`.

## 📝 Note tecniche

- **Parser PDF**: Usa `pymupdf` (fitz) con regex per parsare il formato specifico
- **Deduplicazione**: Confronta testo normalizzato (lowercase, spazi) per rimuovere duplicati
- **Selezione quiz**: Campionamento casuale con retry (max 1000 tentativi) per rispettare vincolo punteggio 20-60
- **Shuffle opzioni**: Ogni domanda mescola A/B/C e traccia l'indice corretto
- **Persistenza**: JSON per domande e cronologia, nessun database esterno

## 🐛 Risoluzione problemi

### "DLL load failed" all'avvio
Assicurati di usare il Python corretto (Windows Store):
```bash
C:\Users\paolo.corsini\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.12_qbz5n2kfra8p0\python.exe main.py
```

### Modulo `statistics` non trovato
Il file `statistics.py` è stato rinominato in `stats_manager.py` per evitare conflitto con la stdlib Python.

### PySide6 non importa
Reinstalla con:
```bash
pip install --force-reinstall PySide6
```

## 📄 Licenza

Progetto per uso personale/educativo. Il PDF delle domande è proprietà dell'ente certificatore.

---

**Versione**: 1.0.0  
**Data**: 2024  
**Python**: 3.10+  
**GUI**: PySide6 (Qt6)