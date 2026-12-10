#!/usr/bin/env python3
"""
Finestra principale dell'applicazione Quiz FitoPharma.
"""

import sys
import time
from pathlib import Path
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QLabel, QMessageBox, QScrollArea, QFrame, QButtonGroup,
    QFormLayout, QSpinBox, QCheckBox, QGroupBox, QComboBox
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont

# Import moduli locali
sys.path.insert(0, str(Path(__file__).parent.parent))
from quiz_engine import QuizEngine, QuizMode, Question
from stats_manager import StatisticsManager, QuizRecord
from gui.widgets import (
    ModernButton, OptionButton, ProgressWidget, QuestionCard,
    StatCard, ThemeManager
)


class WelcomeScreen(QWidget):
    """Schermata di benvenuto/iniziale."""

    start_quiz_clicked = Signal(bool)  # True = training mode
    show_stats_clicked = Signal()
    show_settings_clicked = Signal()
    start_print_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(24)
        layout.setAlignment(Qt.AlignCenter)

        # Logo/Icon area
        title_layout = QVBoxLayout()
        title_layout.setSpacing(8)

        main_title = QLabel("Quiz FitoPharma")
        main_title.setFont(QFont("Segoe UI", 36, QFont.Bold))
        main_title.setStyleSheet(f"color: {theme['text_primary']};")
        main_title.setAlignment(Qt.AlignCenter)
        title_layout.addWidget(main_title)

        subtitle = QLabel("Esame abilitazione prodotti fitosanitari")
        subtitle.setFont(QFont("Segoe UI", 14))
        subtitle.setStyleSheet(f"color: {theme['text_secondary']};")
        subtitle.setAlignment(Qt.AlignCenter)
        title_layout.addWidget(subtitle)

        layout.addLayout(title_layout)
        layout.addSpacing(20)

        # Statistiche rapide
        self.stats_layout = QHBoxLayout()
        self.stats_layout.setSpacing(16)
        layout.addLayout(self.stats_layout)

        layout.addSpacing(30)

        # Pulsanti principali
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.setAlignment(Qt.AlignCenter)

        self.btn_start = ModernButton("🚀  Inizia Quiz", primary=True)
        self.btn_start.setFixedSize(280, 52)
        self.btn_start.setFont(QFont("Segoe UI", 13, QFont.Bold))
        self.btn_start.clicked.connect(self.start_quiz_clicked.emit)
        btn_layout.addWidget(self.btn_start, alignment=Qt.AlignCenter)

        self.btn_training = ModernButton("📚  Modalità Allenamento", primary=False)
        self.btn_training.setFixedSize(280, 52)
        self.btn_training.setFont(QFont("Segoe UI", 12))
        self.btn_training.clicked.connect(lambda: self.start_quiz_clicked.emit(True))
        btn_layout.addWidget(self.btn_training, alignment=Qt.AlignCenter)

        self.btn_print = ModernButton("🖨️  Modalità Stampa (PDF)", primary=False)
        self.btn_print.setFixedSize(280, 52)
        self.btn_print.setFont(QFont("Segoe UI", 12))
        self.btn_print.clicked.connect(self.start_print_clicked.emit)
        btn_layout.addWidget(self.btn_print, alignment=Qt.AlignCenter)

        layout.addLayout(btn_layout)
        layout.addSpacing(20)

        # Pulsanti secondari
        secondary_layout = QHBoxLayout()
        secondary_layout.setSpacing(12)
        secondary_layout.setAlignment(Qt.AlignCenter)

        self.btn_stats = ModernButton("📊 Statistiche", primary=False)
        self.btn_stats.setFixedSize(150, 44)
        self.btn_stats.clicked.connect(self.show_stats_clicked.emit)
        secondary_layout.addWidget(self.btn_stats)

        self.btn_settings = ModernButton("⚙️ Impostazioni", primary=False)
        self.btn_settings.setFixedSize(150, 44)
        self.btn_settings.clicked.connect(self.show_settings_clicked.emit)
        secondary_layout.addWidget(self.btn_settings)

        layout.addLayout(secondary_layout)

    def update_stats(self, stats: dict):
        """Aggiorna le card statistiche."""
        # Pulisce layout esistente
        while self.stats_layout.count():
            item = self.stats_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        theme = ThemeManager.get_theme()
        if stats.get('total_quizzes', 0) > 0:
            cards = [
                ("Quiz svolti", str(stats['total_quizzes']), f"Media: {stats['average_percentage']:.1f}%", theme['accent']),
                ("Miglior punteggio", str(stats['best_score']), f"{stats['best_percentage']:.1f}%", "#4CAF50"),
                ("Ultimo quiz", str(stats['last_score']), f"{stats['last_percentage']:.1f}%", "#FF9800"),
            ]
        else:
            cards = [
                ("Quiz svolti", "0", "Nessun quiz completato", theme['text_muted']),
                ("Miglior punteggio", "—", "—", theme['text_muted']),
                ("Ultimo quiz", "—", "—", theme['text_muted']),
            ]

        for title, value, subtitle, color in cards:
            card = StatCard(title, value, subtitle, color)
            card.setFixedWidth(200)
            self.stats_layout.addWidget(card)

    def refresh_theme(self):
        """Aggiorna il tema della schermata."""
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")

        # Aggiorna titolo
        for child in self.findChildren(QLabel):
            if child.text() == "Quiz FitoPharma":
                child.setStyleSheet(f"color: {theme['text_primary']};")
            elif child.text() == "Esame abilitazione prodotti fitosanitari":
                child.setStyleSheet(f"color: {theme['text_secondary']};")

        # Le card verranno aggiornate al prossimo update_stats()


