#!/usr/bin/env python3
"""
Generatore PDF per quiz su carta - Modalità Stampa.
Genera un PDF di 5 pagine: 4 pagine con 5 domande ciascuna + 1 pagina con soluzioni.
"""

import os
from pathlib import Path
from typing import List
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor, black, white, grey
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Frame, PageTemplate
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from quiz_engine import Question


class PDFQuizGenerator:
    """Genera PDF per quiz cartaceo con domande e soluzioni."""

    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        # Colori per STAMPA (testo scuro su sfondo chiaro)
        self.page_bg = HexColor("#ffffff")
        self.card_bg = HexColor("#f5f5f5")
        self.accent = HexColor("#2E86AB")
        self.text_primary = HexColor("#000000")
        self.text_secondary = HexColor("#333333")
        self.text_muted = HexColor("#666666")
        self.border_color = HexColor("#dddddd")
        self.correct_green = HexColor("#388E3C")
        self.wrong_red = HexColor("#D32F2F")

        # Stili
        self._setup_styles()

    def _setup_styles(self):
        """Configura gli stili per il PDF."""
        self.styles = getSampleStyleSheet()

        # Titolo principale
        self.styles.add(ParagraphStyle(
            name='QuizTitle',
            fontName='Helvetica-Bold',
            fontSize=24,
            textColor=self.text_primary,
            alignment=TA_CENTER,
            spaceAfter=6,
            leading=30
        ))

        # Sottotitolo
        self.styles.add(ParagraphStyle(
            name='QuizSubtitle',
            fontName='Helvetica',
            fontSize=12,
            textColor=self.text_secondary,
            alignment=TA_CENTER,
            spaceAfter=20,
            leading=16
        ))

        # Testo domanda
        self.styles.add(ParagraphStyle(
            name='QuestionText',
            fontName='Helvetica',
            fontSize=11,
            textColor=self.text_primary,
            alignment=TA_JUSTIFY,
            spaceAfter=6,
            leading=15,
            leftIndent=10,
            rightIndent=10
        ))

        # Testo opzione
        self.styles.add(ParagraphStyle(
            name='OptionText',
            fontName='Helvetica',
            fontSize=10,
            textColor=self.text_secondary,
            alignment=TA_LEFT,
            spaceAfter=2,
            leading=14,
            leftIndent=25,
            rightIndent=10
        ))

        # Numero domanda
        self.styles.add(ParagraphStyle(
            name='QuestionNumber',
            fontName='Helvetica-Bold',
            fontSize=12,
            textColor=self.accent,
            alignment=TA_LEFT,
            spaceAfter=4,
            leading=16,
            leftIndent=10
        ))

        # Punteggio
        self.styles.add(ParagraphStyle(
            name='ScoreText',
            fontName='Helvetica-Oblique',
            fontSize=9,
            textColor=self.text_secondary,
            alignment=TA_RIGHT,
            spaceAfter=8,
            leading=12,
            rightIndent=10
        ))

        # Soluzione
        self.styles.add(ParagraphStyle(
            name='SolutionText',
            fontName='Helvetica-Bold',
            fontSize=11,
            textColor=self.correct_green,
            alignment=TA_LEFT,
            spaceAfter=4,
            leading=15,
            leftIndent=10
        ))

        # Footer
        self.styles.add(ParagraphStyle(
            name='FooterText',
            fontName='Helvetica',
            fontSize=8,
            textColor=HexColor("#666666"),
            alignment=TA_CENTER,
            spaceAfter=4,
            leading=10
        ))

    def generate_quiz_pdf(self, questions: List[Question], filename: str = None) -> str:
        """
        Genera il PDF del quiz.

        Args:
            questions: Lista di 20 domande
            filename: Nome file opzionale (default: quiz_YYYYMMDD_HHMMSS.pdf)

        Returns:
            Percorso del file PDF generato
        """
        if filename is None:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"quiz_fitosanitari_{timestamp}.pdf"

        filepath = self.output_dir / filename

        # Crea documento
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=A4,
            rightMargin=20*mm,
            leftMargin=20*mm,
            topMargin=20*mm,
            bottomMargin=20*mm,
        )

        # Elementi del documento
        story = []

        # --- PAGINA 1: COPERTINA ---
        story.append(Spacer(1, 60*mm))
        story.append(Paragraph("Quiz FitoPharma", self.styles['QuizTitle']))
        story.append(Spacer(1, 8*mm))
        story.append(Paragraph("Esame Abilitazione Prodotti Fitosanitari", self.styles['QuizSubtitle']))
        story.append(Spacer(1, 30*mm))

        # Info quiz
        total_score = sum(q.punteggio for q in questions)
        info_data = [
            ["Numero domande:", str(len(questions))],
            ["Punteggio massimo:", str(total_score)],
            ["Modalità:", "Simulazione Esame (20 domande)"],
        ]
        info_table = Table(info_data, colWidths=[60*mm, 80*mm])
        info_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (0, -1), self.text_secondary),
            ('TEXTCOLOR', (1, 0), (1, -1), self.text_primary),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LINEBELOW', (0, 0), (-1, -2), 0.5, self.border_color),
        ]))
        story.append(info_table)

        story.append(Spacer(1, 40*mm))
        story.append(Paragraph("Istruzioni:", self.styles['QuestionNumber']))
        story.append(Spacer(1, 4*mm))
        instructions = [
            "• Leggi attentamente ogni domanda prima di rispondere",
            "• Per ogni domanda, una sola risposta è corretta (A, B o C)",
            "• Assegna il punteggio indicato solo se la risposta è esatta",
            "• Tempo suggerito: 45-60 minuti",
            "• Le soluzioni si trovano nell'ultima pagina",
        ]
        for inst in instructions:
            story.append(Paragraph(inst, ParagraphStyle(
                'Instr', parent=self.styles['QuestionText'],
                fontSize=10, leftIndent=20, spaceAfter=3
            )))

        story.append(PageBreak())

        # --- PAGINE 2-5: DOMANDE (5 per pagina) ---
        questions_per_page = 5
        for page_idx in range(4):  # 4 pagine
            start_idx = page_idx * questions_per_page
            end_idx = min(start_idx + questions_per_page, len(questions))
            page_questions = questions[start_idx:end_idx]

            # Header pagina
            story.append(Paragraph(f"Pagina {page_idx + 1} di 4 - Domande {start_idx + 1}-{end_idx}",
                                 self.styles['QuizSubtitle']))
            story.append(Spacer(1, 6*mm))

            # Domande
            for q_idx, question in enumerate(page_questions):
                story.extend(self._build_question_block(question, start_idx + q_idx + 1))

            if page_idx < 3:  # Non dopo l'ultima pagina di domande
                story.append(PageBreak())

        # --- PAGINA 6: SOLUZIONI ---
        story.append(PageBreak())
        story.append(Paragraph("SOLUZIONI", self.styles['QuizTitle']))
        story.append(Spacer(1, 6*mm))
        story.append(Paragraph(f"Quiz da 20 domande - Punteggio massimo: {total_score}",
                             self.styles['QuizSubtitle']))
        story.append(Spacer(1, 8*mm))

        # Tabella soluzioni
        solution_data = [["N.", "Risposta", "Punti"]]
        for i, question in enumerate(questions):
            correct_letter = question.risposta
            solution_data.append([
                str(i + 1),
                f"{correct_letter}) {question.get_option_text(question.correct_index)}",
                str(question.punteggio)
            ])

        solution_table = Table(solution_data, colWidths=[15*mm, 130*mm, 20*mm])
        solution_table.setStyle(TableStyle([
            # Header
            ('BACKGROUND', (0, 0), (-1, 0), self.accent),
            ('TEXTCOLOR', (0, 0), (-1, 0), self.page_bg),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            # Body
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('TEXTCOLOR', (0, 1), (-1, -1), self.text_primary),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),
            ('ALIGN', (2, 1), (2, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            # Righe alternate
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [self.card_bg, HexColor("#eeeeee")]),
            # Griglia
            ('GRID', (0, 0), (-1, -1), 0.5, self.border_color),
            ('LINEBELOW', (0, 0), (-1, 0), 1.5, self.accent),
        ]))
        story.append(solution_table)

        story.append(Spacer(1, 15*mm))

        # Legenda punteggi
        story.append(Paragraph("Legenda Punteggi:", self.styles['QuestionNumber']))
        story.append(Spacer(1, 3*mm))
        legend_data = [
            ["Risposta corretta:", "Punti indicati nella colonna 'Punti'"],
            ["Risposta errata:", "0 punti"],
            ["Risposta non data:", "0 punti"],
            ["Totale:", f"Somma punti risposte corrette (max {total_score})"],
        ]
        legend_table = Table(legend_data, colWidths=[50*mm, 115*mm])
        legend_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('TEXTCOLOR', (0, 0), (0, -1), self.text_secondary),
            ('TEXTCOLOR', (1, 0), (1, -1), self.text_primary),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(legend_table)

        story.append(Spacer(1, 20*mm))
        from datetime import datetime
        story.append(Paragraph(
            f"Generato il {datetime.now().strftime('%d/%m/%Y alle %H:%M')} - Quiz FitoPharma v1.1.0",
            self.styles['FooterText']
        ))

        # Build PDF
        doc.build(story)

        return str(filepath)

    def _build_question_block(self, question: Question, number: int) -> List:
        """Costruisce il blocco per una singola domanda."""
        elements = []

        # Numero domanda e punteggio
        q_header = Table(
            [[Paragraph(f"Domanda {number}", self.styles['QuestionNumber']),
              Paragraph(f"[{question.punteggio} punto{'i' if question.punteggio > 1 else ''}]", self.styles['ScoreText'])]],
            colWidths=[130*mm, 35*mm]
        )
        q_header.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        elements.append(q_header)

        # Testo domanda
        elements.append(Paragraph(question.testo, self.styles['QuestionText']))

        # Opzioni
        for opt_idx, (letter, text) in enumerate(question.options):
            opt_text = f"{letter}) {text}"
            elements.append(Paragraph(opt_text, self.styles['OptionText']))

        elements.append(Spacer(1, 6*mm))

        return elements


def generate_quiz_pdf(questions: List[Question], output_dir: str = "output", filename: str = None) -> str:
    """
    Funzione di utilità per generare PDF quiz.

    Args:
        questions: Lista di 20 domande
        output_dir: Directory di output
        filename: Nome file opzionale

    Returns:
        Percorso del file PDF generato
    """
    generator = PDFQuizGenerator(output_dir)
    return generator.generate_quiz_pdf(questions, filename)


if __name__ == "__main__":
    # Test standalone
    from quiz_engine import QuizEngine
    engine = QuizEngine("data/questions.json")
    questions = engine.generate_quiz(num_questions=20, min_score=20, max_score=60)
    pdf_path = generate_quiz_pdf(questions)
    print(f"PDF generato: {pdf_path}")