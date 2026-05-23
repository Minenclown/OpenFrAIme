# DYNAMIC_FILLER_FIX — Überlauf-Problem beheben

**Datum:** 03.04.2026
**Version:** 1.0
**Status:** FIX-PLAN für Softaware
**Priorität:** HOCH

---

## Problem-Analyse

### Aktuelle Situation
1. `generate_heilungsplan_pdf.py` rendert HTML → PDF
2. `dynamic_filler.py` existiert (kann Füller generieren)
3. HTML-Template hat **hartcodierte Füller** (statisch, nicht dynamisch)
4. **Keine Integration** zwischen Generator und DynamicFiller

### Symptome
- Leerer Platz zwischen Abschnitten
- Füller werden nicht korrekt abgeschnitten
- Füller-Überlauf auf falsche Seiten

---

## Fix-Plan: 2 Optionen

### Option A — Lazy Loading (EMPFOHLEN)

**Prinzip:** Erst rendern, dann messen, dann füllen.

```
┌─────────────────────────────────────────────────────┐
│ SCHRITT 1: Haupt-Template OHNE Füller rendern       │
│           → PDF/HTML generieren                     │
│                                                     │
│ SCHRITT 2: Seiten-Höhe messen                       │
│           → Belegte Höhe vs. verfügbare Höhe       │
│                                                     │
│ SCHRITT 3: Verfügbaren Platz berechnen            │
│           → max. Füller-Zeilen = floor(platz / zeilenhoehe) │
│                                                     │
│ SCHRITT 4: Füller DYNAMISCH einfügen               │
│           → DynamicFiller.get_filler_html()         │
│           → Rest auf nächste Seite verteilen        │
└─────────────────────────────────────────────────────┘
```

#### Implementierung in `generate_heilungsplan_pdf.py`:

```python
from dynamic_filler import DynamicFiller

# --- NEUE FUNKTION ---
def calculate_available_space(html_content: str, seite_nummer: int) -> dict:
    """
    Berechnet verfügbaren Platz auf einer Seite.
    
    Returns:
        {
            'available_mm': float,      # Verfügbar in mm
            'available_px': int,         # Verfügbar in Pixel
            'max_filler_lines': int,     # Max Füller-Zeilen
            'should_fill': bool          # Ob Füller eingefügt werden sollen
        }
    """
    # A4 Seiten-Höhe in mm
    SEITEN_HOEHE_MM = 297
    RAND_OBEN = 20
    RAND_UNTEN = 20
    NUTZBAR_HOEHE = SEITEN_HOEHE_MM - RAND_OBEN - RAND_UNTEN  # ~257mm
    
    # Füller-Zeilen-Höhe schätzen (abhängig vom Content)
    # Annahme: 1 Füller-Zeile ≈ 15mm
    FUELLER_ZEILEN_HOEHE_MM = 15
    MIN_PLATZ_MM = 30  # Mindest-Platz für 1 Füller
    
    # HACK: Simuliere belegte Höhe basierend auf Content-Länge
    # In echtem System: HTML parsen und Höhen summieren
    belegte_hoehe_schaetzung = schätze_belegte_hoehe(html_content)
    
    verfuegbar_mm = NUTZBAR_HOEHE - belegte_hoehe_schaetzung
    max_zeilen = max(0, int((verfuegbar_mm - MIN_PLATZ_MM) / FUELLER_ZEILEN_HOEHE_MM))
    
    return {
        'available_mm': max(0, verfuegbar_mm),
        'available_px': int(max(0, verfuegbar_mm) * 3.78),
        'max_filler_lines': min(max_zeilen, 3),  # Max 3 Füller
        'should_fill': verfuegbar_mm >= MIN_PLATZ_MM
    }


def schätze_belegte_hoehe(html_content: str) -> float:
    """
    Schätzt belegte Höhe basierend auf Content.
    Echte Implementierung: HTML parsen mit beautifulsoup4.
    """
    # Zähle Absätze, Tabellen, Listen
    absätze = html_content.count('<p') + html_content.count('<tr')
    listen = html_content.count('<li')
    
    # Schätzung: 1 Absatz ≈ 10mm, 1 Listen-Item ≈ 8mm
    return (absätze * 10) + (listen * 8)


def fill_page_with_dynamic_content(html_content: str, seite: int, parameter: list) -> str:
    """
    Fügt dynamische Füller in HTML ein.
    
    Args:
        html_content: HTML ohne Füller
        seite: Seitennummer (1-5)
        parameter: Patientenparameter für Matching
    
    Returns:
        HTML mit dynamischen Füllern
    """
    # Verfügbaren Platz berechnen
    space_info = calculate_available_space(html_content, seite)
    
    if not space_info['should_fill']:
        return html_content  # Kein Platz für Füller
    
    # DynamicFiller verwenden
    filler = DynamicFiller()
    filler_html = filler.get_filler_html(
        seite=seite,
        parameter=parameter,
        max_items=space_info['max_filler_lines']
    )
    
    # Füller an passender Stelle einfügen (vor </body> oder in Füller-Container)
    filler_container = f'<div class="dynamic-filler-container">{filler_html}</div>'
    
    # Im HTML suchen wo Füller-Container hin soll
    if '<!-- DYNAMIC_FILLER_PLACEHOLDER -->' in html_content:
        return html_content.replace(
            '<!-- DYNAMIC_FILLER_PLACEHOLDER -->',
            filler_container
        )
    
    # Fallback: Vor </body> einfügen
    return html_content.replace('</body>', f'{filler_container}</body>')


# --- ANPASSUNG in main() ---
def main():
    # ... bestehender Code ...
    
    # Statt direkt HTML → PDF:
    # 1. HTML mit Platzhalter rendern
    html_content = render_html_without_filler(patient_data)
    
    # 2. Für jede Seite: Füller dynamisch einfügen
    for seite in [1, 2, 3, 4, 5]:
        parameter = patient_data.get('parameter', [])
        html_content = fill_page_with_dynamic_content(
            html_content, seite, parameter
        )
    
    # 3. HTML speichern und PDF generieren
    with open(HTML_FILE, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    # ... PDF-Generierung ...
```

