# Heilungsplan — Bedienungsanleitung

## Überblick

Der Heilungsplan-Generator erstellt personalisierte PDF-Heilungspläne basierend auf Laborwerten. Er enthält:

- Blutwerte-Übersicht
- Parameter-Erklärungen
- Konkrete Handlungsempfehlungen
- Ernährungsgrundlagen
- Supplement-Phasenplan
- Dynamische Wissensfüller aus der KB

## Seitenstruktur

| Seite | Inhalt |
|-------|--------|
| 1 | Header + Blutwerte-Tabelle + "Was ist was?" |
| 2 | 6 Parameter-Karten (LDL, B12, HbA1c, HDL, RDW + Füller) |
| 3 | Ernährungsgrundlagen |
| 4 | Supplement-Phasenplan + Wochenplan |
| 5 | Tagesplan + Wichtige Werte im Auge behalten |
| 6 | Nächster Termin + Footer |

## Template-Variablen

Im HTML-Template können folgende Variablen ersetzt werden:

### Laborwerte
```html
{{LDL_WERT}}      <!-- z.B. "157" -->
{{LDL_EINHEIT}}   <!-- z.B. "mg/dl" -->
{{LDL_ZIEL}}      <!-- z.B. "< 130" -->
{{HDL_WERT}}      <!-- z.B. "43" -->
{{B12_WERT}}      <!-- z.B. "264" -->
{{HbA1c_WERT}}    <!-- z.B. "5.7" -->
{{RDW_WERT}}      <!-- z.B. "14.4" -->
```

### Patienteninfos
```html
{{PATIENT_NAME}}  <!-- Patientenname -->
{{ARZT_NAME}}     <!-- Arztname -->
{{DATUM}}         <!-- Laboranalyse-Datum -->
```

### Bedingte Anzeige
```html
{{#if LDL_ERHOEHT}} ... {{/if}}
{{#if B12_ZU_NIEDRIG}} ... {{/if}}
```

## Dynamic Filler System

Der Dynamic Filler fügt automatisch relevante Wissensinhalte ein, wenn Platz verfügbar ist.

### Funktionsweise
1. HTML wird ohne Füller gerendert
2. Verfügbarer Platz wird berechnet (A4: 257mm nutzbar)
3. Wenn ≥20mm frei: Füller werden eingefügt
4. Max 3 Füller pro Seite

### Parameter-Matching
Füller werden basierend auf Patientenparametern gefiltert:
- LDL → Füller über Cholesterin, Herzgesundheit
- B12 → Füller über Energie, Nerven
- HbA1c → Füller über Blutzucker, Diabetes-Prävention

### Eigene Füller hinzufügen

In `filler_content.json`:
```json
{
  "seite1_blutwerte": [
    {
      "id": "f001",
      "typ": "factoid",
      "inhalt": "LDL > 160 mg/dl verdoppelt Herzinfarkt-Risiko",
      "quelle": "DGE 2024",
      "parameter_related": ["LDL"]
    }
  ]
}
```

**Typen:**
- `factoid` — Kurze Fakten
- `tip` — Praktische Tipps
- `studie` — Studienergebnisse
- `referenz` — Quellenangaben
- `nahrwert` — Nährwertinfos

## PDF generieren

### Python Script
```bash
cd ~/.openfraime/programs/heilungsplan
python3 generate_heilungsplan_pdf.py
```

### Direkt mit WeasyPrint
```python
from weasyprint import HTML
HTML(filename='HEILUNGSPLAN_V3.html').write_pdf('output.pdf')
```

## Troubleshooting

### PDF zu groß
- Prüfe `filler_content.json` auf zu lange Texte
- Reduziere `max_items` in `dynamic_filler.py`

### Füller werden nicht eingefügt
- Prüfe ob genug Platz vorhanden (`berechne_verfuegbaren_platz()`)
- Füller-Schwelle ist 20mm

### Seitenumbruch falsch
- CSS `page-break-inside: avoid` prüfen
- Bei Problemen: `page-break-before: always` setzen

## Entwicklung

### Phase 1: Datenstruktur
- `filler_content.json` erstellen
- 40+ Füller für alle Seiten

### Phase 2: Python-Logik
- `dynamic_filler.py` — DynamicFiller Klasse
- Parameter-Matching-Algorithmus

### Phase 3: Template
- `HEILUNGSPLAN_V3.html` mit Platzhaltern
- CSS für alle Komponenten

### Phase 4: PDF-Generation
- `generate_heilungsplan_pdf.py`
- Lazy Loading Integration

## Dateistruktur

```
heilungsplan/
├── README.md                    # Quick Start
├── BEDIENUNGSANLEITUNG.md       # Diese Datei
├── HEILUNGSPLAN_V3.html         # Haupt-Template
├── dynamic_filler.py             # Füller-Logik
├── generate_heilungsplan_pdf.py  # PDF-Generator
├── filler_content.json           # Wissensdatenbank
└── docs/                        # Entwickler-Dokumentation
    ├── TEMPLATE_PLAN_V3.md
    ├── DYNAMIC_FILLER_FIX.md
    └── ...
```
