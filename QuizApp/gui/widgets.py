#!/usr/bin/env python3
"""
Widget personalizzati per l'interfaccia grafica.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QProgressBar, QFrame, QRadioButton, QButtonGroup,
    QScrollArea, QSizePolicy, QSpacerItem
)
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, QRect
from PySide6.QtGui import QFont, QColor, QPalette


class ModernButton(QPushButton):
    """Pulsante moderno con stile personalizzato."""

    def __init__(self, text: str, primary: bool = True, parent=None):
        super().__init__(text, parent)
        self.primary = primary
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(44)
        self.setFont(QFont("Segoe UI", 11, QFont.Medium))
        self._update_style()

    def _update_style(self):
        if self.primary:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #2E86AB, stop:1 #A23B72);
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 12px 24px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #3A9BDC, stop:1 #B84A8A);
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #1E6B8E, stop:1 #8A2E5E);
                }
                QPushButton:disabled {
                    background: #555555;
                    color: #888888;
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    color: #2E86AB;
                    border: 2px solid #2E86AB;
                    border-radius: 8px;
                    padding: 10px 22px;
                }
                QPushButton:hover {
                    background: rgba(46, 134, 171, 0.1);
                }
                QPushButton:pressed {
                    background: rgba(46, 134, 171, 0.2);
                }
                QPushButton:disabled {
                    border-color: #555555;
                    color: #555555;
                }
            """)


class OptionButton(QRadioButton):
    """Pulsante opzione per le risposte."""

    def __init__(self, letter: str, text: str, index: int, parent=None):
        super().__init__(parent)
        self.letter = letter
        self.option_index = index
        self.setText(f"{letter})  {text}")
        self.setFont(QFont("Segoe UI", 11))
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("""
            QRadioButton {
                spacing: 12px;
                padding: 16px;
                background: #2D2D3A;
                border: 2px solid #3D3D4A;
                border-radius: 10px;
                color: #E0E0E0;
            }
            QRadioButton:hover {
                border-color: #2E86AB;
                background: #353545;
            }
            QRadioButton:checked {
                border-color: #2E86AB;
                background: rgba(46, 134, 171, 0.15);
                color: #FFFFFF;
            }
            QRadioButton::indicator {
                width: 22px;
                height: 22px;
                border-radius: 11px;
                border: 2px solid #555;
                background: #2D2D3A;
            }
            QRadioButton::indicator:checked {
                border: 2px solid #2E86AB;
                background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                    fx:0.5, fy:0.5, stop:0 #2E86AB, stop:0.4 #2E86AB, stop:0.5 #2D2D3A, stop:1 #2D2D3A);
            }
            QRadioButton::indicator:hover {
                border-color: #2E86AB;
            }
        """)


class ProgressWidget(QWidget):
    """Widget barra di avanzamento con info."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # Info label
        self.info_label = QLabel("Domanda 1 di 20")
        self.info_label.setFont(QFont("Segoe UI", 10))
        self.info_label.setStyleSheet("color: #AAAAAA;")
        self.info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.info_label)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background: #2D2D3A;
                border: none;
                border-radius: 4px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2E86AB, stop:1 #A23B72);
                border-radius: 4px;
            }
        """)
        layout.addWidget(self.progress_bar)

    def update_progress(self, current: int, total: int):
        """Aggiorna la barra di avanzamento."""
        self.info_label.setText(f"Domanda {current} di {total}")
        percentage = int((current / total) * 100) if total > 0 else 0
        self.progress_bar.setValue(percentage)