---

### Option B — CSS-basiert

**Prinzip:** CSS übernimmt das Overflow-Handling.

#### CSS-Änderungen:

```css
/* NEU: Dynamic Filler Container */
.dynamic-filler-container {
    /* Verhindert Überlauf */
    max-height: 200px;  /* Maximal 3 Füller à ~60px */
    overflow: hidden;
    
    /* Flexibles Grid */
    display: flex;
    flex-direction: column;
    gap: 8px;
    
    /* Seiten-Container */
    page-break-inside: avoid;
    break-inside: avoid;
}

/* Füller Items */
.filler-item {
    /* Inline-Styles aus dynamic_filler.py beibehalten */
    margin: 0;
    padding: 4px 8px;
}

/* Overflow-Behandlung */
.filler-overflow {
    display: none;  /* Überschüssige Füller verstecken */
}

/* Alternative: Nur sichtbare Füller zeigen */
.filler-item:nth-child(n+4) {
    display: none;  /* Mehr als 3 Füller ausblenden */
}
```

#### HTML-Änderungen:

```html
<!-- ALT: Hartcodierte Füller -->
<div class="filler-section">
    <div class="filler-item">💡 Füller 1</div>
    <div class="filler-item">💡 Füller 2</div>
    <div class="filler-item">💡 Füller 3</div>
    <div class="filler-item">💡 Füller 4</div>  <!-- Überlauf! -->
</div>

<!-- NEU: Platzhalter für dynamische Füller -->
<div class="dynamic-filler-container" data-seite="1" data-max-items="3">
    <!-- Wird serverseitig durch dynamic_filler.py gefüllt -->
    <!-- DYNAMIC_FILLER_PLACEHOLDER -->
</div>
```

---

## Platz-Berechnungs-Algorithmus

### HACK: Rough Space-Calculation

```python
def berechne_platz():
    """
    Vereinfachte Platz-Berechnung für PDF-Seiten.
    
    A4: 210mm x 297mm
    Ränder: 20mm oben/unten, 15mm links/rechts
    Nutzbare Fläche: 180mm x 257mm
    """
    
    # Konstanten
    SEITEN_HOEHE = 297  # mm
    RAND_OBEN = 20       # mm
    RAND_UNTEN = 20      # mm
    NUTZBARE_HOEHE = SEITEN_HOEHE - RAND_OBEN - RAND_UNTEN  # 257mm
    
    # Durchschnittliche Element-Höhen (geschätzt)
    TABELLEN_ZEILE_HOEHE = 8    # mm
    ABSATZ_HOEHE = 10           # mm
    LISTEN_PUNKT_HOEHE = 7      # mm
    FUELLER_HOEHE = 15          # mm
    
    # Belegte Höhe berechnen
    def schätze_hoehe(html):
        höhe = 0
        höhe += html.count('<tr') * TABELLEN_ZEILE_HOEHE
        höhe += html.count('<p>') * ABSATZ_HOEHE
        höhe += html.count('<li') * LISTEN_PUNKT_HOEHE
        return höhe
    
    belegte = schätze_hoehe(html)
    verfügbar = NUTZBARE_HOEHE - belegte
    
    # Maximale Füller-Zeilen
    max_füller = max(0, int((verfügbar - 30) / FUELLER_HOEHE))  # 30mm Mindest-Platz
    
    return {
        'verfügbar_mm': verfügbar,
        'max_füller': min(max_füller, 3),
        'füller_einfügen': verfügbar >= 30
    }
```

