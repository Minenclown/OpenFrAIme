# Heilungsplan — PDF-Generator

Generiert personalisierte Heilungspläne als PDF aus Laborwerten.

## Schnellstart

```bash
cd ~/.openfraime/programs/heilungsplan
python3 generate_heilungsplan_pdf.py
```

## Dateien

| Datei | Beschreibung |
|-------|--------------|
| `HEILUNGSPLAN_V3.html` | HTML-Template für PDF |
| `dynamic_filler.py` | Dynamische Füller-Generierung |
| `generate_heilungsplan_pdf.py` | PDF-Generator |
| `filler_content.json` | Wissensdatenbank für Füller |

## Anforderungen

- Python 3.8+
- WeasyPrint
- PyMuPDF (optional)

```bash
pip install weasyprint
```

## Anpassung

Template-Variablen in `HEILUNGSPLAN_V3.html`:
- `{{PATIENT}}` — Patientenname
- `{{DATUM}}` — Laboranalyse-Datum
- `{{LDL}}`, `{{HDL}}`, `{{B12}}`, `{{HbA1c}}`, `{{RDW}}` — Laborwerte

## Struktur

```
heilungsplan/
├── README.md
├── BEDIENUNGSANLEITUNG.md
├── HEILUNGSPLAN_V3.html
├── dynamic_filler.py
├── generate_heilungsplan_pdf.py
├── filler_content.json
└── docs/
    ├── TEMPLATE_PLAN_V3.md
    ├── DYNAMIC_FILLER_FIX.md
    └── ...
```