class QuizScreen(QWidget):
    """Schermata del quiz attivo."""

    answer_selected = Signal(int)
    next_clicked = Signal()
    prev_clicked = Signal()
    quit_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_question: Question = None
        self.is_training_mode = False
        self.setup_ui()

    def setup_ui(self):
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 16, 24, 24)
        main_layout.setSpacing(16)

        # Header con progress
        self.progress = ProgressWidget()
        main_layout.addWidget(self.progress)

        # Scroll area per la domanda
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"""
            QScrollArea {{
                background: transparent;
                border: none;
            }}
            QScrollBar:vertical {{
                background: {theme['scroll_bg']};
                width: 8px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background: {theme['scroll_handle']};
                border-radius: 4px;
                min-height: 30px;
            }}
        """)

        self.question_widget = QWidget()
        self.question_layout = QVBoxLayout(self.question_widget)
        self.question_layout.setContentsMargins(0, 0, 0, 0)
        self.question_layout.setSpacing(20)

        # Numero domanda
        self.question_number_label = QLabel("Domanda 1/20")
        self.question_number_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.question_number_label.setStyleSheet(f"color: {theme['accent']};")
        self.question_layout.addWidget(self.question_number_label)

        # Testo domanda
        self.question_text = QLabel()
        self.question_text.setFont(QFont("Segoe UI", 13))
        self.question_text.setStyleSheet(f"color: {theme['text_primary']}; line-height: 1.5;")
        self.question_text.setWordWrap(True)
        self.question_layout.addWidget(self.question_text)

        # Opzioni
        self.options_group = QButtonGroup(self)
        self.options_group.setExclusive(True)
        self.options_widget = QWidget()
        self.options_layout = QVBoxLayout(self.options_widget)
        self.options_layout.setSpacing(12)
        self.question_layout.addWidget(self.options_widget)

        # Spazio per feedback (modalità allenamento)
        self.feedback_label = QLabel()
        self.feedback_label.setFont(QFont("Segoe UI", 11))
        self.feedback_label.setWordWrap(True)
        self.feedback_label.setVisible(False)
        self.question_layout.addWidget(self.feedback_label)

        self.question_layout.addStretch()

        scroll.setWidget(self.question_widget)
        main_layout.addWidget(scroll, 1)

        # Pulsanti navigazione
        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(12)

        self.btn_prev = ModernButton("← Indietro", primary=False)
        self.btn_prev.setFixedSize(130, 48)
        self.btn_prev.clicked.connect(self.prev_clicked.emit)
        nav_layout.addWidget(self.btn_prev)

        nav_layout.addStretch()

        self.btn_next = ModernButton("Avanti →", primary=True)
        self.btn_next.setFixedSize(130, 48)
        self.btn_next.clicked.connect(self._on_next_clicked)
        nav_layout.addWidget(self.btn_next)

        main_layout.addLayout(nav_layout)

        # Pulsante esci
        quit_layout = QHBoxLayout()
        quit_layout.addStretch()
        self.btn_quit = ModernButton("Esci dal quiz", primary=False)
        self.btn_quit.setFixedSize(140, 38)
        self.btn_quit.clicked.connect(self.quit_clicked.emit)
        quit_layout.addWidget(self.btn_quit)
        main_layout.addLayout(quit_layout)

    def set_question(self, question: Question, current: int, total: int, is_training: bool = False):
        """Imposta la domanda corrente."""
        self.current_question = question
        self.is_training_mode = is_training

        # Aggiorna progress
        self.progress.update_progress(current, total)
        self.question_number_label.setText(f"Domanda {current} di {total}")

        # Testo domanda
        self.question_text.setText(question.testo)

        # Pulisce opzioni precedenti
        for btn in self.options_group.buttons():
            self.options_group.removeButton(btn)
            btn.deleteLater()

        # Crea nuovi pulsanti opzioni
        for i in range(3):
            letter = question.get_option_letter(i)
            text = question.get_option_text(i)
            btn = OptionButton(letter, text, i)
            self.options_group.addButton(btn, i)
            self.options_layout.addWidget(btn)

            # Connetti segnale
            btn.toggled.connect(lambda checked, idx=i: self._on_option_toggled(checked, idx))

        # Ripristina selezione salvata (se si torna indietro)
        # Nota: l'engine gestisce le risposte, qui solo UI

        # Nascondi feedback
        self.feedback_label.setVisible(False)

        # Aggiorna stato pulsanti
        self._update_nav_buttons(current, total)

    def _on_option_toggled(self, checked: bool, index: int):
        if checked:
            self.answer_selected.emit(index)

            # Modalità allenamento: feedback immediato
            if self.is_training_mode and self.current_question:
                is_correct = self.current_question.is_correct(index)
                if is_correct:
                    self.feedback_label.setText("✅ Risposta corretta!")
                    self.feedback_label.setStyleSheet("color: #4CAF50; background: rgba(76, 175, 80, 0.1); padding: 12px; border-radius: 8px; border: 1px solid #4CAF50;")
                else:
                    correct_idx = self.current_question.correct_index
                    correct_letter = self.current_question.get_option_letter(correct_idx)
                    correct_text = self.current_question.get_option_text(correct_idx)
                    self.feedback_label.setText(
                        f"❌ Risposta errata.\n"
                        f"La risposta corretta è: {correct_letter}) {correct_text}"
                    )
                    self.feedback_label.setStyleSheet("color: #F44336; background: rgba(244, 67, 54, 0.1); padding: 12px; border-radius: 8px; border: 1px solid #F44336;")
                self.feedback_label.setVisible(True)

    def _on_next_clicked(self):
        # Verifica che sia stata selezionata una risposta
        if self.options_group.checkedId() == -1:
            # Nessuna selezione - mostra avviso
            self.question_number_label.setStyleSheet("color: #F44336;")
            QTimer.singleShot(1000, lambda: self.question_number_label.setStyleSheet("color: #2E86AB;"))
            return
        self.next_clicked.emit()

    def _update_nav_buttons(self, current: int, total: int):
        self.btn_prev.setEnabled(current > 1)
        if current == total:
            self.btn_next.setText("Concludi")
        else:
            self.btn_next.setText("Avanti →")

    def set_user_answer(self, index: int):
        """Imposta visivamente la risposta dell'utente (per navigazione indietro)."""
        btn = self.options_group.button(index)
        if btn:
            btn.setChecked(True)

    def refresh_theme(self):
        """Aggiorna il tema della schermata."""
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")

        # Aggiorna scroll area
        scroll = self.findChild(QScrollArea)
        if scroll:
            scroll.setStyleSheet(f"""
                QScrollArea {{
                    background: transparent;
                    border: none;
                }}
                QScrollBar:vertical {{
                    background: {theme['scroll_bg']};
                    width: 8px;
                    border-radius: 4px;
                }}
                QScrollBar::handle:vertical {{
                    background: {theme['scroll_handle']};
                    border-radius: 4px;
                    min-height: 30px;
                }}
            """)

        # Aggiorna label numero domanda
        self.question_number_label.setStyleSheet(f"color: {theme['accent']};")

        # Aggiorna label testo domanda
        self.question_text.setStyleSheet(f"color: {theme['text_primary']}; line-height: 1.5;")

        # Il feedback label mantiene i suoi colori hardcoded per corretto/errato