---

## Schritt-für-Schritt Anleitung für Softaware

### Phase 1: HTML-Template anpassen

**Datei:** `HEILUNGSPLAN.html` (oder V3-Variante)

1. Hartcodierte Füller entfernen
2. Platzhalter einfügen

```html
<!-- VORHER: Hartcodierte Füller -->
<div class="filler-section">
  <div class="factoid">💡 LDL > 160 verdoppelt Risiko</div>
  <div class="tip">🍎 Knoblauch senkt LDL</div>
</div>

<!-- NACHHER: Dynamischer Platzhalter -->
<div class="dynamic-filler-container" id="filler-seite-1">
  <!-- DYNAMIC_FILLER_PLACEHOLDER -->
</div>
```

### Phase 2: `generate_heilungsplan_pdf.py` anpassen

**NEUE IMPORTS:**
```python
import sys
from pathlib import Path
import fitz

# Dynamic Filler Import
sys.path.insert(0, str(Path(__file__).parent / 'TEST'))
from dynamic_filler import DynamicFiller
```

**NEUE FUNKTIONEN:**
```python
def berechne_verfuegbaren_platz(html_content: str) -> dict:
    """Berechnet verfügbaren Platz auf der Seite."""
    # Siehe Algorithmus oben
    pass

def fuege_fueller_ein(html_content: str, seite: int, parameter: list) -> str:
    """Fügt dynamische Füller ein."""
    space = berechne_verfuegbaren_platz(html_content)
    
    if not space['füller_einfügen']:
        return html_content
    
    filler = DynamicFiller()
    filler_html = filler.get_filler_html(
        seite=seite,
        parameter=parameter,
        max_items=space['max_füller']
    )
    
    # In Platzhalter einfügen
    placeholder = f'<!-- DYNAMIC_FILLER_PLACEHOLDER seite="{seite}" -->'
    return html_content.replace(placeholder, filler_html)
```

**ANPASSUNG in `main()`:**
```python
def main():
    # ... HTML generieren (OHNE Füller) ...
    html_content = generiere_html(patient_data)
    
    # FÜR JEDE SEITE: Füller dynamisch einfügen
    for seite in [1, 2, 3, 4, 5]:
        parameter = patient_data.get('parameter', [])
        html_content = fuege_fueller_ein(html_content, seite, parameter)
    
    # HTML speichern
    with open(HTML_FILE, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    # PDF generieren
    # ... bestehender Code ...
```

### Phase 3: CSS für Overflow-Handling

**Datei:** Inline im HTML oder separate CSS-Datei

```css
.dynamic-filler-container {
    page-break-inside: avoid;
    break-inside: avoid;
    overflow: hidden;
    max-height: 50mm;  /* Max 3 Füller à ~15mm */
}

.filler-item {
    /* Nicht mehr als 3 Items anzeigen */
}

.filler-item:nth-child(n+4) {
    display: none !important;  /* 4+ ausblenden */
}
```

---

## Test-Szenarien

### Test 1: Wenig Platz (Volle Seite)
```
Eingabe:  Seite mit viel Content (>250mm belegt)
Erwartet: 0 Füller eingefügt
```

### Test 2: Mittel Platz (Normale Seite)
```
Eingabe:  Seite mit normalem Content (~200mm belegt)
Erwartet: 3 Füller eingefügt
```

### Test 3: Viel Platz (Leere Seite)
```
Eingabe:  Seite mit wenig Content (<150mm belegt)
Erwartet: 3 Füller, Rest auf nächste Seite
```

### Test 4: Parameter-Matching
```
Eingabe:  Patient mit LDL=185, HDL=38
Erwartet: Füller mit LDL/HDL-Relevanz zuerst
```

---

## Datei-Änderungen Zusammenfassung

| Datei | Änderung | Aufwand |
|-------|----------|---------|
| `generate_heilungsplan_pdf.py` | DynamicFiller import + Platz-Berechnung | MEDIUM |
| `HEILUNGSPLAN.html` | Platzhalter statt hartcodierte Füller | KLEIN |
| `dynamic_filler.py` | Keine Änderung nötig | — |
| CSS | overflow/break-inside Regeln | KLEIN |

---

## Abschluss-Kriterien

- [ ] HTML hat keinen hartcodierten Füller mehr
- [ ] `generate_heilungsplan_pdf.py` ruft `DynamicFiller` auf
- [ ] Platz-Berechnung findet statt (auch wenn vereinfacht)
- [ ] Max 3 Füller pro Seite
- [ ] Überlauf wird abgeschnitten (CSS + Logik)
- [ ] PDF-Generierung funktioniert ohne Fehler

---

**Fix-Plan erstellt:** 03.04.2026
**Für Softaware zur Implementierung bereit**
