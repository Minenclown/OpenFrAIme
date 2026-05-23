#!/usr/bin/env python3
"""Generate professional PDF from Dream Memory Analysis"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas

DARK_BLUE = HexColor('#1a365d')
MID_BLUE = HexColor('#2c5282')
LIGHT_BLUE = HexColor('#e2e8f0')
GRAY = HexColor('#4a5568')
LIGHT_GRAY = HexColor('#f7fafc')
OUTPUT_PATH = '${OPENFRAIME_DATA_HOME}/workspace/Dream_Memory_Analysis.pdf'

def create_styles():
    styles = getSampleStyleSheet()
    
    styles.add(ParagraphStyle(name='CoverTitle', parent=styles['Title'], fontSize=28,
        textColor=DARK_BLUE, spaceAfter=20, alignment=TA_CENTER, fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='CoverSubtitle', parent=styles['Normal'], fontSize=14,
        textColor=GRAY, spaceAfter=10, alignment=TA_CENTER, fontName='Helvetica'))
    styles.add(ParagraphStyle(name='CoverMeta', parent=styles['Normal'], fontSize=11,
        textColor=GRAY, spaceAfter=6, alignment=TA_CENTER, fontName='Helvetica'))
    styles.add(ParagraphStyle(name='DocSection', parent=styles['Heading1'], fontSize=18,
        textColor=DARK_BLUE, spaceBefore=20, spaceAfter=12, fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='DocSubSection', parent=styles['Heading2'], fontSize=14,
        textColor=MID_BLUE, spaceBefore=14, spaceAfter=8, fontName='Helvetica-Bold'))
    styles.add(ParagraphStyle(name='DocBody', parent=styles['Normal'], fontSize=10,
        textColor=black, spaceAfter=6, alignment=TA_JUSTIFY, fontName='Helvetica', leading=14))
    styles.add(ParagraphStyle(name='DocBullet', parent=styles['Normal'], fontSize=10,
        textColor=black, spaceAfter=4, leftIndent=15, fontName='Helvetica', leading=13))
    styles.add(ParagraphStyle(name='DocToc', parent=styles['Normal'], fontSize=11,
        textColor=DARK_BLUE, spaceAfter=6, fontName='Helvetica'))
    styles.add(ParagraphStyle(name='DocHighlight', parent=styles['Normal'], fontSize=10,
        textColor=DARK_BLUE, backColor=LIGHT_BLUE, spaceBefore=10, spaceAfter=10,
        leftIndent=10, rightIndent=10, fontName='Helvetica-Bold', leading=14))
    return styles

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []
    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()
    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)
    def draw_page_number(self, page_count):
        self.setFont("Helvetica", 9)
        self.setFillColor(GRAY)
        self.drawRightString(A4[0] - 2*cm, 1.5*cm, f"Seite {self._pageNumber} von {page_count}")

def add_cover_page(story, styles):
    story.append(Spacer(1, 4*cm))
    story.append(Paragraph("Dream Memory Analysis", styles['CoverTitle']))
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("Systematische Auswertung der Memory-Struktur", styles['CoverSubtitle']))
    story.append(Spacer(1, 1*cm))
    divider_data = [['', '', '']]
    divider_table = Table(divider_data, colWidths=[6*cm, 4*cm, 6*cm])
    divider_table.setStyle(TableStyle([('LINEAFTER', (1, 0), (1, 0), 2, MID_BLUE), ('LINEBEFORE', (1, 0), (1, 0), 2, MID_BLUE)]))
    story.append(divider_table)
    story.append(Spacer(1, 1.5*cm))
    story.append(Paragraph("Analyst:", styles['CoverMeta']))
    story.append(Paragraph("Sir Stern", styles['CoverSubtitle']))
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("Datum:", styles['CoverMeta']))
    story.append(Paragraph("14. April 2026", styles['CoverSubtitle']))
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("Umfang:", styles['CoverMeta']))
    story.append(Paragraph("52.843 Zeilen / 32 Dateien / 7 Agents", styles['CoverSubtitle']))
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("Status:", styles['CoverMeta']))
    story.append(Paragraph("ABGESCHLOSSEN", styles['CoverSubtitle']))
    story.append(PageBreak())

def add_toc(story, styles):
    story.append(Paragraph("Inhaltsverzeichnis", styles['DocSection']))
    story.append(Spacer(1, 0.3*cm))
    toc = [
        "1. Zusammenfassung der Themen",
        "   1.1 Traum-Tagebuch-Generierung",
        "   1.2 Agent-Workflow-Ketten",
        "   1.3 Telegram-Metadaten",
        "   1.4 Session-Corpus-Kontamination",
        "2. Wichtige Erkenntnisse",
        "   2.1 Risikobewertung",
        "   2.2 Hauptprobleme",
        "   2.3 Wiederkehrende Muster",
        "3. Empfehlungen",
        "   3.1 Sofortmaßnahmen",
        "   3.2 Mittelfristige Maßnahmen",
        "   3.3 Langfristige Strategien",
    ]
    for item in toc:
        dots = "." * (55 - len(item))
        story.append(Paragraph(f"{item} {dots} 3", styles['DocToc']))
    story.append(PageBreak())

def add_summary(story, styles):
    story.append(Paragraph("1. Zusammenfassung der Themen", styles['DocSection']))
    story.append(Paragraph("Die Analyse untersucht alle .dreams/ JSON-Dateien über 7 Agents und den Workspace hinweg. Mit insgesamt 52.843 Zeilen in 32 Dateien wurden fünf Hauptthemen identifiziert:", styles['DocBody']))
    story.append(Spacer(1, 0.3*cm))
    
    story.append(Paragraph("1.1 Traum-Tagebuch-Generierung (187 Einträge)", styles['DocSubSection']))
    story.append(Paragraph("Massive automatisierte Generierung von metaphorischen 'Traum-Tagebuch'-Einträgen aus Memory-Fragmenten. Problem: Diese Einträge verwischen die Grenze zwischen Memory-Artefakt und kreativer Fiktion.", styles['DocBody']))
    
    story.append(Paragraph("1.2 Agent-Workflow-Ketten (~75 Einträge)", styles['DocSubSection']))
    story.append(Paragraph("Multi-Agent-Pipelines wie 'Biblio → Sir Stern → Specialista → Softaware' erzeugen Agent-Koordinationsmetadaten, die persönliche Memory-Kontexte verunreinigen.", styles['DocBody']))
    
    story.append(Paragraph("1.3 Telegram-Metadaten (89 Blöcke)", styles['DocSubSection']))
    story.append(Paragraph("Sender-IDs wie '6260860657' (MC Empathie) und Message-IDs werden gespeichert. Diese persönlichen Identifikatoren sollten nicht in Träumen persistieren.", styles['DocBody']))
    
    story.append(Paragraph("1.4 Session-Corpus-Kontamination (993 Einträge)", styles['DocSubSection']))
    story.append(Paragraph("Massive Session-Logs werden als traum-bereites Material indexiert, besonders an 2026-04-12 (465 Einträge) und 2026-04-13 (362 Einträge).", styles['DocBody']))
    story.append(PageBreak())

def add_insights(story, styles):
    story.append(Paragraph("2. Wichtige Erkenntnisse", styles['DocSection']))
    
    story.append(Paragraph("2.1 Risikobewertung", styles['DocSubSection']))
    risk_data = [
        ['Kategorie', 'Anzahl', 'Risiko'],
        ['Interne Systemlecks', '~50', 'HOCH'],
        ['Persönliche Identifikatoren', '~90', 'HOCH'],
        ['Session-Corpus-Einträge', '993', 'MITTEL'],
        ['Traum-Tagebuch (künstlich)', '187', 'MITTEL'],
        ['Agent-Workflow-Logs', '~165', 'NIEDRIG'],
    ]
    risk_table = Table(risk_data, colWidths=[7*cm, 3*cm, 3*cm])
    risk_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), DARK_BLUE), ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'), ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, GRAY),
        ('BACKGROUND', (0, 1), (-1, 2), HexColor('#fed7d7')),
        ('BACKGROUND', (0, 3), (-1, 4), HexColor('#feebc8')),
        ('BACKGROUND', (0, 5), (-1, 5), HexColor('#c6f6d5')),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8), ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(risk_table)
    story.append(Spacer(1, 0.5*cm))
    
    story.append(Paragraph("2.2 Hauptprobleme", styles['DocSubSection']))
    problems = [
        "<b>Traum-Tagebuch-Schleife:</b> Memory → Traum → Memory → Traum erzeugt zirkuläre Kontamination",
        "<b>Agent-Blase:</b> Mehrere Agents wurden gleichzeitig durch dieselben Prompts ausgelöst",
        "<b>Das 1.00-Phänomen:</b> Confidence Score 1.00 ist zu einem wiederkehrenden Traum-Symbol geworden (106 Erwähnungen)",
        "<b>Systemlecks:</b> Interne OpenFraime-Kontexte gelangen in persönliche Memories",
    ]
    for p in problems:
        story.append(Paragraph(f"• {p}", styles['DocBullet']))
    
    story.append(Paragraph("2.3 Wiederkehrende Muster", styles['DocSubSection']))
    pattern_data = [
        ['Muster', 'Häufigkeit', 'Quelle'],
        ['assistant', '580x', 'Universal'],
        ['user', '449x', 'Universal'],
        ['1.00', '106x', 'Traum-Tagebuch'],
        ['reflections', '31x', 'Traum-Tagebuch'],
        ['heartbeat-ok', '65x', 'Periodische Checks'],
        ['subagent context', '303x', 'Subagent Framework'],
    ]
    pattern_table = Table(pattern_data, colWidths=[5*cm, 3*cm, 4*cm])
    pattern_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), MID_BLUE), ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'), ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'), ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('GRID', (0, 0), (-1, -1), 0.5, GRAY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, LIGHT_GRAY]),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6), ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(pattern_table)
    story.append(PageBreak())

def add_recommendations(story, styles):
    story.append(Paragraph("3. Empfehlungen", styles['DocSection']))
    
    story.append(Paragraph("3.1 Sofortmaßnahmen (Hohe Priorität)", styles['DocSubSection']))
    immediate = [
        "<b>Interne Kontextblöcke löschen:</b> Alle 'BEGIN_OPENCLAW_INTERNAL_CONTEXT' Blöcke entfernen",
        "<b>Telegram-Metadaten streifen:</b> sender_id und message_id aus gespeicherten Snippets entfernen",
        "<b>Session-Corpus-Einträge bereinigen:</b> 993 Einträge auf echten Wert prüfen",
    ]
    for item in immediate:
        story.append(Paragraph(f"• {item}", styles['DocBullet']))
    story.append(Spacer(1, 0.3*cm))
    
    story.append(Paragraph("3.2 Mittelfristige Maßnahmen", styles['DocSubSection']))
    medium = [
        "<b>Traum-Tagebuch-Schleife adressieren:</b> Keine Traum-Einträge AUS Traum-Fragmenten generieren",
        "<b>Agent-Workflow-Einträge bereinigen:</b> Inter-Agent-Task-Ankündigungen aus persönlicher Memory entfernen",
        "<b>Agent-Koordinationslogs trennen:</b> Sollten agent-lokal sein, nicht propagiert werden",
    ]
    for item in medium:
        story.append(Paragraph(f"• {item}", styles['DocBullet']))
    story.append(Spacer(1, 0.3*cm))
    
    story.append(Paragraph("3.3 Langfristige Strategien", styles['DocSubSection']))
    longterm = [
        "<b>Session-Ingestion-Strategie überdenken:</b> Nur vom Benutzer erstellte Inhalte speichern",
        "<b>Konzept-Tag-Audit:</b> Framework-Noise wie '1/1', 'auto-announce' entfernen",
        "<b>Agent-Memories trennen:</b> Agent-Träume agent-lokal halten; nur explizit kuratierte Items übertragen",
    ]
    for item in longterm:
        story.append(Paragraph(f"• {item}", styles['DocBullet']))
    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph("EMPFOHLENE AKTION: Aggressive Bereinigung interner Blöcke und persönlicher Identifikatoren. Session-Corpus-Einträge auf echten Wert prüfen, bevor sie behalten werden.", styles['DocHighlight']))

def generate_pdf():
    doc = SimpleDocTemplate(OUTPUT_PATH, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    styles = create_styles()
    story = []
    add_cover_page(story, styles)
    add_toc(story, styles)
    add_summary(story, styles)
    add_insights(story, styles)
    add_recommendations(story, styles)
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF erstellt: {OUTPUT_PATH}")

if __name__ == '__main__':
    generate_pdf()