class QuestionCard(QFrame):
    """Card per visualizzare una domanda nella revisione."""

    def __init__(self, question_data: dict, parent=None):
        super().__init__(parent)
        self.question_data = question_data
        self.setFrameStyle(QFrame.StyledPanel)
        self.setStyleSheet("""
            QFrame {
                background: #252530;
                border: 1px solid #3D3D4A;
                border-radius: 12px;
            }
        """)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Header con numero e risultato
        header = QHBoxLayout()
        q_num = QLabel(f"Domanda {self.question_data['question_num']}")
        q_num.setFont(QFont("Segoe UI", 12, QFont.Bold))
        q_num.setStyleSheet("color: #FFFFFF;")
        header.addWidget(q_num)

        header.addStretch()

        if self.question_data['is_correct']:
            result_label = QLabel("✓ CORRETTA")
            result_label.setStyleSheet("color: #4CAF50; font-weight: bold; font-size: 12px;")
        else:
            result_label = QLabel("✗ ERRATA")
            result_label.setStyleSheet("color: #F44336; font-weight: bold; font-size: 12px;")
        header.addWidget(result_label)

        layout.addLayout(header)

        # Testo domanda
        q_text = QLabel(self.question_data['question_text'])
        q_text.setFont(QFont("Segoe UI", 11))
        q_text.setStyleSheet("color: #E0E0E0;")
        q_text.setWordWrap(True)
        layout.addWidget(q_text)

        # Risposte
        options_layout = QVBoxLayout()
        options_layout.setSpacing(8)

        for i in range(3):
            is_user = (i == self.question_data['user_answer_index'])
            is_correct = (i == self.question_data['correct_answer_index'])

            # Determina il testo dell'opzione
            if i == self.question_data['correct_answer_index']:
                opt_text = self.question_data['correct_answer_text']
                opt_letter = self.question_data['correct_answer_letter']
            elif i == self.question_data['user_answer_index']:
                opt_text = self.question_data['user_answer_text']
                opt_letter = self.question_data['user_answer_letter']
            else:
                # L'altra opzione - ricaviamo dalla domanda originale se disponibile
                opt_text = ""
                opt_letter = chr(65 + i)

            opt_label = QLabel(f"{opt_letter})  {opt_text}")
            opt_label.setFont(QFont("Segoe UI", 10))
            opt_label.setWordWrap(True)

            if is_correct and is_user:
                # Corretta e selezionata dall'utente
                opt_label.setStyleSheet("color: #4CAF50; background: rgba(76, 175, 80, 0.1); padding: 10px; border-radius: 6px; border: 1px solid #4CAF50;")
            elif is_correct:
                # Corretta ma non selezionata
                opt_label.setStyleSheet("color: #4CAF50; background: rgba(76, 175, 80, 0.1); padding: 10px; border-radius: 6px;")
            elif is_user:
                # Selezionata ma errata
                opt_label.setStyleSheet("color: #F44336; background: rgba(244, 67, 54, 0.1); padding: 10px; border-radius: 6px; border: 1px solid #F44336;")
            else:
                # Non selezionata
                opt_label.setStyleSheet("color: #AAAAAA; padding: 10px;")

            options_layout.addWidget(opt_label)

        layout.addLayout(options_layout)

        # Punti
        points_text = f"Punti: {self.question_data['earned']}/{self.question_data['points']}"
        points_label = QLabel(points_text)
        points_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        if self.question_data['is_correct']:
            points_label.setStyleSheet("color: #4CAF50;")
        else:
            points_label.setStyleSheet("color: #F44336;")
        layout.addWidget(points_label)


class StatCard(QFrame):
    """Card per visualizzare una statistica."""

    def __init__(self, title: str, value: str, subtitle: str = "", color: str = "#2E86AB", parent=None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.StyledPanel)
        self.setFixedHeight(110)
        self.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2D2D3A, stop:1 #252530);
                border: 1px solid #3D3D4A;
                border-radius: 12px;
                border-left: 4px solid {color};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        # Titolo
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 9))
        title_label.setStyleSheet("color: #AAAAAA;")
        layout.addWidget(title_label)

        # Valore
        value_label = QLabel(value)
        value_label.setFont(QFont("Segoe UI", 24, QFont.Bold))
        value_label.setStyleSheet(f"color: {color};")
        layout.addWidget(value_label)

        # Sottotitolo
        if subtitle:
            sub_label = QLabel(subtitle)
            sub_label.setFont(QFont("Segoe UI", 8))
            sub_label.setStyleSheet("color: #888888;")
            layout.addWidget(sub_label)

        layout.addStretch()


