#!/usr/bin/env python3
"""
PDF-Generator für Heilungsplan V4 mit Labor-Historie Charts
Integration of Lab History Charts from V3 Review

Verwendung:
    python3 generate_heilungsplan_v4_pdf.py [arzt_id] [patient_id]
"""

import sys
import re
import random
from pathlib import Path
from datetime import datetime, timedelta

# Dynamic Filler Import
sys.path.insert(0, str(Path(__file__).parent))
from dynamic_filler import DynamicFiller
from data_loader import ArztDatenLoader, fuelle_template

# Pfade
BASE_DIR = Path(__file__).parent
HTML_FILE = BASE_DIR / "HEILUNGSPLAN_V4.html"
HTML_OUTPUT = BASE_DIR / "HEILUNGSPLAN_V4_DYNAMIC.html"
PDF_OUTPUT = BASE_DIR.parent.parent / "workspace" / "HEILUNGSPLAN_V4_TEST.pdf"

# Generate 12 months of realistic test data
def generate_test_data():
    """Generate 12 months of realistic lab data."""
    random.seed(42)  # Reproducible
    
    monate = []
    base_date = datetime.now()
    
    # HDL: 38-70 range with slight upward trend
    hdl_base = 48
    hdl_values = [52, 48, 55, 45, 50, 58, 53, 46, 49, 56, 60, 52]
    
    # RDW: 12.0-16.5 range, slight downward trend
    rdw_values = [13.2, 14.8, 13.8, 14.1, 13.5, 14.6, 14.0, 14.7, 13.9, 13.3, 13.6, 14.5]
    
    # VitD3: 10-55 range, concerning downward trend
    vitd3_values = [45, 42, 48, 38, 35, 32, 28, 25, 22, 18, 25, 30]
    
    for i in range(12):
        datum = (base_date - timedelta(days=i*30)).strftime("%Y-%m")
        # Reverse for display (oldest first)
        idx = 11 - i
        
        monate.append({
            "datum": datum,
            "HDL": hdl_values[idx],
            "RDW": rdw_values[idx],
            "VitD3": vitd3_values[idx]
        })
    
    return monate

def get_month_short(date_str):
    """Convert YYYY-MM to MMM format."""
    try:
        dt = datetime.strptime(date_str, "%Y-%m")
        return dt.strftime("%b")
    except:
        return date_str[-2:]

def calculate_trend(values):
    """Calculate trend from first to last value."""
    if len(values) < 2:
        return "→ 0"
    diff = values[-1] - values[0]
    if abs(diff) < 1:
        return "→ stabil"
    symbol = "↑" if diff > 0 else "↓"
    return f"{symbol} {abs(diff):.1f}"

def fuelle_labor_variablen(html_content, monate):
    """Replace labor history template variables."""
    
    # Current (most recent) values
    current = monate[0] if monate else {"HDL": 52, "RDW": 14.5, "VitD3": 30}
    
    # Calculate trends
    hdl_values = [m["HDL"] for m in monate]
    rdw_values = [m["RDW"] for m in monate]
    vitd3_values = [m["VitD3"] for m in monate]
    
    hdl_trend = calculate_trend(hdl_values)
    rdw_trend = calculate_trend(rdw_values)
    vitd3_trend = calculate_trend(vitd3_values)
    
    # Replace current values
    replacements = {
        "{{HDL_AKTUELL}}": f"{current['HDL']}",
        "{{RDW_AKTUELL}}": f"{current['RDW']}",
        "{{VITD3_AKTUELL}}": f"{current['VitD3']}",
        "{{HDL_TREND}}": hdl_trend,
        "{{RDW_TREND}}": rdw_trend,
        "{{VITD3_TREND}}": vitd3_trend,
    }
    
    # Month placeholders
    for i in range(1, 13):
        month_key = f"{{{{MONTH_{i}}}}}"
        if i <= len(monate):
            replacements[month_key] = get_month_short(monate[i-1]["datum"])
        else:
            replacements[month_key] = ""
    
    # Apply replacements
    for key, value in replacements.items():
        html_content = html_content.replace(key, str(value))
    
    return html_content

def html_to_pdf_weasyprint(html_path, pdf_path):
    """Konvertiert HTML zu PDF mit WeasyPrint."""
    try:
        from weasyprint import HTML
        HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        return True
    except ImportError:
        return False

def html_to_pdf_puppeteer(html_path, pdf_path):
    """Konvertiert HTML zu PDF mit Puppeteer."""
    try:
        import subprocess
        
        result = subprocess.run(['which', 'node'], capture_output=True)
        if result.returncode != 0:
            return False
        
        puppeteer_script = BASE_DIR / "puppeteer_pdf_v4.js"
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

def main():
    print("=" * 60)
    print("Heilungsplan V4 — Labor-Historie Chart Integration")
    print("=" * 60)
    
    # Arzt-ID und Patienten-ID
    arzt_id = sys.argv[1] if len(sys.argv) > 1 else "001"
    patient_id = sys.argv[2] if len(sys.argv) > 2 else "ID00001_TEST"
    
    print(f"\n👨‍⚕️ Arzt-ID: {arzt_id}")
    print(f"👤 Patienten-ID: {patient_id}")
    
    if not HTML_FILE.exists():
        print(f"❌ HTML-Template nicht gefunden: {HTML_FILE}")
        sys.exit(1)
    
    print(f"\n📄 Input Template: {HTML_FILE}")
    
    # Generate test data
    monate = generate_test_data()
    print(f"\n📊 Generiere 12 Monate Testdaten:")
    for m in monate:
        print(f"   {m['datum']}: HDL={m['HDL']}, RDW={m['RDW']}, VitD3={m['VitD3']}")
    
    # HTML einlesen
    with open(HTML_FILE, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Template-Variablen aus YAML laden
    print("\n🔄 Lade Arzt- und Patientendaten...")
    loader = ArztDatenLoader()
    variablen = loader.template_variablen(arzt_id, patient_id)
    
    html_content = fuelle_template(html_content, variablen)
    print("✅ Template-Variablen ersetzt")
    
    # Labor-Variablen einfügen
    print("\n🔄 Füge Labor-Historie Daten ein...")
    html_content = fuelle_labor_variablen(html_content, monate)
    print("✅ Labor-Historie Variablen ersetzt")
    
    # HTML speichern
    with open(HTML_OUTPUT, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"✅ HTML mit Daten: {HTML_OUTPUT}")
    
    # PDF generieren
    print(f"\n📄 Output PDF: {PDF_OUTPUT}")
    
    # WeasyPrint
    print("\n🔄 Versuche WeasyPrint...")
    if html_to_pdf_weasyprint(HTML_OUTPUT, PDF_OUTPUT):
        print(f"✅ PDF erstellt mit WeasyPrint: {PDF_OUTPUT}")
        return
    
    # Puppeteer
    print("\n🔄 Versuche Puppeteer...")
    if html_to_pdf_puppeteer(HTML_OUTPUT, PDF_OUTPUT):
        print(f"✅ PDF erstellt mit Puppeteer: {PDF_OUTPUT}")
        return
    
    print("\n⚠️ Keine PDF-Generierungs-Methode verfügbar!")
    print("   HTML-Datei ist bereit: ", HTML_OUTPUT)

if __name__ == "__main__":
    main()
