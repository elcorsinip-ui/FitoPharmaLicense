#!/usr/bin/env python3
"""
Parser per estrarre le domande dal PDF dell'esame FitoPharma.
Estrae domande a risposta multipla con formato:
DOMANDA
RISP.
CORRETTA P.TI
[testo domanda]
a) [opzione A]
b) [opzione B]
c) [opzione C]
[A|B|C]  <- risposta corretta
[1|2|3]  <- punteggio
"""

import fitz  # pymupdf
import json
import re
import os
from pathlib import Path


def extract_text_from_pdf(pdf_path: str, max_pages: int = 24) -> str:
    """Estrae tutto il testo dal PDF (prime max_pages pagine)."""
    doc = fitz.open(pdf_path)
    full_text = ''
    for page in doc[:max_pages]:
        full_text += page.get_text()
    doc.close()
    return full_text


def parse_questions(text: str) -> list[dict]:
    """
    Parsa il testo estratto e restituisce una lista di dizionari con le domande.
    Ogni dizionario contiene: numero, testo, a, b, c, risposta, punteggio
    """
    # Rimuoviamo le intestazioni di pagina
    text = re.sub(r'Pag \d+ di \d+', '', text)

    # Dividiamo per il pattern di intestazione "DOMANDA\nRISP.\nCORRETTA P.TI"
    pattern = r'DOMANDA\s*\n\s*RISP\.\s*\n\s*CORRETTA P\.TI\s*\n'
    blocks = re.split(pattern, text)

    all_questions = []

    for block in blocks[1:]:  # Skip first block (header)
        # Troviamo tutte le occorrenze di risposta+punteggio
        qa_pattern = r'\n([ABC])\n([123])\n'
        matches = list(re.finditer(qa_pattern, block))

        if not matches:
            continue

        prev_end = 0
        for match in matches:
            answer = match.group(1)
            score = int(match.group(2))
            match_start = match.start()

            # Il testo della domanda è tra prev_end e match_start
            question_block = block[prev_end:match_start].strip()
            prev_end = match.end()

            # Parsiamo il blocco domanda
            lines = question_block.split('\n')

            question_text = ""
            options = {'a': '', 'b': '', 'c': ''}
            current_opt = None

            for line in lines:
                stripped = line.strip()
                if not stripped:
                    continue

                opt_match = re.match(r'^([abc])\)\s*(.*)', stripped)
                if opt_match:
                    current_opt = opt_match.group(1)
                    options[current_opt] = opt_match.group(2).strip()
                elif current_opt:
                    options[current_opt] += ' ' + stripped
                else:
                    if question_text:
                        question_text += ' ' + stripped
                    else:
                        question_text = stripped

            # Pulizia
            question_text = question_text.strip()
            for k in options:
                options[k] = options[k].strip()

            if question_text and all(options.values()):
                all_questions.append({
                    'testo': clean_unicode(question_text),
                    'a': clean_unicode(options['a']),
                    'b': clean_unicode(options['b']),
                    'c': clean_unicode(options['c']),
                    'risposta': answer,
                    'punteggio': score
                })

    return all_questions


def clean_unicode(text: str) -> str:
    """Pulisce i caratteri Unicode problematici."""
    replacements = {
        '�': "'",
        '�': 'à',
        '�': 'è',
        '�': 'é',
        '�': 'ì',
        '�': 'ò',
        '�': 'ù',
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    # Normalizza spazi
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def deduplicate_questions(questions: list[dict]) -> list[dict]:
    """Rimuove domande duplicate basandosi sul testo normalizzato."""
    unique = []
    seen = set()

    for q in questions:
        norm_text = re.sub(r'\s+', ' ', q['testo'].lower().strip())
        if norm_text not in seen:
            seen.add(norm_text)
            unique.append(q)

    # Aggiungiamo numeri progressivi
    for i, q in enumerate(unique, 1):
        q['numero'] = i

    return unique


def save_questions_json(questions: list[dict], output_path: str):
    """Salva le domande in un file JSON."""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)


def load_questions_json(input_path: str) -> list[dict]:
    """Carica le domande da un file JSON."""
    with open(input_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def main():
    """Funzione principale per estrarre e salvare le domande."""
    pdf_path = Path(__file__).parent.parent / "01.Document" / "domande_patentini_dd_689_0.pdf"
    output_path = Path(__file__).parent / "data" / "questions.json"

    print(f"Analisi PDF: {pdf_path}")

    if not pdf_path.exists():
        print(f"ERRORE: File PDF non trovato: {pdf_path}")
        return

    # Estrazione
    text = extract_text_from_pdf(str(pdf_path))
    print(f"Testo estratto: {len(text)} caratteri")

    # Parsing
    questions = parse_questions(text)
    print(f"Domande estratte (raw): {len(questions)}")

    # Deduplicazione
    questions = deduplicate_questions(questions)
    print(f"Domande uniche: {len(questions)}")

    # Statistiche
    scores = [q['punteggio'] for q in questions]
    print(f"Distribuzione punteggi: 1={scores.count(1)}, 2={scores.count(2)}, 3={scores.count(3)}")
    print(f"Somma totale punteggi: {sum(scores)}")

    # Salvataggio
    save_questions_json(questions, str(output_path))
    print(f"Salvato in: {output_path}")

    # Anteprima
    print("\n--- Anteprime (prime 5) ---")
    for q in questions[:5]:
        print(f"\n{q['numero']}. [{q['punteggio']}] {q['testo'][:80]}...")
        print(f"   a) {q['a'][:60]}...")
        print(f"   b) {q['b'][:60]}...")
        print(f"   c) {q['c'][:60]}...")
        print(f"   Risposta: {q['risposta']}")


if __name__ == "__main__":
    main()