class ResultScreen(QWidget):
    """Schermata risultati finali."""

    retry_clicked = Signal()
    review_clicked = Signal()
    home_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(20)
        main_layout.setAlignment(Qt.AlignCenter)

        # Titolo
        self.title_label = QLabel("Quiz Completato!")
        self.title_label.setFont(QFont("Segoe UI", 28, QFont.Bold))
        self.title_label.setStyleSheet(f"color: {theme['text_primary']};")
        self.title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.title_label)

        # Score card
        self.score_card = QFrame()
        self.score_card.setFixedHeight(180)
        self.score_card.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {theme['bg_card']}, stop:1 {theme['bg_main']});
                border: 2px solid {theme['border']};
                border-radius: 16px;
            }}
        """)
        score_layout = QHBoxLayout(self.score_card)
        score_layout.setContentsMargins(30, 20, 30, 20)

        # Punteggio principale
        self.main_score = QLabel("0 / 60")
        self.main_score.setFont(QFont("Segoe UI", 48, QFont.Bold))
        self.main_score.setStyleSheet(f"color: {theme['accent']};")
        self.main_score.setAlignment(Qt.AlignCenter)
        score_layout.addWidget(self.main_score, 1)

        # Dettagli
        details_layout = QVBoxLayout()
        details_layout.setSpacing(8)

        self.percentage_label = QLabel("0%")
        self.percentage_label.setFont(QFont("Segoe UI", 24, QFont.Bold))
        self.percentage_label.setStyleSheet(f"color: {theme['text_primary']};")
        self.percentage_label.setAlignment(Qt.AlignCenter)
        details_layout.addWidget(self.percentage_label)

        self.correct_wrong_label = QLabel("Corrette: 0  •  Errate: 0")
        self.correct_wrong_label.setFont(QFont("Segoe UI", 12))
        self.correct_wrong_label.setStyleSheet(f"color: {theme['text_secondary']};")
        self.correct_wrong_label.setAlignment(Qt.AlignCenter)
        details_layout.addWidget(self.correct_wrong_label)

        self.range_label = QLabel("Range quiz: 20-60")
        self.range_label.setFont(QFont("Segoe UI", 10))
        self.range_label.setStyleSheet(f"color: {theme['text_muted']};")
        self.range_label.setAlignment(Qt.AlignCenter)
        details_layout.addWidget(self.range_label)

        details_layout.addStretch()
        score_layout.addLayout(details_layout, 1)

        main_layout.addWidget(self.score_card)

        # Pulsanti azione
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(16)
        btn_layout.setAlignment(Qt.AlignCenter)

        self.btn_review = ModernButton("📋 Revisione", primary=True)
        self.btn_review.setFixedSize(160, 50)
        self.btn_review.clicked.connect(self.review_clicked.emit)
        btn_layout.addWidget(self.btn_review)

        self.btn_retry = ModernButton("🔄 Rifai Quiz", primary=False)
        self.btn_retry.setFixedSize(160, 50)
        self.btn_retry.clicked.connect(self.retry_clicked.emit)
        btn_layout.addWidget(self.btn_retry)

        self.btn_home = ModernButton("🏠 Home", primary=False)
        self.btn_home.setFixedSize(130, 50)
        self.btn_home.clicked.connect(self.home_clicked.emit)
        btn_layout.addWidget(self.btn_home)

        main_layout.addLayout(btn_layout)

    def set_result(self, result, quiz_score_range: str):
        """Imposta i dati del risultato."""
        self.main_score.setText(f"{result.total_score} / {result.max_possible_score}")
        self.percentage_label.setText(f"{result.percentage:.1f}%")

        # Colore in base alla percentuale
        if result.percentage >= 80:
            color = "#4CAF50"
        elif result.percentage >= 60:
            color = "#FF9800"
        else:
            color = "#F44336"

        self.main_score.setStyleSheet(f"color: {color};")
        self.percentage_label.setStyleSheet(f"color: {color};")

        self.correct_wrong_label.setText(
            f"✅ Corrette: {result.correct_count}  •  ❌ Errate: {result.wrong_count}"
        )
        self.range_label.setText(f"Range quiz: {quiz_score_range}")

    def refresh_theme(self):
        """Aggiorna il tema della schermata."""
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")

        # Aggiorna titolo
        self.title_label.setStyleSheet(f"color: {theme['text_primary']};")

        # Aggiorna score card
        self.score_card.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {theme['bg_card']}, stop:1 {theme['bg_main']});
                border: 2px solid {theme['border']};
                border-radius: 16px;
            }}
        """)

        # Aggiorna label punteggio principale (mantiene il colore basato sulla percentuale)
        # Aggiorna label percentuale (mantiene il colore basato sulla percentuale)
        # Aggiorna label corrette/errate
        self.correct_wrong_label.setStyleSheet(f"color: {theme['text_secondary']};")

        # Aggiorna label range
        self.range_label.setStyleSheet(f"color: {theme['text_muted']};")