# Temi disponibili
THEMES = {
    "dark": {
        "name": "Scuro",
        "bg_main": "#1E1E28",
        "bg_card": "#252530",
        "bg_input": "#2D2D3A",
        "bg_hover": "#353545",
        "border": "#3D3D4A",
        "border_focus": "#2E86AB",
        "text_primary": "#FFFFFF",
        "text_secondary": "#E0E0E0",
        "text_muted": "#AAAAAA",
        "text_disabled": "#888888",
        "accent": "#2E86AB",
        "accent_hover": "#3A9BDC",
        "accent_pressed": "#1E6B8E",
        "success": "#4CAF50",
        "warning": "#FF9800",
        "error": "#F44336",
        "radio_bg": "#2D2D3A",
        "radio_border": "#3D3D4A",
        "radio_checked": "#2E86AB",
        "scroll_bg": "#2D2D3A",
        "scroll_handle": "#555",
        "button_primary_grad": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2E86AB, stop:1 #A23B72)",
        "button_primary_hover": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3A9BDC, stop:1 #B84A8A)",
        "button_primary_pressed": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1E6B8E, stop:1 #8A2E5E)",
        "button_secondary_bg": "transparent",
        "button_secondary_color": "#2E86AB",
        "button_secondary_border": "#2E86AB",
        "button_secondary_hover": "rgba(46, 134, 171, 0.1)",
        "button_secondary_pressed": "rgba(46, 134, 171, 0.2)",
        "score_card_grad": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #2D2D3A, stop:1 #252530)",
        "stat_card_grad": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2D2D3A, stop:1 #252530)",
        "feedback_correct_bg": "rgba(76, 175, 80, 0.1)",
        "feedback_correct_border": "#4CAF50",
        "feedback_error_bg": "rgba(244, 67, 54, 0.1)",
        "feedback_error_border": "#F44336",
        "option_correct_bg": "rgba(76, 175, 80, 0.1)",
        "option_correct_border": "#4CAF50",
        "option_error_bg": "rgba(244, 67, 54, 0.1)",
        "option_error_border": "#F44336",
        "option_default_color": "#AAAAAA",
        "checkbox_indicator_bg": "#2D2D3A",
        "checkbox_indicator_border": "#555",
        "checkbox_checked_bg": "#2E86AB",
        "checkbox_checked_border": "#2E86AB",
        "group_border": "#3D3D4A",
        "progress_bg": "#2D2D3A",
        "progress_chunk": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2E86AB, stop:1 #A23B72)",
    },
    "light": {
        "name": "Chiaro",
        "bg_main": "#FFFFFF",
        "bg_card": "#F5F5F5",
        "bg_input": "#FFFFFF",
        "bg_hover": "#EEEEEE",
        "border": "#DDDDDD",
        "border_focus": "#2E86AB",
        "text_primary": "#000000",
        "text_secondary": "#333333",
        "text_muted": "#666666",
        "text_disabled": "#999999",
        "accent": "#2E86AB",
        "accent_hover": "#3A9BDC",
        "accent_pressed": "#1E6B8E",
        "success": "#388E3C",
        "warning": "#F57C00",
        "error": "#D32F2F",
        "radio_bg": "#FFFFFF",
        "radio_border": "#DDDDDD",
        "radio_checked": "#2E86AB",
        "scroll_bg": "#F5F5F5",
        "scroll_handle": "#BBBBBB",
        "button_primary_grad": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2E86AB, stop:1 #A23B72)",
        "button_primary_hover": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3A9BDC, stop:1 #B84A8A)",
        "button_primary_pressed": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1E6B8E, stop:1 #8A2E5E)",
        "button_secondary_bg": "transparent",
        "button_secondary_color": "#2E86AB",
        "button_secondary_border": "#2E86AB",
        "button_secondary_hover": "rgba(46, 134, 171, 0.1)",
        "button_secondary_pressed": "rgba(46, 134, 171, 0.2)",
        "score_card_grad": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #F5F5F5, stop:1 #EEEEEE)",
        "stat_card_grad": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #F5F5F5, stop:1 #EEEEEE)",
        "feedback_correct_bg": "rgba(76, 175, 80, 0.1)",
        "feedback_correct_border": "#388E3C",
        "feedback_error_bg": "rgba(244, 67, 54, 0.1)",
        "feedback_error_border": "#D32F2F",
        "option_correct_bg": "rgba(76, 175, 80, 0.1)",
        "option_correct_border": "#388E3C",
        "option_error_bg": "rgba(244, 67, 54, 0.1)",
        "option_error_border": "#D32F2F",
        "option_default_color": "#999999",
        "checkbox_indicator_bg": "#FFFFFF",
        "checkbox_indicator_border": "#BBBBBB",
        "checkbox_checked_bg": "#2E86AB",
        "checkbox_checked_border": "#2E86AB",
        "group_border": "#DDDDDD",
        "progress_bg": "#EEEEEE",
        "progress_chunk": "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2E86AB, stop:1 #A23B72)",
    }
}


