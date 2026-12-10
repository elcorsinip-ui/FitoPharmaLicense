#!/usr/bin/env python3
"""
Motore del quiz: gestisce la logica di selezione domande, punteggio, modalità.
"""

import json
import random
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum


class QuizMode(Enum):
    """Modalità di svolgimento del quiz."""
    EXAM = "esame"          # Risultato solo alla fine
    TRAINING = "allenamento"  # Feedback immediato
    PRINT = "stampa"        # Genera PDF per stampa (20 domande + soluzioni)


@dataclass
class Question:
    """Rappresenta una domanda del quiz."""
    numero: int
    testo: str
    a: str
    b: str
    c: str
    risposta: str  # 'A', 'B', o 'C'
    punteggio: int  # 1, 2, o 3
    # Opzioni in ordine fisso A, B, C
    options: List[tuple] = field(default_factory=list)
    correct_index: int = -1  # Indice (0,1,2) della risposta corretta (A=0, B=1, C=2)

    def __post_init__(self):
        self._init_options()

    def _init_options(self):
        """Inizializza le opzioni in ordine fisso A, B, C e trova l'indice corretto."""
        self.options = [
            ('A', self.a),
            ('B', self.b),
            ('C', self.c)
        ]
        # Mappa lettera a indice: A=0, B=1, C=2
        self.correct_index = {'A': 0, 'B': 1, 'C': 2}.get(self.risposta, -1)

    def get_option_text(self, index: int) -> str:
        """Restituisce il testo dell'opzione all'indice dato."""
        if 0 <= index < len(self.options):
            return self.options[index][1]
        return ""

    def get_option_letter(self, index: int) -> str:
        """Restituisce la lettera dell'opzione all'indice dato."""
        if 0 <= index < len(self.options):
            return self.options[index][0]
        return ""

    def is_correct(self, selected_index: int) -> bool:
        """Verifica se l'indice selezionato corrisponde alla risposta corretta."""
        return selected_index == self.correct_index


@dataclass
class QuizResult:
    """Risultato di un quiz completato."""
    total_score: int = 0
    max_possible_score: int = 0
    correct_count: int = 0
    wrong_count: int = 0
    total_questions: int = 0
    percentage: float = 0.0
    answers: List[Dict] = field(default_factory=list)  # Dettaglio risposte

    def calculate(self, questions: List[Question], user_answers: List[int]):
        """Calcola il risultato basato sulle risposte dell'utente."""
        self.total_questions = len(questions)
        self.max_possible_score = sum(q.punteggio for q in questions)
        self.total_score = 0
        self.correct_count = 0
        self.wrong_count = 0
        self.answers = []

        for i, (question, user_answer) in enumerate(zip(questions, user_answers)):
            is_correct = question.is_correct(user_answer)
            earned_score = question.punteggio if is_correct else 0
            self.total_score += earned_score

            if is_correct:
                self.correct_count += 1
            else:
                self.wrong_count += 1

            self.answers.append({
                'question_num': i + 1,
                'question_text': question.testo,
                'user_answer_index': user_answer,
                'user_answer_text': question.get_option_text(user_answer),
                'user_answer_letter': question.get_option_letter(user_answer),
                'correct_answer_index': question.correct_index,
                'correct_answer_text': question.get_option_text(question.correct_index),
                'correct_answer_letter': question.get_option_letter(question.correct_index),
                'is_correct': is_correct,
                'points': question.punteggio,
                'earned': earned_score
            })

        self.percentage = (self.total_score / self.max_possible_score * 100) if self.max_possible_score > 0 else 0