class ReviewScreen(QWidget):
    """Schermata revisione risposte."""

    back_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # Header
        header = QHBoxLayout()
        title = QLabel("Revisione Risposte")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setStyleSheet(f"color: {theme['text_primary']};")
        header.addWidget(title)
        header.addStretch()

        self.btn_back = ModernButton("← Indietro", primary=False)
        self.btn_back.setFixedSize(120, 40)
        self.btn_back.clicked.connect(self.back_clicked.emit)
        header.addWidget(self.btn_back)

        main_layout.addLayout(header)

        # Scroll area per le card
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"""
            QScrollArea {{ background: transparent; border: none; }}
            QScrollBar:vertical {{ background: {theme['scroll_bg']}; width: 8px; border-radius: 4px; }}
            QScrollBar::handle:vertical {{ background: {theme['scroll_handle']}; border-radius: 4px; min-height: 30px; }}
        """)

        self.review_widget = QWidget()
        self.review_layout = QVBoxLayout(self.review_widget)
        self.review_layout.setContentsMargins(0, 0, 0, 0)
        self.review_layout.setSpacing(12)

        scroll.setWidget(self.review_widget)
        main_layout.addWidget(scroll, 1)

    def set_answers(self, answers: list):
        """Popola la revisione con le risposte."""
        # Pulisce
        while self.review_layout.count():
            item = self.review_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Aggiunge card per ogni risposta
        for ans in answers:
            card = QuestionCard(ans)
            self.review_layout.addWidget(card)

        self.review_layout.addStretch()

    def refresh_theme(self):
        """Aggiorna il tema della schermata."""
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")

        # Aggiorna titolo
        for child in self.findChildren(QLabel):
            if child.text() == "Revisione Risposte":
                child.setStyleSheet(f"color: {theme['text_primary']};")

        # Aggiorna scroll area
        scroll = self.findChild(QScrollArea)
        if scroll:
            scroll.setStyleSheet(f"""
                QScrollArea {{ background: transparent; border: none; }}
                QScrollBar:vertical {{ background: {theme['scroll_bg']}; width: 8px; border-radius: 4px; }}
                QScrollBar::handle:vertical {{ background: {theme['scroll_handle']}; border-radius: 4px; min-height: 30px; }}
            """)


class StatsScreen(QWidget):
    """Schermata statistiche."""

    back_clicked = Signal()
    export_clicked = Signal()
    clear_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 16, 24, 24)
        main_layout.setSpacing(16)

        # Header
        header = QHBoxLayout()
        title = QLabel("📊 Statistiche")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet(f"color: {theme['text_primary']};")
        header.addWidget(title)
        header.addStretch()

        self.btn_export = ModernButton("📤 Esporta CSV", primary=False)
        self.btn_export.setFixedSize(140, 40)
        self.btn_export.clicked.connect(self.export_clicked.emit)
        header.addWidget(self.btn_export)

        self.btn_clear = ModernButton("🗑️ Cancella", primary=False)
        self.btn_clear.setFixedSize(120, 40)
        self.btn_clear.clicked.connect(self.clear_clicked.emit)
        header.addWidget(self.btn_clear)

        self.btn_back = ModernButton("← Home", primary=False)
        self.btn_back.setFixedSize(100, 40)
        self.btn_back.clicked.connect(self.back_clicked.emit)
        header.addWidget(self.btn_back)

        main_layout.addLayout(header)

        # Grid statistiche
        self.stats_grid = QWidget()
        self.stats_grid_layout = QHBoxLayout(self.stats_grid)
        self.stats_grid_layout.setSpacing(16)
        main_layout.addWidget(self.stats_grid)

        # Lista quiz recenti
        recent_label = QLabel("Quiz Recenti")
        recent_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        recent_label.setStyleSheet(f"color: {theme['text_primary']}; margin-top: 10px;")
        main_layout.addWidget(recent_label)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f"""
            QScrollArea {{ background: transparent; border: none; }}
            QScrollBar:vertical {{ background: {theme['scroll_bg']}; width: 8px; border-radius: 4px; }}
            QScrollBar::handle:vertical {{ background: {theme['scroll_handle']}; border-radius: 4px; min-height: 30px; }}
        """)

        self.recent_widget = QWidget()
        self.recent_layout = QVBoxLayout(self.recent_widget)
        self.recent_layout.setContentsMargins(0, 0, 0, 0)
        self.recent_layout.setSpacing(8)

        scroll.setWidget(self.recent_widget)
        main_layout.addWidget(scroll, 1)

    def update_stats(self, summary: dict, recent_records: list):
        """Aggiorna la visualizzazione statistiche."""
        # Pulisce grid
        while self.stats_grid_layout.count():
            item = self.stats_grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        theme = ThemeManager.get_theme()
        # Card statistiche
        cards_data = [
            ("Totale Quiz", str(summary['total_quizzes']), "", theme['accent']),
            ("Media Punteggio", f"{summary['average_score']:.1f}", f"{summary['average_percentage']:.1f}%", "#4CAF50"),
            ("Miglior Risultato", str(summary['best_score']), f"{summary['best_percentage']:.1f}%", "#FF9800"),
            ("Ultimo Quiz", str(summary['last_score']), f"{summary['last_percentage']:.1f}%", "#9C27B0"),
            ("Modalità Esame", str(summary['exam_mode_count']), "", "#2196F3"),
            ("Modalità Allenamento", str(summary['training_mode_count']), "", "#FF5722"),
        ]

        for title, value, subtitle, color in cards_data:
            card = StatCard(title, value, subtitle, color)
            self.stats_grid_layout.addWidget(card)

        # Pulisce lista recenti
        while self.recent_layout.count():
            item = self.recent_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not recent_records:
            empty_label = QLabel("Nessun quiz completato")
            empty_label.setFont(QFont("Segoe UI", 12))
            empty_label.setStyleSheet(f"color: {theme['text_muted']}; padding: 20px;")
            empty_label.setAlignment(Qt.AlignCenter)
            self.recent_layout.addWidget(empty_label)
        else:
            for record in recent_records:
                item = RecentQuizItem(record)
                self.recent_layout.addWidget(item)

        self.recent_layout.addStretch()

    def refresh_theme(self):
        """Aggiorna il tema della schermata."""
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")

        # Aggiorna header
        for child in self.findChildren(QLabel):
            if child.text() == "📊 Statistiche":
                child.setStyleSheet(f"color: {theme['text_primary']};")
            elif child.text() == "Quiz Recenti":
                child.setStyleSheet(f"color: {theme['text_primary']}; margin-top: 10px;")
            elif child.text() == "Nessun quiz completato":
                child.setStyleSheet(f"color: {theme['text_muted']}; padding: 20px;")

        # Aggiorna scroll area
        scroll = self.findChild(QScrollArea)
        if scroll:
            scroll.setStyleSheet(f"""
                QScrollArea {{ background: transparent; border: none; }}
                QScrollBar:vertical {{ background: {theme['scroll_bg']}; width: 8px; border-radius: 4px; }}
                QScrollBar::handle:vertical {{ background: {theme['scroll_handle']}; border-radius: 4px; min-height: 30px; }}
            """)

        # Le card verranno aggiornate al prossimo update_stats()


