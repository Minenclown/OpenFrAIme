#!/usr/bin/env python3
"""
PDF-Generator für KONZEPT_AERZTEHAEUSER
Wandelt Markdown um und fügt CSS für korrektes Layout hinzu.
"""

import re
from pathlib import Path
import markdown

# Markdown to HTML with weasyprint
from weasyprint import HTML, CSS

BASE_DIR = Path(__file__).parent
MD_FILE = BASE_DIR / "docs/KONZEPT_AERZTEHAEUSER.md"
HTML_OUTPUT = BASE_DIR / "KONZEPT_AERZTEHAEUSER.html"
PDF_OUTPUT = BASE_DIR / "KONZEPT_AERZTEHAEUSER.pdf"

# CSS for proper PDF rendering - fixes text overflow issues
CSS_CONTENT = """
@page {
    size: A4;
    margin: 20mm 15mm 20mm 15mm;
    @top-center {
        content: "Konzept: Heilungspläne für Ärztehäuser";
        font-size: 9pt;
        color: #666;
    }
    @bottom-center {
        content: "Seite " counter(page) " von " counter(pages);
        font-size: 9pt;
        color: #666;
    }
}

body {
    font-family: Helvetica, Arial, sans-serif;
    font-size: 10pt;
    line-height: 1.4;
    color: #333;
    max-width: 100%;
    overflow-wrap: break-word;
    word-wrap: break-word;
    hyphens: auto;
}

h1 {
    font-size: 20pt;
    color: #1a5f7a;
    border-bottom: 2px solid #1a5f7a;
    padding-bottom: 8px;
    margin-top: 20px;
    margin-bottom: 12px;
    page-break-after: avoid;
    overflow-wrap: break-word;
}

h2 {
    font-size: 14pt;
    color: #2e8b57;
    margin-top: 16px;
    margin-bottom: 8px;
    page-break-after: avoid;
    overflow-wrap: break-word;
}

h3 {
    font-size: 12pt;
    color: #333;
    margin-top: 12px;
    margin-bottom: 6px;
    page-break-after: avoid;
    overflow-wrap: break-word;
}

h4 {
    font-size: 11pt;
    color: #555;
    margin-top: 10px;
    margin-bottom: 4px;
    page-break-after: avoid;
    overflow-wrap: break-word;
}

p {
    margin: 8px 0;
    text-align: justify;
    overflow-wrap: break-word;
    word-wrap: break-word;
}

blockquote {
    border-left: 4px solid #1a5f7a;
    background-color: #f5f5f5;
    padding: 10px 15px;
    margin: 12px 0;
    font-style: italic;
    overflow-wrap: break-word;
    word-wrap: break-word;
}

/* Spezielle Boxen für 4.1 und 4.2 */
blockquote > p:first-child strong {
    display: block;
    margin-bottom: 4px;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0;
    font-size: 9pt;
    table-layout: fixed;
    overflow-wrap: break-word;
}

th {
    background-color: #1a5f7a;
    color: white;
    padding: 8px;
    text-align: left;
    font-weight: bold;
}

td {
    padding: 6px 8px;
    border-bottom: 1px solid #ddd;
    word-wrap: break-word;
    overflow-wrap: break-word;
}

tr:nth-child(even) {
    background-color: #f9f9f9;
}

ul, ol {
    margin: 8px 0;
    padding-left: 25px;
    overflow-wrap: break-word;
}

li {
    margin: 4px 0;
    overflow-wrap: break-word;
    word-wrap: break-word;
}

hr {
    border: none;
    border-top: 1px solid #ddd;
    margin: 20px 0;
}

strong {
    color: #1a1a1a;
}

/* Boxen/Hinweise */
blockquote[title] {
    border: 2px solid #1a5f7a;
    border-radius: 4px;
}

/* Code-Blöcke */
code {
    background-color: #f4f4f4;
    padding: 2px 4px;
    border-radius: 2px;
    font-size: 9pt;
    overflow-wrap: break-word;
}

pre {
    background-color: #f4f4f4;
    padding: 10px;
    border-radius: 4px;
    font-size: 8pt;
    overflow-x: auto;
    white-space: pre-wrap;
    word-wrap: break-word;
    overflow-wrap: break-word;
}

/* Prevent page breaks inside tables */
table {
    page-break-inside: avoid;
}

/* Avoid breaking inside list items */
li {
    page-break-inside: avoid;
}

/* Don't break headings with following content */
h1, h2, h3 {
    page-break-after: avoid;
}

/* Highlight key phrases */
.key-point {
    background-color: #fffacd;
    padding: 2px 4px;
}

/* Warning box */
.warning-box {
    background-color: #fff3cd;
    border: 1px solid #ffc107;
    padding: 10px;
    margin: 12px 0;
    border-radius: 4px;
}

/* Info box */
.info-box {
    background-color: #d1ecf1;
    border: 1px solid #17a2b8;
    padding: 10px;
    margin: 12px 0;
    border-radius: 4px;
}
"""


