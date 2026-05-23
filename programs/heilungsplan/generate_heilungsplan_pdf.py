#!/usr/bin/env python3
"""
PDF-Generator für Heilungsplan V3 mit Dynamic Filler und Auto-Ausfüllung
Phase 5: Integration Data Loader (Arzt/Patientendaten)

Verwendung:
    python3 generate_heilungsplan_pdf.py [arzt_id] [patient_id]
    
    Beispiel:
    python3 generate_heilungsplan_pdf.py 001 ID00001_TEST
"""

import sys
import re
from pathlib import Path
import fitz  # PyMuPDF

# Dynamic Filler Import
sys.path.insert(0, str(Path(__file__).parent))
from dynamic_filler import DynamicFiller
from data_loader import ArztDatenLoader, fuelle_template

# Pfade
BASE_DIR = Path(__file__).parent
HTML_FILE = BASE_DIR / "HEILUNGSPLAN_V3.html"
HTML_OUTPUT = BASE_DIR / "HEILUNGSPLAN_V3_DYNAMIC.html"
PDF_OUTPUT = BASE_DIR / "HEILUNGSPLAN_V3_DYNAMIC_FILLER.pdf"

# Konstanten für Platz-Berechnung
SEITEN_HOEHE_MM = 297
RAND_OBEN_MM = 20
RAND_UNTEN_MM = 20
NUTZBARE_HOEHE_MM = SEITEN_HOEHE_MM - RAND_OBEN_MM - RAND_UNTEN_MM  # 257mm

# Geschätzte Höhen für Content-Schätzung
HOEHE_ABSATZ_MM = 8
HOEHE_TABELLE_Zeile_MM = 6
HOEHE_LISTE_ITEM_MM = 5
HOEHE_FUELLER_ZEILE_MM = 12
MIN_PLATZ_FUELLER_MM = 20


def parse_max_items_from_placeholder(placeholder: str) -> int:
    """Extrahiert max_items aus Placeholder-Kommentar."""
    match = re.search(r'max_items="(\d+)"', placeholder)
    return int(match.group(1)) if match else 3


def berechne_belegte_hoehe(html_content: str) -> float:
    """
    Schätzt belegte Höhe basierend auf HTML-Content.
    
    Zählt verschiedene HTML-Elemente und schätzt deren Höhe.
    """
    # Verschiedene Elemente zählen
    absätze = len(re.findall(r'<p[^>]*>', html_content))
    tabellen_zeilen = len(re.findall(r'<tr[^>]*>', html_content))
    listen_items = len(re.findall(r'<li[^>]*>', html_content))
    divs = len(re.findall(r'<div[^>]*>', html_content))
    
    # Schätzung der Höhe
    # Annahmen: Absätze ~8mm, Tabellenzeilen ~6mm, Listen ~5mm
    hoehe = (
        (absätze * HOEHE_ABSATZ_MM) +
        (tabellen_zeilen * HOEHE_TABELLE_Zeile_MM) +
        (listen_items * HOEHE_LISTE_ITEM_MM) +
        (divs * 3)  # Kleine divs nur ~3mm
    )
    
    return hoehe


def berechne_verfuegbaren_platz(html_page_content: str, seite: int) -> dict:
    """
    Berechnet verfügbaren Platz für Füller auf einer Seite.
    
    Args:
        html_page_content: Nur der HTML-Content der spezifischen Seite
        seite: Seitennummer (für zukünftige Nutzung)
    
    Returns:
        dict mit:
            - available_mm: Verfügbarer Platz in mm
            - max_filler_items: Maximale Anzahl Füller
            - should_fill: Ob Füller eingefügt werden sollen
    """
    belegte_hoehe = berechne_belegte_hoehe(html_page_content)
    verfuegbar_mm = NUTZBARE_HOEHE_MM - belegte_hoehe
    
    # Max Füller basierend auf verfügbarem Platz
    # Annahme: Jede Füller-Zeile braucht ~12mm
    if verfuegbar_mm >= MIN_PLATZ_FUELLER_MM:
        max_items = int((verfuegbar_mm - MIN_PLATZ_FUELLER_MM) / HOEHE_FUELLER_ZEILE_MM)
        max_items = min(max(max_items, 0), 3)  # Max 3 Füller, min 0
    else:
        max_items = 0
    
    return {
        'available_mm': max(0, verfuegbar_mm),
        'max_filler_items': max_items,
        'should_fill': max_items > 0 and verfuegbar_mm >= MIN_PLATZ_FUELLER_MM
    }