class RecentQuizItem(QFrame):
    """Item per la lista quiz recenti."""

    def __init__(self, record, parent=None):
        super().__init__(parent)
        self.record = record
        self.setFixedHeight(70)
        self._apply_theme_style()
        self.setup_ui()

    def _apply_theme_style(self):
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"""
            QFrame {{
                background: {theme['bg_card']};
                border: 1px solid {theme['border']};
                border-radius: 10px;
            }}
            QFrame:hover {{
                border-color: {theme['accent']};
            }}
        """)

    def setup_ui(self):
        theme = ThemeManager.get_theme()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(16)

        # Data e modalità
        left_layout = QVBoxLayout()
        left_layout.setSpacing(2)

        date_str = self.record.date[:16].replace('T', ' ')
        mode_icon = "📝" if self.record.mode == 'esame' else "📚"
        date_label = QLabel(f"{mode_icon}  {date_str}")
        date_label.setFont(QFont("Segoe UI", 10))
        date_label.setStyleSheet(f"color: {theme['text_primary']};")
        left_layout.addWidget(date_label)

        range_label = QLabel(f"Range: {self.record.quiz_score_range}  •  Durata: {self.format_duration(self.record.duration_seconds)}")
        range_label.setFont(QFont("Segoe UI", 9))
        range_label.setStyleSheet(f"color: {theme['text_muted']};")
        left_layout.addWidget(range_label)

        layout.addLayout(left_layout, 1)

        # Punteggio
        score_layout = QVBoxLayout()
        score_layout.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        score_layout.setSpacing(2)

        score_label = QLabel(f"{self.record.total_score} / {self.record.max_possible_score}")
        score_label.setFont(QFont("Segoe UI", 18, QFont.Bold))
        if self.record.percentage >= 80:
            score_label.setStyleSheet("color: #4CAF50;")
        elif self.record.percentage >= 60:
            score_label.setStyleSheet("color: #FF9800;")
        else:
            score_label.setStyleSheet("color: #F44336;")
        score_layout.addWidget(score_label)

        pct_label = QLabel(f"{self.record.percentage:.1f}%")
        pct_label.setFont(QFont("Segoe UI", 10))
        pct_label.setStyleSheet(f"color: {theme['text_secondary']};")
        score_layout.addWidget(pct_label)

        layout.addLayout(score_layout)

    @staticmethod
    def format_duration(seconds: int) -> str:
        mins = seconds // 60
        secs = seconds % 60
        return f"{mins:02d}:{secs:02d}"

    def refresh_theme(self):
        """Aggiorna il tema dell'item."""
        self._apply_theme_style()
        theme = ThemeManager.get_theme()

        # Aggiorna label
        for child in self.findChildren(QLabel):
            text = child.text()
            if text.endswith('%'):
                child.setStyleSheet(f"color: {theme['text_secondary']};")
            elif '•' in text or text.startswith('📝') or text.startswith('📚'):
                child.setStyleSheet(f"color: {theme['text_muted']};")
            elif '/' in text and any(c.isdigit() for c in text):
                # Score label - keeps its color based on percentage
                pass
            else:
                child.setStyleSheet(f"color: {theme['text_primary']};")