def load_markdown():
    """Lädt Markdown-Datei."""
    with open(MD_FILE, 'r', encoding='utf-8') as f:
        return f.read()


def fix_content(content):
    """Korrigiert den Inhalt (CSS-Fixes und Text-Anpassungen)."""
    
    # ===== 4.1 NEUER INHALT: Quellenangaben =====
    old_41 = """### 4.1 Auf einen Blick

```
Blutwerte einreichen → Bericht generieren → Arzt prüft → Kurzes Gespräch → Patient geht informiert nach Hause
```

**Zeitersparnis:** 5-10 Minuten pro Patient für den Arzt."""

    new_41 = """### 4.1 Quellenangaben

Quellenangaben werden **separat und auf Anfrage** geliefert — nicht bei jedem Bericht.

- **Transparenz ist wichtig** — Wir arbeiten mit medizinischen Leitlinien, Meta-Analysen und Expertenkonsens
- **Effizienz ist auch wichtig** — Volle Quellenangaben bei jeder Zeile machen den Bericht unlesbar
- **Wir liefern was gebraucht wird, nicht Ballast** — Bei Bedarf liefern wir die vollständigen Quellen nach

> **Auf Anfrage:** Der Arzt kann jederzeit die vollständigen Quellenangaben zu einer spezifischen Empfehlung erhalten."""

    content = content.replace(old_41, new_41)
    
    # ===== 4.2 NEUER INHALT: Arzt-Verantwortung =====
    old_42 = """### 4.2 Schritt-für-Schritt

```
ARZT/PRAXIS                              UNSER SYSTEM
─────────────                            ───────────────

1. Laborwerte senden                     2. Empfang &
   (anonym: nur ID + Werte)                 Zuordnung
         │                                    │
         ▼                                    ▼
   3. PDF prüfen & Freigabe             4. Analyse:
      (Arzt-Name eintragen)                 • Referenzbereiche
                                            • Auffälligkeiten
                                            • Zusammenhänge
                                            • Wissensdatenbank-Abfrage
         │                                    │
         ▼                                    ▼
   5. Ausdrucken oder                    6. Heilungsplan
      dem Patienten zeigen                  generieren
                                            (PDF, druckfertig)
```"""

    new_42 = """### 4.2 Arzt-Verantwortung

> **Wichtig:** Der behandelnde Arzt wird weiterhin verpflichtet sein, den Bericht vor Aushändigung auf Fehler zu überprüfen — da die Haftung in seine Verantwortung übergeht.

> Das Arztgespräch ist Teil der Sitzung und Termin. Es ist nicht unser Verschulden, wenn der Arzt nicht weiß was er dem Patienten durch unsere effizient gestaltete Hilfe empfehlen soll.

> **Wichtig:** Der Arzt soll nicht aufhören selbst zu denken — aus Gewohnheit oder Bequemlichkeit. Wir unterstützen, ersetzen aber nicht die ärztliche Expertise."""

    content = content.replace(old_42, new_42)
    
    # ===== 4.3 Dateneingabe - umbenennen da 4.2 jetzt anders =====
    # Der alte 4.3 wird jetzt 4.4 usw., aber wir belassen die Struktur
    
    return content


def md_to_html(md_content):
    """Konvertiert Markdown zu HTML mit korrektem CSS."""
    html_body = markdown.markdown(
        md_content,
        extensions=['tables', 'fenced_code', 'codehilite', 'toc']
    )
    return html_body


def create_html_document(html_body):
    """Erstellt vollständiges HTML-Dokument mit CSS."""
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Konzept: Heilungspläne für Ärztehäuser</title>
</head>
<body>
{html_body}
</body>
</html>"""


def generate_pdf(html_content):
    """Generiert PDF aus HTML mit WeasyPrint."""
    # Write HTML file
    with open(HTML_OUTPUT, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"✅ HTML erstellt: {HTML_OUTPUT}")
    
    # Generate PDF with CSS
    HTML(filename=str(HTML_OUTPUT)).write_pdf(
        str(PDF_OUTPUT),
        stylesheets=[CSS(string=CSS_CONTENT)]
    )
    print(f"✅ PDF erstellt: {PDF_OUTPUT}")


def main():
    print("=" * 60)
    print("KONZEPT AERZTEHAEUSER — PDF Generator")
    print("=" * 60)
    
    # Load markdown
    print(f"\n📄 Lese: {MD_FILE}")
    md_content = load_markdown()
    
    # Fix content
    print("\n🔧 Korrigiere Inhalt...")
    fixed_content = fix_content(md_content)
    
    # Convert to HTML
    print("\n🔄 Konvertiere Markdown → HTML...")
    html_body = md_to_html(fixed_content)
    
    # Create full HTML document
    html_doc = create_html_document(html_body)
    
    # Generate PDF
    print("\n📄 Generiere PDF...")
    generate_pdf(html_doc)
    
    print("\n" + "=" * 60)
    print("✅ Fertig!")
    print("=" * 60)


if __name__ == "__main__":
    main()