class QuizEngine:
    """Motore principale per la gestione del quiz."""

    def __init__(self, questions_file: str = "data/questions.json"):
        self.questions_file = Path(questions_file)
        self.all_questions: List[Question] = []
        self.current_quiz_questions: List[Question] = []
        self.user_answers: List[int] = []
        self.current_question_index: int = 0
        self.mode: QuizMode = QuizMode.EXAM
        self.target_min_score: int = 20
        self.target_max_score: int = 60
        self._load_questions()

    def _load_questions(self):
        """Carica le domande dal file JSON."""
        if not self.questions_file.exists():
            raise FileNotFoundError(f"File domande non trovato: {self.questions_file}")

        with open(self.questions_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.all_questions = []
        for q_data in data:
            q = Question(
                numero=q_data['numero'],
                testo=q_data['testo'],
                a=q_data['a'],
                b=q_data['b'],
                c=q_data['c'],
                risposta=q_data['risposta'],
                punteggio=q_data['punteggio']
            )
            self.all_questions.append(q)

        print(f"Caricate {len(self.all_questions)} domande")

    def generate_quiz(self, num_questions: int = 20, min_score: int = 20, max_score: int = 60) -> List[Question]:
        """
        Genera un quiz selezionando casualmente num_questions domande
        con punteggio totale compreso tra min_score e max_score.
        """
        self.target_min_score = min_score
        self.target_max_score = max_score

        if len(self.all_questions) < num_questions:
            raise ValueError(f"Non ci sono abbastanza domande: {len(self.all_questions)} < {num_questions}")

        max_attempts = 1000
        for attempt in range(max_attempts):
            # Seleziona domande casuali senza ripetizioni
            selected = random.sample(self.all_questions, num_questions)
            total_score = sum(q.punteggio for q in selected)

            if min_score <= total_score <= max_score:
                # Crea nuove istanze Question
                self.current_quiz_questions = []
                for q in selected:
                    new_q = Question(
                        numero=q.numero,
                        testo=q.testo,
                        a=q.a,
                        b=q.b,
                        c=q.c,
                        risposta=q.risposta,
                        punteggio=q.punteggio
                    )
                    self.current_quiz_questions.append(new_q)

                self.user_answers = [-1] * num_questions
                self.current_question_index = 0
                return self.current_quiz_questions

        # Se non trova combinazione valida, usa l'ultima selezione
        selected = random.sample(self.all_questions, num_questions)
        self.current_quiz_questions = []
        for q in selected:
            new_q = Question(
                numero=q.numero,
                testo=q.testo,
                a=q.a,
                b=q.b,
                c=q.c,
                risposta=q.risposta,
                punteggio=q.punteggio
            )
            self.current_quiz_questions.append(new_q)

        self.user_answers = [-1] * num_questions
        self.current_question_index = 0
        print(f"Attenzione: impossibile trovare quiz con punteggio {min_score}-{max_score} in {max_attempts} tentativi")
        return self.current_quiz_questions

    def get_current_question(self) -> Optional[Question]:
        """Restituisce la domanda corrente."""
        if 0 <= self.current_question_index < len(self.current_quiz_questions):
            return self.current_quiz_questions[self.current_question_index]
        return None

    def answer_current_question(self, answer_index: int) -> bool:
        """Registra la risposta per la domanda corrente."""
        if 0 <= self.current_question_index < len(self.user_answers):
            self.user_answers[self.current_question_index] = answer_index
            return True
        return False

    def next_question(self) -> bool:
        """Avanza alla domanda successiva."""
        if self.current_question_index < len(self.current_quiz_questions) - 1:
            self.current_question_index += 1
            return True
        return False

    def prev_question(self) -> bool:
        """Torna alla domanda precedente."""
        if self.current_question_index > 0:
            self.current_question_index -= 1
            return True
        return False

    def is_quiz_complete(self) -> bool:
        """Verifica se tutte le domande hanno una risposta."""
        return all(ans != -1 for ans in self.user_answers)

    def get_progress(self) -> tuple:
        """Restituisce (domanda_corrente, totale_domande, percentuale)."""
        current = self.current_question_index + 1
        total = len(self.current_quiz_questions)
        pct = (current / total * 100) if total > 0 else 0
        return (current, total, pct)

    def get_quiz_score_info(self) -> Dict:
        """Restituisce info sul punteggio del quiz corrente."""
        if not self.current_quiz_questions:
            return {'min': 0, 'max': 0, 'current': 0}
        total = sum(q.punteggio for q in self.current_quiz_questions)
        return {
            'min': self.target_min_score,
            'max': self.target_max_score,
            'current': total
        }

    def calculate_result(self) -> 'QuizResult':
        """Calcola il risultato finale del quiz."""
        result = QuizResult()
        result.calculate(self.current_quiz_questions, self.user_answers)
        return result

    def reset_quiz(self):
        """Resetta lo stato del quiz."""
        self.current_quiz_questions = []
        self.user_answers = []
        self.current_question_index = 0

    def set_mode(self, mode: QuizMode):
        """Imposta la modalità del quiz."""
        self.mode = mode

    def get_total_questions_count(self) -> int:
        """Restituisce il numero totale di domande nel database."""
        return len(self.all_questions)

    def get_score_distribution(self) -> Dict[int, int]:
        """Restituisce la distribuzione dei punteggi nel database."""
        dist = {1: 0, 2: 0, 3: 0}
        for q in self.all_questions:
            dist[q.punteggio] += 1
        return dist

    def generate_print_quiz(self, num_questions: int = 20, min_score: int = 20, max_score: int = 60) -> List[Question]:
        """
        Genera un quiz per la modalità stampa (PDF).
        Uguale a generate_quiz ma non resetta user_answers perché non serve interazione.
        """
        self.target_min_score = min_score
        self.target_max_score = max_score

        if len(self.all_questions) < num_questions:
            raise ValueError(f"Non ci sono abbastanza domande: {len(self.all_questions)} < {num_questions}")

        max_attempts = 1000
        for attempt in range(max_attempts):
            # Seleziona domande casuali senza ripetizioni
            selected = random.sample(self.all_questions, num_questions)
            total_score = sum(q.punteggio for q in selected)

            if min_score <= total_score <= max_score:
                # Crea nuove istanze Question
                self.current_quiz_questions = []
                for q in selected:
                    new_q = Question(
                        numero=q.numero,
                        testo=q.testo,
                        a=q.a,
                        b=q.b,
                        c=q.c,
                        risposta=q.risposta,
                        punteggio=q.punteggio
                    )
                    self.current_quiz_questions.append(new_q)

                self.user_answers = [-1] * num_questions
                self.current_question_index = 0
                return self.current_quiz_questions

        # Se non trova combinazione valida, usa l'ultima selezione
        selected = random.sample(self.all_questions, num_questions)
        self.current_quiz_questions = []
        for q in selected:
            new_q = Question(
                numero=q.numero,
                testo=q.testo,
                a=q.a,
                b=q.b,
                c=q.c,
                risposta=q.risposta,
                punteggio=q.punteggio
            )
            self.current_quiz_questions.append(new_q)

        self.user_answers = [-1] * num_questions
        self.current_question_index = 0
        print(f"Attenzione: impossibile trovare quiz con punteggio {min_score}-{max_score} in {max_attempts} tentativi")
        return self.current_quiz_questions