class SettingsScreen(QWidget):
    """Schermata impostazioni."""

    back_clicked = Signal()
    settings_changed = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 16, 24, 24)
        main_layout.setSpacing(16)

        # Header
        header = QHBoxLayout()
        title = QLabel("⚙️ Impostazioni")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet(f"color: {theme['text_primary']};")
        header.addWidget(title)
        header.addStretch()

        self.btn_back = ModernButton("← Home", primary=False)
        self.btn_back.setFixedSize(100, 40)
        self.btn_back.clicked.connect(self.back_clicked.emit)
        header.addWidget(self.btn_back)

        main_layout.addLayout(header)

        # Form impostazioni
        from PySide6.QtWidgets import QSpinBox, QFormLayout, QCheckBox, QGroupBox, QComboBox

        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        form_layout.setLabelAlignment(Qt.AlignRight)
        form_layout.setFormAlignment(Qt.AlignCenter)
        form_layout.setSpacing(16)
        form_layout.setContentsMargins(40, 20, 40, 20)

        # Style per spinbox
        def get_spin_style():
            theme = ThemeManager.get_theme()
            return f"""
                QSpinBox {{
                    background: {theme['bg_input']};
                    border: 2px solid {theme['border']};
                    border-radius: 6px;
                    padding: 8px 12px;
                    color: {theme['text_primary']};
                    font-size: 12px;
                    min-width: 100px;
                }}
                QSpinBox:focus {{ border-color: {theme['border_focus']}; }}
            """

        self.min_spin = QSpinBox()
        self.min_spin.setRange(20, 50)
        self.min_spin.setValue(20)
        self.min_spin.setStyleSheet(get_spin_style())
        form_layout.addRow("Punteggio minimo quiz:", self.min_spin)

        self.max_spin = QSpinBox()
        self.max_spin.setRange(30, 60)
        self.max_spin.setValue(60)
        self.max_spin.setStyleSheet(get_spin_style())
        form_layout.addRow("Punteggio massimo quiz:", self.max_spin)

        self.num_q_spin = QSpinBox()
        self.num_q_spin.setRange(10, 50)
        self.num_q_spin.setValue(20)
        self.num_q_spin.setStyleSheet(get_spin_style())
        form_layout.addRow("Numero domande per quiz:", self.num_q_spin)

        # Selettore tema
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Scuro", "Chiaro"])
        self.theme_combo.setStyleSheet(f"""
            QComboBox {{
                background: {theme['bg_input']};
                border: 2px solid {theme['border']};
                border-radius: 6px;
                padding: 8px 12px;
                color: {theme['text_primary']};
                font-size: 12px;
                min-width: 100px;
            }}
            QComboBox:focus {{ border-color: {theme['border_focus']}; }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
            QComboBox QAbstractItemView {{
                background: {theme['bg_card']};
                border: 1px solid {theme['border']};
                color: {theme['text_primary']};
                selection-background-color: {theme['accent']};
            }}
        """)
        self.theme_combo.currentIndexChanged.connect(self._on_theme_changed)
        form_layout.addRow("Tema:", self.theme_combo)

        main_layout.addWidget(form_widget)

        # Opzioni aggiuntive
        options_group = QGroupBox("Opzioni")
        options_group.setFont(QFont("Segoe UI", 12, QFont.Bold))
        options_group.setStyleSheet(f"""
            QGroupBox {{
                color: {theme['text_primary']};
                border: 1px solid {theme['group_border']};
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 12px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }}
        """)
        options_layout = QVBoxLayout(options_group)
        options_layout.setSpacing(12)
        options_layout.setContentsMargins(16, 20, 16, 16)

        def get_checkbox_style():
            theme = ThemeManager.get_theme()
            return f"""
                QCheckBox {{
                    color: {theme['text_secondary']};
                    font-size: 11px;
                    spacing: 10px;
                }}
                QCheckBox::indicator {{
                    width: 20px;
                    height: 20px;
                    border-radius: 4px;
                    border: 2px solid {theme['checkbox_indicator_border']};
                    background: {theme['checkbox_indicator_bg']};
                }}
                QCheckBox::indicator:checked {{
                    border-color: {theme['checkbox_checked_border']};
                    background: {theme['checkbox_checked_bg']};
                    image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIiIGhlaWdodD0iOSIgdmlld0JveD0iMCAwIDEyIDkiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+PHBhdGggZD0iTTEwLjUgMUwyLjUgOUwwIDEuNSIgc3Ryb2tlPSJ3aGl0ZSIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4=);
                }}
            """

        self.shuffle_questions = QCheckBox("Mescola ordine domande")
        self.shuffle_questions.setChecked(True)
        self.shuffle_questions.setStyleSheet(get_checkbox_style())
        options_layout.addWidget(self.shuffle_questions)

        self.show_explanation = QCheckBox("Mostra spiegazione (modalità allenamento)")
        self.show_explanation.setChecked(True)
        self.show_explanation.setStyleSheet(get_checkbox_style())
        options_layout.addWidget(self.show_explanation)

        main_layout.addWidget(options_group)
        main_layout.addStretch()

        # Pulsante salva
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.btn_save = ModernButton("💾 Salva Impostazioni", primary=True)
        self.btn_save.setFixedSize(200, 48)
        self.btn_save.clicked.connect(self._on_save)
        btn_layout.addWidget(self.btn_save)
        main_layout.addLayout(btn_layout)

    def _on_theme_changed(self, index: int):
        """Gestisce il cambio di tema."""
        theme_name = "dark" if index == 0 else "light"
        ThemeManager.set_theme(theme_name)
        # Emette segnale per aggiornare tutta l'applicazione
        self.settings_changed.emit(self._get_current_settings())

    def _get_current_settings(self):
        return {
            'min_score': self.min_spin.value(),
            'max_score': self.max_spin.value(),
            'num_questions': self.num_q_spin.value(),
            'shuffle_questions': self.shuffle_questions.isChecked(),
            'show_explanation': self.show_explanation.isChecked(),
            'theme': ThemeManager.get_current_theme_name()
        }

    def _on_save(self):
        settings = self._get_current_settings()
        self.settings_changed.emit(settings)

    def load_settings(self, settings: dict):
        """Carica le impostazioni nell'interfaccia."""
        self.min_spin.setValue(settings.get('min_score', 20))
        self.max_spin.setValue(settings.get('max_score', 60))
        self.num_q_spin.setValue(settings.get('num_questions', 20))
        self.shuffle_questions.setChecked(settings.get('shuffle_questions', True))
        self.show_explanation.setChecked(settings.get('show_explanation', True))

        theme = settings.get('theme', 'dark')
        self.theme_combo.setCurrentIndex(0 if theme == 'dark' else 1)
        ThemeManager.set_theme(theme)

    def refresh_theme(self):
        """Aggiorna il tema della schermata."""
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"background: {theme['bg_main']};")

        # Aggiorna spinbox
        spin_style = f"""
            QSpinBox {{
                background: {theme['bg_input']};
                border: 2px solid {theme['border']};
                border-radius: 6px;
                padding: 8px 12px;
                color: {theme['text_primary']};
                font-size: 12px;
                min-width: 100px;
            }}
            QSpinBox:focus {{ border-color: {theme['border_focus']}; }}
        """
        for spin in [self.min_spin, self.max_spin, self.num_q_spin]:
            spin.setStyleSheet(spin_style)

        # Aggiorna combo tema
        self.theme_combo.setStyleSheet(f"""
            QComboBox {{
                background: {theme['bg_input']};
                border: 2px solid {theme['border']};
                border-radius: 6px;
                padding: 8px 12px;
                color: {theme['text_primary']};
                font-size: 12px;
                min-width: 100px;
            }}
            QComboBox:focus {{ border-color: {theme['border_focus']}; }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
            QComboBox QAbstractItemView {{
                background: {theme['bg_card']};
                border: 1px solid {theme['border']};
                color: {theme['text_primary']};
                selection-background-color: {theme['accent']};
            }}
        """)

        # Aggiorna checkbox
        checkbox_style = f"""
            QCheckBox {{
                color: {theme['text_secondary']};
                font-size: 11px;
                spacing: 10px;
            }}
            QCheckBox::indicator {{
                width: 20px;
                height: 20px;
                border-radius: 4px;
                border: 2px solid {theme['checkbox_indicator_border']};
                background: {theme['checkbox_indicator_bg']};
            }}
            QCheckBox::indicator:checked {{
                border-color: {theme['checkbox_checked_border']};
                background: {theme['checkbox_checked_bg']};
                image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIiIGhlaWdodD0iOSIgdmlld0JveD0iMCAwIDEyIDkiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+PHBhdGggZD0iTTEwLjUgMUwyLjUgOUwwIDEuNSIgc3Ryb2tlPSJ3aGl0ZSIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4=);
            }}
        """
        for cb in [self.shuffle_questions, self.show_explanation]:
            cb.setStyleSheet(checkbox_style)

        # Aggiorna group box
        options_group = self.findChild(QGroupBox)
        if options_group:
            options_group.setStyleSheet(f"""
                QGroupBox {{
                    color: {theme['text_primary']};
                    border: 1px solid {theme['group_border']};
                    border-radius: 8px;
                    margin-top: 12px;
                    padding-top: 12px;
                }}
                QGroupBox::title {{
                    subcontrol-origin: margin;
                    left: 12px;
                    padding: 0 6px;
                }}
            """)


