# Contributing to FitoPharma License

Grazie per l'interesse a contribuire! Questo progetto è principalmente per uso personale/educativo, ma contributi sono benvenuti.

## 🛠️ Setup Sviluppo

```bash
# 1. Fork e clona
git clone https://github.com/elcorsinip-ui/FitoPharmaLicense.git
cd FitoPharmaLicense

# 2. Crea virtual environment (opzionale ma consigliato)
python -m venv venv
venv\Scripts\activate  # Windows

# 3. Installa dipendenze
cd QuizApp
pip install -r requirements.txt
pip install pyinstaller pytest ruff

# 4. Verifica che tutto funzioni
python -c "from quiz_engine import QuizEngine; print('OK')"
python main.py  # Avvia GUI (richiede Python Windows Store)
```

## 📝 Standard di Codice

### Style Guide
- **Formatter**: `ruff format` (Black-compatible)
- **Linter**: `ruff check` (flake8-compatible)
- **Line length**: 100 caratteri
- **Import sorting**: `ruff` gestisce automaticamente (isort)

```bash
# Formatta tutto
ruff format QuizApp/

# Controlla errori
ruff check QuizApp/

# Fix automatici
ruff check QuizApp/ --fix
```

### Convenzioni Python
- **Type hints**: Obbligatori per funzioni pubbliche
- **Docstring**: Google style per classi/funzioni pubbliche
- **Naming**: `snake_case` funzioni/variabili, `PascalCase` classi, `UPPER_CASE` costanti
- **Dataclasses**: Usare `@dataclass` per strutture dati (vedi `quiz_engine.py`)

### Git Workflow
```bash
# 1. Crea branch feature
git checkout -b feature/nome-funzionalita

# 2. Sviluppa con commit atomici
git add .
git commit -m "feat: descrizione breve"

# 3. Push e apri PR
git push origin feature/nome-funzionalita
```

### Commit Messages (Conventional Commits)
```
feat:     Nuova funzionalità
fix:      Bug fix
docs:     Documentazione
style:    Formattazione (no logic change)
refactor: Ristrutturazione codice
test:     Aggiunta test
chore:    Manutenzione (build, deps, ecc.)
```

Esempi:
- `feat: aggiunta export PDF scheda quiz`
- `fix: correzione calcolo punteggio modalità esame`
- `docs: aggiornamento README per v1.1.0`

## 🧪 Testing

```bash
# Esegui tutti i test (CI locale)
cd QuizApp

# Test generazione quiz
python -c "
from quiz_engine import QuizEngine
engine = QuizEngine('data/questions.json')
questions = engine.generate_quiz(20, 20, 60)
print(f'Quiz: {len(questions)} domande, punteggio: {sum(q.punteggio for q in questions)}')
"

# Test generazione PDF
python -c "
from quiz_engine import QuizEngine
from pdf_generator import generate_quiz_pdf
engine = QuizEngine('data/questions.json')
questions = engine.generate_quiz(20, 20, 60)
path = generate_quiz_pdf(questions)
print(f'PDF: {path}')
"

# Test statistiche
python -c "
from stats_manager import StatisticsManager
stats = StatisticsManager('results/quiz_history.json')
print(f'Quiz totali: {stats.get_summary()[\"total_quizzes\"]}')"
```

## 🔨 Build & Release

### Build locale
```bash
cd QuizApp
python build_exe.py
# Output: dist/QuizFitoPharma.exe
```

### Release GitHub
1. Aggiorna versione in `main.py` e `QuizApp/README.md`
2. Crea tag: `git tag v1.2.0 && git push origin v1.2.0`
3. GitHub Actions farà build automatica e pubblicherà artifact

## 📋 Checklist PR

Prima di aprire una PR, verifica:

- [ ] `ruff check QuizApp/` passa senza errori
- [ ] `ruff format --check QuizApp/` passa
- [ ] Test generazione quiz passa
- [ ] Test generazione PDF passa
- [ ] Test statistiche passa
- [ ] Build `python build_exe.py` riesce
- [ ] Documentazione aggiornata se necessario (README, GUIDA_UTILIZZO.txt)
- [ ] Nessun file sensibile committato (PDF sorgenti, .env, ecc.)

## 🐛 Segnalazione Bug

Usa [GitHub Issues](https://github.com/elcorsinip-ui/FitoPharmaLicense/issues) con:
- Descrizione chiara del problema
- Passi per riprodurre
- Output atteso vs effettivo
- Screenshot (se GUI)
- Ambiente: OS, Python version, come avvii l'app

## 💡 Feature Requests

Apri una [Discussion](https://github.com/elcorsinip-ui/FitoPharmaLicense/discussions) o Issue con label `enhancement`.

---

**Nota**: Il PDF sorgente delle domande è proprietà dell'ente certificatore e non può essere incluso nella repo. Vedi `.gitignore`.