def extrahiere_seiten_content(html_content: str) -> list:
    """
    Extrahiert den Content jeder Seite einzeln.
    
    Returns:
        Liste von Tupeln (seite_nummer, seiten_content)
    """
    seiten = []
    
    # Split by page-break
    pages = re.split(r'<div class="page-break"></div>', html_content)
    
    for i, page_content in enumerate(pages):
        seite_nummer = i + 1
        seiten.append((seite_nummer, page_content))
    
    return seiten


def fuege_fueller_ein(html_content: str, parameter: list = None) -> str:
    """
    Fügt dynamische Füller in HTML ein basierend auf verfügbarem Platz.
    
    Args:
        html_content: HTML-Content mit Platzhaltern
        parameter: Patientenparameter für Füller-Matching
    
    Returns:
        HTML mit eingefügten Füllern
    """
    if parameter is None:
        parameter = ["LDL", "HDL", "HbA1c", "B12", "RDW"]
    
    filler = DynamicFiller()
    
    # Extrahiere einzelne Seiten
    seiten = extrahiere_seiten_content(html_content)
    
    result_parts = []
    for seite_nummer, seiten_content in seiten:
        # Platzhalter für diese Seite finden
        placeholder_pattern = r'<!--\s*DYNAMIC_FILLER_PLACEHOLDER\s+seite="(\d+)"[^>]*\s*-->'
        match = re.search(placeholder_pattern, seiten_content, re.IGNORECASE)
        
        if match and int(match.group(1)) == seite_nummer:
            # Platz für diese Seite berechnen
            space_info = berechne_verfuegbaren_platz(seiten_content, seite_nummer)
            
            if space_info['should_fill']:
                max_items = min(space_info['max_filler_items'], 3)
                
                # Header Text für diese Seite
                header_texts = {
                    1: "💡 Wissenswertes zu Ihren Blutwerten",
                    2: "🍎 Tipps zu Ihren Parametern",
                    3: "🥗 Ernährungswissen kompakt",
                    4: "💊 Supplement-Wissen",
                    5: "🌙 Tagesplan-Tipps"
                }
                header = header_texts.get(seite_nummer, "💡 Wissenswertes")
                
                # Füller generieren (gibt bereits <div class="dynamic-filler-block"> zurück)
                filler_html = filler.get_fuellermarkup_fuer_html(
                    seite=seite_nummer,
                    parameter=parameter,
                    max_items=max_items
                )
                
                # Header vor die Füller einfügen (die erste div.dynamic-filler-block ersetzen)
                if filler_html:
                    # Ersetze die erste dynamische Füller-Block div mit header + original
                    fueller_block = filler_html.replace(
                        '<div class="dynamic-filler-block">',
                        f'<div class="dynamic-filler-block">\n        <div class="dynamic-filler-header">{header}</div>',
                        1  # Nur erste Ersetzung
                    )
                else:
                    fueller_block = ''
                
                # Platzhalter ersetzen
                seiten_content = seiten_content[:match.start()] + fueller_block + seiten_content[match.end():]
        
        result_parts.append(seiten_content)
    
    # Seiten wieder zusammenfügen mit page-break
    return '<div class="page-break"></div>'.join(result_parts)


def html_to_pdf_weasyprint(html_path: Path, pdf_path: Path) -> bool:
    """Konvertiert HTML zu PDF mit WeasyPrint (wenn verfügbar)."""
    try:
        from weasyprint import HTML
        HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        return True
    except ImportError:
        return False


def html_to_pdf_puppeteer(html_path: Path, pdf_path: Path) -> bool:
    """Konvertiert HTML zu PDF mit Puppeteer (wenn Node.js verfügbar)."""
    try:
        import subprocess
        
        result = subprocess.run(['which', 'node'], capture_output=True)
        if result.returncode != 0:
            return False
        
        # Puppeteer Script erstellen und ausführen
        puppeteer_script = BASE_DIR / "puppeteer_pdf.js"
        with open(puppeteer_script, 'w') as f:
            f.write(f'''
const puppeteer = require('puppeteer');
(async () => {{
    const browser = await puppeteer.launch({{
        headless: true,
        args: ['--no-sandbox', '--disable-setuid-sandbox']
    }});
    const page = await browser.newPage();
    await page.goto('file://{html_path}', {{ waitUntil: 'networkidle0' }});
    await page.pdf({{
        path: '{pdf_path}',
        format: 'A4',
        printBackground: true,
        margin: {{ top: '10mm', bottom: '10mm', left: '10mm', right: '10mm' }}
    }});
    await browser.close();
}})();
''')
        result = subprocess.run(
            ['node', str(puppeteer_script)],
            capture_output=True,
            text=True,
            cwd=str(BASE_DIR)
        )
        puppeteer_script.unlink()
        
        return result.returncode == 0 and pdf_path.exists()
    except Exception:
        return False