class MainWindow(QMainWindow):
    """Finestra principale dell'applicazione."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Quiz FitoPharma - Esame Abilitazione")
        self.setMinimumSize(900, 700)
        self.resize(1000, 750)

        # Stato applicazione
        self.engine = None
        self.stats_manager = StatisticsManager()
        self.current_settings = {
            'min_score': 20,
            'max_score': 60,
            'num_questions': 20,
            'shuffle_questions': True,
            'show_explanation': True,
            'theme': 'dark'
        }
        self.quiz_start_time = 0
        self.is_training_mode = False

        # Inizializza engine
        self._init_engine()

        # Carica tema salvato
        saved_theme = self.current_settings.get('theme', 'dark')
        ThemeManager.set_theme(saved_theme)

        # Setup UI
        self.setup_ui()

        # Aggiorna schermata iniziale
        self.update_welcome_stats()

    def _init_engine(self):
        """Inizializza il motore del quiz."""
        try:
            questions_file = Path(__file__).parent.parent / "data" / "questions.json"
            self.engine = QuizEngine(str(questions_file))
        except Exception as e:
            QMessageBox.critical(self, "Errore", f"Impossibile caricare le domande:\n{e}")
            sys.exit(1)

    def setup_ui(self):
        """Configura l'interfaccia utente."""
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"""
            QMainWindow {{
                background: {theme['bg_main']};
            }}
        """)

        # Stacked widget per le schermate
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Crea schermate
        self.welcome_screen = WelcomeScreen()
        self.quiz_screen = QuizScreen()
        self.result_screen = ResultScreen()
        self.review_screen = ReviewScreen()
        self.stats_screen = StatsScreen()
        self.settings_screen = SettingsScreen()

        # Aggiunge allo stack
        self.stack.addWidget(self.welcome_screen)
        self.stack.addWidget(self.quiz_screen)
        self.stack.addWidget(self.result_screen)
        self.stack.addWidget(self.review_screen)
        self.stack.addWidget(self.stats_screen)
        self.stack.addWidget(self.settings_screen)

        # Connette segnali
        self._connect_signals()

        # Mostra welcome
        self.stack.setCurrentWidget(self.welcome_screen)

    def refresh_all_themes(self):
        """Aggiorna il tema per tutta l'applicazione."""
        theme = ThemeManager.get_theme()

        # Aggiorna main window
        self.setStyleSheet(f"QMainWindow {{ background: {theme['bg_main']}; }}")

        # Aggiorna tutte le schermate che hanno refresh_theme
        for screen in [self.welcome_screen, self.quiz_screen, self.result_screen,
                       self.review_screen, self.stats_screen, self.settings_screen]:
            if hasattr(screen, 'refresh_theme'):
                screen.refresh_theme()

        # Aggiorna anche le card StatCard nei layout
        # Welcome screen stats
        self.update_welcome_stats()

        # Stats screen - ricarica le statistiche per rigenerare le card
        if hasattr(self.stats_screen, 'update_stats'):
            summary = self.stats_manager.get_stats_summary()
            recent = self.stats_manager.get_recent_records(10)
            self.stats_screen.update_stats(summary, recent)

        # Result screen - se visibile, aggiorna il colore del punteggio
        if hasattr(self.result_screen, 'main_score'):
            # Il colore viene ricalcolato in set_result(), non serve fare nulla qui

            pass

    def _connect_signals(self):
        """Connette i segnali tra componenti."""
        # Welcome screen
        self.welcome_screen.start_quiz_clicked.connect(self.on_start_quiz)
        self.welcome_screen.show_stats_clicked.connect(self.show_stats)
        self.welcome_screen.show_settings_clicked.connect(self.show_settings)
        self.welcome_screen.start_print_clicked.connect(self.on_start_print)

        # Quiz screen
        self.quiz_screen.answer_selected.connect(self.on_answer_selected)
        self.quiz_screen.next_clicked.connect(self.on_next_question)
        self.quiz_screen.prev_clicked.connect(self.on_prev_question)
        self.quiz_screen.quit_clicked.connect(self.on_quit_quiz)

        # Result screen
        self.result_screen.retry_clicked.connect(self.on_retry_quiz)
        self.result_screen.review_clicked.connect(self.show_review)
        self.result_screen.home_clicked.connect(self.show_welcome)

        # Review screen
        self.review_screen.back_clicked.connect(self.show_results)

        # Stats screen
        self.stats_screen.back_clicked.connect(self.show_welcome)
        self.stats_screen.export_clicked.connect(self.export_stats)
        self.stats_screen.clear_clicked.connect(self.clear_stats)

        # Settings screen
        self.settings_screen.back_clicked.connect(self.show_welcome)
        self.settings_screen.settings_changed.connect(self.on_settings_changed)

    def update_welcome_stats(self):
        """Aggiorna le statistiche nella schermata welcome."""
        summary = self.stats_manager.get_stats_summary()
        self.welcome_screen.update_stats(summary)

    def on_start_quiz(self, training_mode: bool = False):
        """Avvia un nuovo quiz."""
        self.is_training_mode = training_mode
        mode = QuizMode.TRAINING if training_mode else QuizMode.EXAM
        self.engine.set_mode(mode)

        # Genera quiz con impostazioni correnti
        self.engine.generate_quiz(
            num_questions=self.current_settings['num_questions'],
            min_score=self.current_settings['min_score'],
            max_score=self.current_settings['max_score']
        )

        self.quiz_start_time = time.time()
        self.show_question()
        self.stack.setCurrentWidget(self.quiz_screen)

    def on_start_print(self):
        """Genera PDF per stampa (modalità stampa)."""
        from PySide6.QtWidgets import QFileDialog, QMessageBox

        # Genera quiz per stampa
        self.engine.set_mode(QuizMode.PRINT)
        questions = self.engine.generate_print_quiz(
            num_questions=self.current_settings['num_questions'],
            min_score=self.current_settings['min_score'],
            max_score=self.current_settings['max_score']
        )

        # Chiede dove salvare
        from datetime import datetime
        default_name = f"quiz_fitosanitari_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Salva PDF Quiz", default_name, "PDF Files (*.pdf)"
        )

        if filepath:
            try:
                from pdf_generator import generate_quiz_pdf
                generate_quiz_pdf(questions, filename=filepath)
                QMessageBox.information(
                    self, "Successo",
                    f"PDF generato con successo!\n\nSalvato in:\n{filepath}"
                )
            except Exception as e:
                QMessageBox.critical(self, "Errore", f"Errore durante la generazione PDF:\n{e}")

    def show_question(self):
        """Mostra la domanda corrente."""
        question = self.engine.get_current_question()
        if question:
            current, total, _ = self.engine.get_progress()
            self.quiz_screen.set_question(question, current, total, self.is_training_mode)

            # Ripristina risposta se già data
            answer_idx = self.engine.user_answers[self.engine.current_question_index]
            if answer_idx != -1:
                self.quiz_screen.set_user_answer(answer_idx)

    def on_answer_selected(self, index: int):
        """Gestisce selezione risposta."""
        self.engine.answer_current_question(index)

    def on_next_question(self):
        """Avanza alla domanda successiva."""
        if self.engine.next_question():
            self.show_question()
        else:
            # Quiz completato
            self.finish_quiz()

    def on_prev_question(self):
        """Torna alla domanda precedente."""
        if self.engine.prev_question():
            self.show_question()

    def on_quit_quiz(self):
        """Esce dal quiz corrente."""
        reply = QMessageBox.question(
            self, "Conferma",
            "Vuoi uscire dal quiz? Il progresso andrà perso.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.show_welcome()

    def finish_quiz(self):
        """Finalizza il quiz e mostra risultati."""
        duration = int(time.time() - self.quiz_start_time)
        result = self.engine.calculate_result()

        # Salva statistica
        record = QuizRecord(
            date=time.strftime("%Y-%m-%dT%H:%M:%S"),
            total_score=result.total_score,
            max_possible_score=result.max_possible_score,
            percentage=result.percentage,
            correct_count=result.correct_count,
            wrong_count=result.wrong_count,
            total_questions=result.total_questions,
            mode='allenamento' if self.is_training_mode else 'esame',
            duration_seconds=duration,
            quiz_score_range=f"{self.current_settings['min_score']}-{self.current_settings['max_score']}"
        )
        self.stats_manager.save_result(record)

        # Mostra risultati
        score_info = self.engine.get_quiz_score_info()
        self.result_screen.set_result(result, f"{score_info['min']}-{score_info['max']}")
        self.stack.setCurrentWidget(self.result_screen)

    def on_retry_quiz(self):
        """Rifà il quiz con stessa modalità."""
        self.on_start_quiz(self.is_training_mode)

    def show_review(self):
        """Mostra la revisione risposte."""
        result = self.engine.calculate_result()
        self.review_screen.set_answers(result.answers)
        self.stack.setCurrentWidget(self.review_screen)

    def show_results(self):
        """Torna alla schermata risultati."""
        self.stack.setCurrentWidget(self.result_screen)

    def show_welcome(self):
        """Torna alla schermata iniziale."""
        self.engine.reset_quiz()
        self.update_welcome_stats()
        self.stack.setCurrentWidget(self.welcome_screen)

    def show_stats(self):
        """Mostra schermata statistiche."""
        summary = self.stats_manager.get_stats_summary()
        recent = self.stats_manager.get_recent_records(10)
        self.stats_screen.update_stats(summary, recent)
        self.stack.setCurrentWidget(self.stats_screen)

    def show_settings(self):
        """Mostra schermata impostazioni."""
        self.settings_screen.load_settings(self.current_settings)
        self.stack.setCurrentWidget(self.settings_screen)

    def on_settings_changed(self, settings: dict):
        """Gestisce cambio impostazioni."""
        # Verifica se il tema è cambiato
        old_theme = self.current_settings.get('theme', 'dark')
        new_theme = settings.get('theme', 'dark')

        self.current_settings = settings

        # Se il tema è cambiato, aggiorna tutte le schermate
        if old_theme != new_theme:
            self.refresh_all_themes()

    def export_stats(self):
        """Esporta statistiche in CSV."""
        from PySide6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getSaveFileName(
            self, "Esporta statistiche", "quiz_stats.csv", "CSV Files (*.csv)"
        )
        if path:
            try:
                self.stats_manager.export_to_csv(path)
                QMessageBox.information(self, "Successo", f"Statistiche esportate in:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Errore", f"Errore durante l'esportazione:\n{e}")

    def clear_stats(self):
        """Cancella tutte le statistiche."""
        reply = QMessageBox.question(
            self, "Conferma",
            "Sei sicuro di voler cancellare tutta la cronologia?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.stats_manager.clear_history()
            self.update_welcome_stats()
            self.show_stats()  # Refresh