class ThemeManager:
    """Gestore dei temi per l'applicazione."""

    _instance = None
    _current_theme = "dark"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def get_theme(cls) -> dict:
        return THEMES[cls._current_theme]

    @classmethod
    def set_theme(cls, theme_name: str):
        if theme_name in THEMES:
            cls._current_theme = theme_name

    @classmethod
    def get_current_theme_name(cls) -> str:
        return cls._current_theme

    @classmethod
    def toggle_theme(cls):
        cls._current_theme = "light" if cls._current_theme == "dark" else "dark"
        return cls._current_theme


class ModernButton(QPushButton):
    """Pulsante moderno con stile personalizzato."""

    def __init__(self, text: str, primary: bool = True, parent=None):
        super().__init__(text, parent)
        self.primary = primary
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(44)
        self.setFont(QFont("Segoe UI", 11, QFont.Medium))
        self._update_style()

    def _update_style(self):
        theme = ThemeManager.get_theme()
        if self.primary:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: {theme['button_primary_grad']};
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 12px 24px;
                }}
                QPushButton:hover {{
                    background: {theme['button_primary_hover']};
                }}
                QPushButton:pressed {{
                    background: {theme['button_primary_pressed']};
                }}
                QPushButton:disabled {{
                    background: {theme['text_disabled']};
                    color: {theme['text_muted']};
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background: {theme['button_secondary_bg']};
                    color: {theme['button_secondary_color']};
                    border: 2px solid {theme['button_secondary_border']};
                    border-radius: 8px;
                    padding: 10px 22px;
                }}
                QPushButton:hover {{
                    background: {theme['button_secondary_hover']};
                }}
                QPushButton:pressed {{
                    background: {theme['button_secondary_pressed']};
                }}
                QPushButton:disabled {{
                    border-color: {theme['text_disabled']};
                    color: {theme['text_disabled']};
                }}
            """)


class OptionButton(QRadioButton):
    """Pulsante opzione per le risposte."""

    def __init__(self, letter: str, text: str, index: int, parent=None):
        super().__init__(parent)
        self.letter = letter
        self.option_index = index
        self.setText(f"{letter})  {text}")
        self.setFont(QFont("Segoe UI", 11))
        self.setCursor(Qt.PointingHandCursor)
        self._update_style()

    def _update_style(self):
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"""
            QRadioButton {{
                spacing: 12px;
                padding: 16px;
                background: {theme['radio_bg']};
                border: 2px solid {theme['radio_border']};
                border-radius: 10px;
                color: {theme['text_secondary']};
            }}
            QRadioButton:hover {{
                border-color: {theme['accent']};
                background: {theme['bg_hover']};
            }}
            QRadioButton:checked {{
                border-color: {theme['accent']};
                background: rgba(46, 134, 171, 0.15);
                color: {theme['text_primary']};
            }}
            QRadioButton::indicator {{
                width: 22px;
                height: 22px;
                border-radius: 11px;
                border: 2px solid {theme['radio_border']};
                background: {theme['radio_bg']};
            }}
            QRadioButton::indicator:checked {{
                border: 2px solid {theme['accent']};
                background: qradialgradient(cx:0.5, cy:0.5, radius:0.5,
                    fx:0.5, fy:0.5, stop:0 {theme['accent']}, stop:0.4 {theme['accent']}, stop:0.5 {theme['radio_bg']}, stop:1 {theme['radio_bg']});
            }}
            QRadioButton::indicator:hover {{
                border-color: {theme['accent']};
            }}
        """)


class ProgressWidget(QWidget):
    """Widget barra di avanzamento con info."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # Info label
        self.info_label = QLabel("Domanda 1 di 20")
        self.info_label.setFont(QFont("Segoe UI", 10))
        self.info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.info_label)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(8)
        self._update_style()
        layout.addWidget(self.progress_bar)

    def _update_style(self):
        theme = ThemeManager.get_theme()
        self.info_label.setStyleSheet(f"color: {theme['text_muted']};")
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                background: {theme['progress_bg']};
                border: none;
                border-radius: 4px;
            }}
            QProgressBar::chunk {{
                background: {theme['progress_chunk']};
                border-radius: 4px;
            }}
        """)

    def update_progress(self, current: int, total: int):
        """Aggiorna la barra di avanzamento."""
        self.info_label.setText(f"Domanda {current} di {total}")
        percentage = int((current / total) * 100) if total > 0 else 0
        self.progress_bar.setValue(percentage)

    def refresh_theme(self):
        self._update_style()


class QuestionCard(QFrame):
    """Card per visualizzare una domanda nella revisione."""

    def __init__(self, question_data: dict, parent=None):
        super().__init__(parent)
        self.question_data = question_data
        self.setFrameStyle(QFrame.StyledPanel)
        self._update_style()
        self.setup_ui()

    def _update_style(self):
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"""
            QFrame {{
                background: {theme['bg_card']};
                border: 1px solid {theme['border']};
                border-radius: 12px;
            }}
        """)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Header con numero e risultato
        header = QHBoxLayout()
        q_num = QLabel(f"Domanda {self.question_data['question_num']}")
        q_num.setFont(QFont("Segoe UI", 12, QFont.Bold))
        theme = ThemeManager.get_theme()
        q_num.setStyleSheet(f"color: {theme['text_primary']};")
        header.addWidget(q_num)

        header.addStretch()

        if self.question_data['is_correct']:
            result_label = QLabel("✓ CORRETTA")
            result_label.setStyleSheet(f"color: {theme['success']}; font-weight: bold; font-size: 12px;")
        else:
            result_label = QLabel("✗ ERRATA")
            result_label.setStyleSheet(f"color: {theme['error']}; font-weight: bold; font-size: 12px;")
        header.addWidget(result_label)

        layout.addLayout(header)

        # Testo domanda
        q_text = QLabel(self.question_data['question_text'])
        q_text.setFont(QFont("Segoe UI", 11))
        theme = ThemeManager.get_theme()
        q_text.setStyleSheet(f"color: {theme['text_secondary']};")
        q_text.setWordWrap(True)
        layout.addWidget(q_text)

        # Risposte
        options_layout = QVBoxLayout()
        options_layout.setSpacing(8)

        for i in range(3):
            is_user = (i == self.question_data['user_answer_index'])
            is_correct = (i == self.question_data['correct_answer_index'])

            # Determina il testo dell'opzione
            if i == self.question_data['correct_answer_index']:
                opt_text = self.question_data['correct_answer_text']
                opt_letter = self.question_data['correct_answer_letter']
            elif i == self.question_data['user_answer_index']:
                opt_text = self.question_data['user_answer_text']
                opt_letter = self.question_data['user_answer_letter']
            else:
                opt_text = ""
                opt_letter = chr(65 + i)

            opt_label = QLabel(f"{opt_letter})  {opt_text}")
            opt_label.setFont(QFont("Segoe UI", 10))
            opt_label.setWordWrap(True)

            theme = ThemeManager.get_theme()
            if is_correct and is_user:
                opt_label.setStyleSheet(f"color: {theme['success']}; background: {theme['option_correct_bg']}; padding: 10px; border-radius: 6px; border: 1px solid {theme['option_correct_border']};")
            elif is_correct:
                opt_label.setStyleSheet(f"color: {theme['success']}; background: {theme['option_correct_bg']}; padding: 10px; border-radius: 6px;")
            elif is_user:
                opt_label.setStyleSheet(f"color: {theme['error']}; background: {theme['option_error_bg']}; padding: 10px; border-radius: 6px; border: 1px solid {theme['option_error_border']};")
            else:
                opt_label.setStyleSheet(f"color: {theme['option_default_color']}; padding: 10px;")

            options_layout.addWidget(opt_label)

        layout.addLayout(options_layout)

        # Punti
        points_text = f"Punti: {self.question_data['earned']}/{self.question_data['points']}"
        points_label = QLabel(points_text)
        points_label.setFont(QFont("Segoe UI", 10, QFont.Bold))
        theme = ThemeManager.get_theme()
        if self.question_data['is_correct']:
            points_label.setStyleSheet(f"color: {theme['success']};")
        else:
            points_label.setStyleSheet(f"color: {theme['error']};")
        layout.addWidget(points_label)

    def refresh_theme(self):
        self._update_style()
        # Ricrea UI per applicare nuovi colori
        # Per semplicità, ricreiamo i label
        self.setup_ui()


class StatCard(QFrame):
    """Card per visualizzare una statistica."""

    def __init__(self, title: str, value: str, subtitle: str = "", color: str = "#2E86AB", parent=None):
        super().__init__(parent)
        self.title = title
        self.value = value
        self.subtitle = subtitle
        self.color = color
        self.setFrameStyle(QFrame.StyledPanel)
        self.setFixedHeight(110)
        self._update_style()
        self.setup_ui()

    def _update_style(self):
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"""
            QFrame {{
                background: {theme['stat_card_grad']};
                border: 1px solid {theme['border']};
                border-radius: 12px;
                border-left: 4px solid {self.color};
            }}
        """)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        theme = ThemeManager.get_theme()

        # Titolo
        title_label = QLabel(self.title)
        title_label.setFont(QFont("Segoe UI", 9))
        title_label.setStyleSheet(f"color: {theme['text_muted']};")
        layout.addWidget(title_label)

        # Valore
        value_label = QLabel(self.value)
        value_label.setFont(QFont("Segoe UI", 24, QFont.Bold))
        value_label.setStyleSheet(f"color: {self.color};")
        layout.addWidget(value_label)

        # Sottotitolo
        if self.subtitle:
            sub_label = QLabel(self.subtitle)
            sub_label.setFont(QFont("Segoe UI", 8))
            sub_label.setStyleSheet(f"color: {theme['text_disabled']};")
            layout.addWidget(sub_label)

        layout.addStretch()

    def refresh_theme(self):
        self._update_style()
        self.setup_ui()


class SettingsDialog(QWidget):
    """Dialog per le impostazioni del quiz."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Impostazioni Quiz")
        self.setFixedSize(400, 350)
        self._update_style()
        self.setup_ui()

    def _update_style(self):
        theme = ThemeManager.get_theme()
        self.setStyleSheet(f"""
            QWidget {{
                background: {theme['bg_main']};
                color: {theme['text_secondary']};
            }}
        """)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # Titolo
        title = QLabel("Impostazioni Quiz")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        theme = ThemeManager.get_theme()
        title.setStyleSheet(f"color: {theme['text_primary']};")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Range punteggio
        from PySide6.QtWidgets import QSpinBox, QFormLayout

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignRight)
        form.setFormAlignment(Qt.AlignCenter)
        form.setSpacing(16)

        self.min_spin = QSpinBox()
        self.min_spin.setRange(20, 50)
        self.min_spin.setValue(20)
        self.min_spin.setStyleSheet(self._spinbox_style())
        form.addRow("Punteggio minimo:", self.min_spin)

        self.max_spin = QSpinBox()
        self.max_spin.setRange(30, 60)
        self.max_spin.setValue(60)
        self.max_spin.setStyleSheet(self._spinbox_style())
        form.addRow("Punteggio massimo:", self.max_spin)

        self.questions_spin = QSpinBox()
        self.questions_spin.setRange(10, 50)
        self.questions_spin.setValue(20)
        self.questions_spin.setStyleSheet(self._spinbox_style())
        form.addRow("Numero domande:", self.questions_spin)

        layout.addLayout(form)

        layout.addStretch()

        # Pulsanti
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.cancel_btn = ModernButton("Annulla", primary=False)
        self.cancel_btn.clicked.connect(self.close)
        btn_layout.addWidget(self.cancel_btn)

        self.ok_btn = ModernButton("Salva", primary=True)
        btn_layout.addWidget(self.ok_btn)

        layout.addLayout(btn_layout)

    def _spinbox_style(self):
        theme = ThemeManager.get_theme()
        return f"""
            QSpinBox {{
                background: {theme['bg_input']};
                border: 2px solid {theme['border']};
                border-radius: 6px;
                padding: 8px 12px;
                color: {theme['text_primary']};
                font-size: 12px;
                min-width: 80px;
            }}
            QSpinBox:focus {{
                border-color: {theme['border_focus']};
            }}
            QSpinBox::up-button, QSpinBox::down-button {{
                background: transparent;
                border: none;
                width: 20px;
            }}
        """

    def get_settings(self) -> dict:
        return {
            'min_score': self.min_spin.value(),
            'max_score': self.max_spin.value(),
            'num_questions': self.questions_spin.value()
        }

    def refresh_theme(self):
        self._update_style()
        # Aggiorna spinbox
        for spin in [self.min_spin, self.max_spin, self.questions_spin]:
            spin.setStyleSheet(self._spinbox_style())