def html_to_pdf_wkhtmltopdf(html_path: Path, pdf_path: Path) -> bool:
    """Konvertiert HTML zu PDF mit wkhtmltopdf (wenn verfügbar)."""
    try:
        import subprocess
        
        result = subprocess.run(['which', 'wkhtmltopdf'], capture_output=True)
        if result.returncode != 0:
            return False
        
        subprocess.run(
            ['wkhtmltopdf', '--enable-local-file-access',
             '--print-media-type', '--no-stop-slow-scripts',
             '--margin-top', '10mm', '--margin-bottom', '10mm',
             '--margin-left', '10mm', '--margin-right', '10mm',
             str(html_path), str(pdf_path)],
            check=True,
            capture_output=True
        )
        return pdf_path.exists() and pdf_path.stat().st_size > 1000
    except Exception:
        return False


def main():
    print("=" * 60)
    print("Heilungsplan V3 — Dynamic Filler + Auto-Ausfüllung")
    print("=" * 60)
    
    # Arzt-ID und Patienten-ID aus Kommandozeile oder Default
    arzt_id = sys.argv[1] if len(sys.argv) > 1 else "001"
    patient_id = sys.argv[2] if len(sys.argv) > 2 else "ID00001_TEST"
    
    print(f"\n👨‍⚕️ Arzt-ID: {arzt_id}")
    print(f"👤 Patienten-ID: {patient_id}")
    
    if not HTML_FILE.exists():
        print(f"❌ HTML-Template nicht gefunden: {HTML_FILE}")
        sys.exit(1)
    
    print(f"\n📄 Input Template: {HTML_FILE}")
    
    # Schritt 1: HTML einlesen
    with open(HTML_FILE, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Schritt 2: Template-Variablen aus YAML laden und ersetzen
    print("\n🔄 Lade Arzt- und Patientendaten...")
    loader = ArztDatenLoader()
    variablen = loader.template_variablen(arzt_id, patient_id)
    
    print(f"   Arzt: {variablen.get('ARZT_NAME', 'N/A')}")
    print(f"   Adresse: {variablen.get('ARZT_STRASSE', 'N/A')}")
    print(f"   PLZ/Ort: {variablen.get('ARZT_PLZ_ORT', 'N/A')}")
    print(f"   Patient-ID: {variablen.get('PATIENT_ID', 'N/A')}")
    print(f"   Patient-Name: {variablen.get('PATIENT_NAME', 'N/A')}")
    
    html_content = fuelle_template(html_content, variablen)
    print("✅ Template-Variablen ersetzt")
    
    # Schritt 3: Dynamische Füller einfügen
    print("\n🔄 Berechne verfügbaren Platz und füge Füller ein...")
    
    patient_parameter = ["LDL", "HDL", "HbA1c", "B12", "RDW"]
    html_mit_fuellern = fuege_fueller_ein(html_content, patient_parameter)
    
    # Schritt 4: HTML mit Füllern speichern
    with open(HTML_OUTPUT, 'w', encoding='utf-8') as f:
        f.write(html_mit_fuellern)
    print(f"✅ HTML mit dynamischen Füllern: {HTML_OUTPUT}")
    
    # Schritt 5: PDF generieren
    print(f"\n📄 Output PDF: {PDF_OUTPUT}")
    
    # Methode 1: WeasyPrint
    print("\n🔄 Versuche WeasyPrint...")
    if html_to_pdf_weasyprint(HTML_OUTPUT, PDF_OUTPUT):
        print(f"✅ PDF erstellt mit WeasyPrint: {PDF_OUTPUT}")
        return
    
    # Methode 2: wkhtmltopdf
    print("\n🔄 Versuche wkhtmltopdf...")
    if html_to_pdf_wkhtmltopdf(HTML_OUTPUT, PDF_OUTPUT):
        print(f"✅ PDF erstellt mit wkhtmltopdf: {PDF_OUTPUT}")
        return
    
    # Methode 3: Puppeteer
    print("\n🔄 Versuche Puppeteer...")
    if html_to_pdf_puppeteer(HTML_OUTPUT, PDF_OUTPUT):
        print(f"✅ PDF erstellt mit Puppeteer: {PDF_OUTPUT}")
        return
    
    print("\n⚠️ Keine PDF-Generierungs-Methode verfügbar!")
    print("   Bitte installieren Sie eine von:")
    print("   - WeasyPrint: pip install weasyprint")
    print("   - wkhtmltopdf: sudo apt install wkhtmltopdf")
    print("   - Puppeteer: npm install puppeteer")
    
    print("\n📋 Fallback: HTML-Datei mit Füllern ist bereit")
    print(f"   Datei: {HTML_OUTPUT}")


if __name__ == "__main__":
    main()
