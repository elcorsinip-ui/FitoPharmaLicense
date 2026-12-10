#!/usr/bin/env python3
"""
Gestione statistiche: salvataggio e visualizzazione risultati quiz.
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict


@dataclass
class QuizRecord:
    """Record di un quiz completato."""
    date: str  # ISO format
    total_score: int
    max_possible_score: int
    percentage: float
    correct_count: int
    wrong_count: int
    total_questions: int
    mode: str  # 'esame' o 'allenamento'
    duration_seconds: int = 0
    quiz_score_range: str = ""  # es. "20-60"

    def to_dict(self) -> Dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'QuizRecord':
        return cls(**data)


class StatisticsManager:
    """Gestisce il salvataggio e il recupero delle statistiche."""

    def __init__(self, results_dir: str = "results"):
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.results_file = self.results_dir / "quiz_history.json"
        self._cache: Optional[List[QuizRecord]] = None

    def save_result(self, record: QuizRecord):
        """Salva un nuovo risultato quiz."""
        history = self._load_history()
        history.append(record)
        self._save_history(history)
        self._cache = None  # Invalida cache

    def _load_history(self) -> List[QuizRecord]:
        """Carica la cronologia dal file."""
        if self._cache is not None:
            return self._cache

        if not self.results_file.exists():
            self._cache = []
            return self._cache

        try:
            with open(self.results_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self._cache = [QuizRecord.from_dict(item) for item in data]
        except (json.JSONDecodeError, KeyError):
            self._cache = []
        return self._cache

    def _save_history(self, history: List[QuizRecord]):
        """Salva la cronologia sul file."""
        data = [record.to_dict() for record in history]
        with open(self.results_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_all_records(self) -> List[QuizRecord]:
        """Restituisce tutti i record ordinati per data (più recenti prima)."""
        history = self._load_history()
        return sorted(history, key=lambda x: x.date, reverse=True)

    def get_stats_summary(self) -> Dict:
        """Restituisce un riepilogo delle statistiche."""
        history = self._load_history()

        if not history:
            return {
                'total_quizzes': 0,
                'average_score': 0.0,
                'average_percentage': 0.0,
                'best_score': 0,
                'best_percentage': 0.0,
                'worst_score': 0,
                'last_score': 0,
                'last_percentage': 0.0,
                'total_correct': 0,
                'total_wrong': 0,
                'exam_mode_count': 0,
                'training_mode_count': 0
            }

        total_quizzes = len(history)
        total_score = sum(r.total_score for r in history)
        total_percentage = sum(r.percentage for r in history)
        total_correct = sum(r.correct_count for r in history)
        total_wrong = sum(r.wrong_count for r in history)

        best_record = max(history, key=lambda x: x.total_score)
        last_record = history[0]  # Più recente (già ordinato)

        exam_count = sum(1 for r in history if r.mode == 'esame')
        training_count = sum(1 for r in history if r.mode == 'allenamento')

        return {
            'total_quizzes': total_quizzes,
            'average_score': round(total_score / total_quizzes, 1),
            'average_percentage': round(total_percentage / total_quizzes, 1),
            'best_score': best_record.total_score,
            'best_percentage': best_record.percentage,
            'worst_score': min(r.total_score for r in history),
            'last_score': last_record.total_score,
            'last_percentage': last_record.percentage,
            'total_correct': total_correct,
            'total_wrong': total_wrong,
            'exam_mode_count': exam_count,
            'training_mode_count': training_count
        }

    def get_recent_records(self, limit: int = 10) -> List[QuizRecord]:
        """Restituisce gli ultimi N record."""
        history = self._load_history()
        return history[:limit]

    def clear_history(self):
        """Cancella tutta la cronologia."""
        self._save_history([])
        self._cache = []

    def export_to_csv(self, output_path: str):
        """Esporta la cronologia in formato CSV."""
        import csv
        history = self._load_history()

        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Data', 'Punteggio', 'Punteggio Max', 'Percentuale',
                'Corrette', 'Errate', 'Totale Domande', 'Modalità',
                'Durata (s)', 'Range Punteggio'
            ])
            for record in history:
                writer.writerow([
                    record.date,
                    record.total_score,
                    record.max_possible_score,
                    f"{record.percentage:.1f}%",
                    record.correct_count,
                    record.wrong_count,
                    record.total_questions,
                    record.mode,
                    record.duration_seconds,
                    record.quiz_score_range
                ])


def format_duration(seconds: int) -> str:
    """Formatta i secondi in MM:SS."""
    mins = seconds // 60
    secs = seconds % 60
    return f"{mins:02d}:{secs:02d}"