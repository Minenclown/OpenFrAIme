# WeasyPrint PDF Generierung - Technische Dokumentation

## Überblick

WeasyPrint ist ein Python-basiertes Tool das HTML/CSS nach PDF konvertiert. Es nutzt:
- **Pango** für Text-Rendering
- **Cairo** für 2D-Grafiken  
- **Fontconfig** für Schriftarten

## Wichtigste CSS-Features

### Unterstützt
- CSS Paged Media Module Level 3 (page breaks, @page, headers/footers)
- Flexbox Level 1 (eingeschränkt - see Bugs)
- CSS Text Module Level 3/4 (hyphens, overflow-wrap)
- CSS Fonts Module Level 3
- CSS Generated Content for Paged Media Module (Bookmarks, running elements)

### NICHT unterstützt oder fehlerhaft
- `align-items: stretch` in Flexbox - **BUGGY**
- `line-break` und `word-break` properties
- `text-wrap` (CSS Text Level 4)
- WOFF und WOFF2 Font-Formate
- Interaktive Pseudo-Klassen (`:hover`, `:focus`, etc.)

## Kritische Bugs und Limitierungen

### 1. Flexbox `align-items: stretch` Bug

**Problem:** WeasyPrint's Flexbox-Implementierung ist "not deeply tested" und `align-items: stretch` funktioniert NICHT wie erwartet.

**Symptom:** Wenn man `display: flex` mit `align-items: stretch` (default) verwendet, werden die Kinder NICHT vertikal gestreckt. Stattdessen wird die Höhe durch den Content bestimmt.

**Beispiel das NICHT funktioniert:**
```css
.container {
  display: flex;
  align-items: stretch;  /* Default - funktioniert NICHT in WeasyPrint */
  height: 100%;
}
.item {
  /* Diese Höhe wird NICHT gestreckt */
}
```

**Workaround:** Explizite Höhe auf Kind-Elemente setzen ODER Flexbox nur für horizontale Anordnung nutzen und vertikales Flow dem Block-Layout überlassen.

### 2. Flexbox mit `height: 100%` Bug

**Problem:** Wenn ein Flex-Container `height: 100%` hat, strecken sich die Kinder nicht automatisch.

**Workaround:** 
```css
.container {
  display: flex;
  flex-direction: column;  /* Vertikale Richtung */
  height: 100%;
}
.child {
  flex: 1;  /* Optional - für gleiche Höhe */
}
```

### 3. Explizite Page-Breaks

**Funktioniert:**
```css
.page-break {
  page-break-before: always;
}
```

**Funktioniert NICHT zuverlässig:**
- `page-break-inside: avoid` bei komplexen Layouts
- Automatische Verteilung von Content auf Seiten

## Seitenlayout richtig gemacht

### FALSCH (horizontales Strecken):
```css
body {
  display: flex;  /* Verursacht Probleme */
  align-items: stretch;
}
.column {
  flex: 1;  /* Wird horizontal gestreckt aber vertikal NICHT ausgefüllt */
}
```

### RICHTIG (natürliches vertikales Flow):
```css
body {
  width: 210mm;  /* A4 Breite */
  /* Kein display:flex auf body */
  /* Content fließt natürlish von oben nach unten */
}
.columns {
  display: flex;
  gap: 10px;
}
.column {
  flex: 1;
  /* Kinder haben natürliche Höhe, Columns werden so hoch wie nötig */
}
```

## PDF-Seitennutzung optimieren

### Prinzip
- **Breite:** FEST (A4 = 210mm)
- **Höhe:** WÄCHST natürlich nach unten

### Content fließt vertikal:
```
Seite 1 (A4)
┌─────────────────────────┐
│ Content oben            │
│                         │
│ Content wächst          │
│ nach unten...           │
│                         │
│ Content wächst          │
│ weiter...               │
├─Page Break──────────────┤
Seite 2
┌─────────────────────────┐
│ Neuer Content           │
│                         │
│ ...                     │
└─────────────────────────┘
```

### Niemals:
- `height: 277mm` oder ähnliches aufbody/seiten
- `align-items: stretch` um Seiten zu füllen
- Flexbox mit `height: 100%` Parent

## Page Break Kontrolle

### Zuverlässig:
```css
.page-break {
  page-break-before: always;
}
```

### für Zusammengehörige Blöcke:
```css
.keep-together {
  page-break-inside: avoid;
}
```

### orphans/widows (Minimum Zeilen vor/nach Page Break):
```css
p {
  orphans: 3;
  widows: 3;
}
```

## Schriften

### System-Schriften (Linux):
```bash
fc-list  # Verfügbare Schriften anzeigen
```

### Eigene Schriften einbetten:
```css
@font-face {
  font-family: 'MeineSchrift';
  src: url('fonts/MeineSchrift.ttf');
}
```

### Google Fonts (funktioniert):
```html
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
```

## Debugging

### PDF Text Extraktion:
```python
from pdfminer.high_level import extract_text
text = extract_text('output.pdf')
print(text)
```

### Seiten zählen:
```python
import pdfplumber
with pdfplumber.open('output.pdf') as pdf:
    print(f'Seiten: {len(pdf.pages)}')
    for i, page in enumerate(pdf.pages):
        lines = page.extract_text()
        print(f'Seite {i+1}: {len(lines.split())} Wörter')
```

## Typische Fehler

| Problem | Ursache | Lösung |
|---------|---------|--------|
| Content horizontal gestreckt | Flexbox align-items: stretch Bug | Flexbox nur für horizontale Items, nicht für vertikales Layout |
| Seiten bleiben leer | `height: 100%` oder künstliche Höhen | Natürliches Flow, keine expliziten Höhen |
| Page Break mitten in Section | `page-break-inside: avoid` nicht gesetzt | `.keep-together { page-break-inside: avoid }` |
| Schriften fehlen | WOFF/WOFF2 verwendet | TTF oder OTF verwenden |

## Weiterführende Links

- Offizielle Doku: https://doc.courtbouillon.org/weasyprint/
- WeasyPrint Test Suite: http://test.weasyprint.org/
- CSS Paged Media Spec: https://www.w3.org/TR/css-page-3/
- Flexbox Spec: https://www.w3.org/TR/css-flexbox-1/

---

Erstellt: 2026-04-03
