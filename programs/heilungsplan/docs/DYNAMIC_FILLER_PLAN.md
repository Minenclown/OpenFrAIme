# DYNAMIC_FILLER_PLAN — Dynamische Platz-Füllung mit KB-Wissen

**Datum:** 03.04.2026
**Version:** 1.0 (Plan)
**Status:** TECHNISCH UMsetzbar
**Zweck:** Leerfläche auf Heilungsplan-Seiten automatisch mit relevanten KB-Artikeln füllen

---

## 1. Algorithmus

### 1.1 Trigger-Bedingung

```
WENN verfügbarer_platz > 20% der Seitenfläche:
    DANN DYNAMIC_FILLER aktivieren
```

**Berechnung:**
```python
# Pseudocode
seiten_hoehe = 297  # A4 in mm (oder px bei HTML)
belegte_hoehe = summiere_alle_element_hoehen()
verfuegbarer_platz = seiten_hoehe - belegte_hoehe - randabstand
fuelle_flaeche = (verfuegbarer_platz / seiten_hoehe) * 100

if fuelle_flaeche > 20:
    aktiviere_filler()
```

### 1.2 Relevanz-Bestimmung

KB-Artikel sind "relevant" wenn:
1. **Parameter-Match:** Artikel enthält Parameter die auf der Seite vorkommen
2. **Kategorie-Match:** Artikel-Tags stimmen mit Seiten-Typ überein
3. **Patienten-Kontext:** Passt zu Historie/Chronik des Patienten

```python
relevanz_score = 0
if seite enthaelt_parameter("LDL"):
    relevanz_score += kb_artikel.enthaelt("LDL") * 3
    relevanz_score += kb_artikel.enthaelt("Cholesterin") * 2
if seite.typ == "Ernaehrung":
    relevanz_score += kb_artikel.tag == "Ernaehrung" * 4
    relevanz_score += kb_artikel.enthaelt("Rezept") * 2
```

### 1.3 Füll-Reihenfolge

```
1. Höchste Relevanz zuerst
2. Bei Gleichstand: kürzere Artikel zuerst (platzsparender)
3. Maximal 3 Füller pro Seite (Lesbarkeit)
4. Stop wenn < 50px verbleiben
```

---

## 2. Content-Typen

### 2.1 Füller-Kategorien

| Typ | Länge | Beispiel |
|-----|-------|----------|
| **Factoid** | 50-80 Zeichen | "LDL > 160mg/dl verdoppelt das Risiko für Herzinfarkt" |
| **Quick-Tip** | 60-120 Zeichen | "Knoblauch senkt LDL auf natürliche Weise" |
| **Studien-Highlight** | 80-150 Zeichen | "Studie (2024): Omega-3 senkt Triglyceride um 25%" |
| **KB-Referenz** | 40-100 Zeichen | "Mehr: -> KB#Atherosklerose_Leitfaden" |
| **Nährwert-Info** | 50-120 Zeichen | "100g Haferflocken: 13g Protein, 55g Kohlenhydrate" |

### 2.2 Content-Struktur (JSON)

```json
{
  "filler_id": "LDL_FACT_001",
  "typ": "factoid",
  "kategorie": "blutwerte",
  "parameter_related": ["LDL", "Cholesterin"],
  "seiten_typen": ["seite_1", "seite_2"],
  "inhalt": "LDL > 160mg/dl verdoppelt das Herzinfarkt-Risiko",
  "laenge_zeichen": 52,
  "quelle": "DGE Leitlinien 2024"
}
```

---

## 3. Seiten-spezifische Füller

### 3.1 Zuordnung

| Seite | Primäre Füller-Typen | Sekundäre Füller |
|-------|---------------------|------------------|
| **Seite 1** (Blutwerte-Übersicht) | Gesundheits-Facts, Statistiken | Quick-Tips, KB-Referenzen |
| **Seite 2** (Parameter-Details) | Parameter-spezifische Tips | Studien-Highlights |
| **Seite 3** (Ernährung) | Nährwertinfos, Rezept-Tips | Quick-Tips |
| **Seite 4** (Supplementierung) | Wechselwirkungs-Hinweise | Einnahme-Tips |
| **Seite 5** (Zeitplan) | Tagesablauf-Tips | — |
| **Seite N** (sonstige) | Allgemeine Gesundheits-Tips | Parameter-unabhängig |

### 3.2 Füller-Beispiele pro Seite

**Seite 1 — Blutwerte:**
```
┌────────────────────────────────────────┐
│ 💡 Wussten Sie schon?                  │
│ LDL > 160mg/dl verdoppelt das         │
│ Herzinfarkt-Risiko.                   │
│                                        │
│ 📊 Studie: Omega-3 senkt Triglyceride  │
│ um bis zu 25%.                        │
└────────────────────────────────────────┘
```

**Seite 2 — Parameter LDL:**
```
┌────────────────────────────────────────┐
│ 🍎 Top-Lebensmittel für LDL:          │
│ • Haferflocken (β-Glucan bindet LDL)  │
│ • Walnüsse (1 Handvoll/Tag)          │
│ • Olivenöl (kaltgepresst)            │
└────────────────────────────────────────┘
```

**Seite 3 — Ernährung:**
```
┌────────────────────────────────────────┐
│ 🥑 Nährwert-Tipp:                     │
│ Avocado: 15g Fett, 2g Protein,        │
│ reich an Kalium und Vitamin E         │
└────────────────────────────────────────┘
```

---

## 4. Template-Variablen

### 4.1 Neue Variablen

```
{{DYNAMIC_FILLER}}           # Vollständiger Füller-Block
{{DYNAMIC_FILLER:type}}      # Nur bestimmter Typ (factoid|tip|studie)
{{DYNAMIC_FILLER:seite_1}}   # Seitenspezifisch
{{DYNAMIC_FILLER:count:3}}   # Maximal 3 Füller
{{DYNAMIC_FILLER:min_space}}  # Nur wenn mindestens X% Platz
```

### 4.2 CSS-Klassen für Platzhalter

```html
<!-- Vor dem Render (im Template) -->
<div class="dynamic-filler" data-seite="1" data-max-items="3">
  <!-- Wird serverseitig mit Füller gefüllt -->
</div>

<!-- Nach dem Render (im HTML-Output) -->
<div class="dynamic-filler filled">
  <div class="filler-item factoid">...</div>
  <div class="filler-item quick-tip">...</div>
</div>
```

### 4.3 Freiraum-Berechnung

```python
def berechne_verfuegbaren_platz(seiten_nummer, html_content):
    """Berechnet freien Platz auf einer Seite in Pixeln."""
    
    seiten_hoehe_mm = 297  # A4
    seiten_hoehe_px = int(seiten_hoehe_mm * 3.78)  # ~1123px bei 96dpi
    
    rand_oben = 20  # mm
    rand_unten = 20  # mm
    nutzbar_hoehe = seiten_hoehe_mm - rand_oben - rand_unten
    
    # Alle Element-Höhen summieren
    belegte_hoehen = sum(
        element.berechne_hoehe() 
        for element in html_content
    )
    
    verfuegbar = nutzbar_hoehe - belegte_hoehen
    
    # Als Prozent
    verfuegbar_prozent = (verfuegbar / nutzbar_hoehe) * 100
    
    return {
        'mm': verfuegbar,
        'px': int(verfuegbar * 3.78),
        'prozent': verfuegbar_prozent
    }
```

---

## 5. KB-Integration

### 5.1 Knowledge Base Struktur

```
Knowledge Base/
├── Gesundheit/
│   ├── Blutwerte/
│   │   ├── LDL/
│   │   │   ├── facts.json      # 50-200 Zeichen Fakten
│   │   │   ├── tips.json       # Quick-Tips
│   │   │   └── studien.json    # Studien-Highlights
│   │   ├── HDL/
│   │   └── ...
│   ├── Ernaehrung/
│   │   ├── lebensmittel.json
│   │   └── nahrwertinfos.json
│   └── Supplemente/
│       └── wechselwirkungen.json
└── Patienten/[PATIENT_ID]/
    └── praeferenzen_filler.json  # Patientenspezifische Füller
```

### 5.2 KB-API-Erweiterung

```python
# Neue KB-Methode
def get_dynamic_filler(seiten_typ, parameter_liste, min_platz_mm=50):
    """
    Holt passende Füller für eine Seite.
    
    Args:
        seiten_typ: 1-5 oder spezieller Typ
        parameter_liste: Liste der Parameter auf der Seite
        min_platz_mm: Mindestplatzbedarf
    
    Returns:
        List[FillerItem] - max 3 passende Füller
    """
    
    # 1. Alle potentiellen Füller laden
    alle_filler = kb.query(
        typ=['factoid', 'quick-tip', 'studie', 'referenz'],
        seiten_typen_enthält=seiten_typ
    )
    
    # 2. Nach Parameter-Match filtern & score
    scored = []
    for filler in alle_filler:
        score = 0
        for param in parameter_liste:
            if param in filler.parameter:
                score += 3
        if score > 0:
            scored.append((score, len(filler.inhalt), filler))
    
    # 3. Sortieren: höchster Score, dann kürzester Inhalt
    scored.sort(key=lambda x: (-x[0], x[1]))
    
    # 4. Max 3 zurückgeben
    return [item[2] for item in scored[:3]]
```

---

## 6. Implementierung: Schritt-für-Schritt

### Phase 1: Daten-Struktur (1 Tag)
```
1. Erstelle Ordner: kb/filler/
2. Definiere JSON-Schema für Filler-Items
3. Erstelle 20 Beispiel-Füller pro Kategorie
```

### Phase 2: KB-Integration (1 Tag)
```
1. Implementiere kb.get_filler() Methode
2. Parameter-Matching Algorithmus
3. Seiten-Typ Zuordnung
```

### Phase 3: Template-Integration (1 Tag)
```
1. Template-Variable {{DYNAMIC_FILLER}} definieren
2. CSS-Klassen .dynamic-filler implementieren
3. Freiraum-Berechnung einbauen
```

### Phase 4: PDF-Generation (1 Tag)
```
1. Füller in HTML rendern
2. Seitenumbruch-Logik anpassen
3. Test mit verschiedenen Füllständen
```

---

## 7. Beispiel: Render-Ablauf

```
INPUT:  Heilungsplan mit 15% leerer Fläche auf Seite 2
        Parameter auf Seite 2: [LDL, HbA1c]

STEP 1: berechne_verfuegbaren_platz(seite=2)
        → 45mm verfügbar (15% von ~250mm)

STEP 2: WENN 45mm > 20% (50mm) → NEIN
        → ABER: wir füllen ab 30mm wenn Inhalt passt

STEP 3: get_dynamic_filler(seiten_typ=2, parameter=[LDL, HbA1c])
        → gefunden: [LDL_FACT_001, HbA1c_TIP_003, OMEGA3_STUDIE]

STEP 4: HTML rendern:
        <div class="dynamic-filler">
          <div class="filler factoid">LDL > 160 verdoppelt Risiko</div>
          <div class="filler quick-tip">Knoblauch senkt LDL natürlich</div>
        </div>

STEP 5: PDF generieren mit Füller-Block
```

---

## 8. Technische Randbedingungen

| Aspekt | Wert | Anmerkung |
|--------|------|-----------|
| **Schwellenwert** | 20% Freiraum | Konfigurierbar |
| **Min-Füller-Größe** | 30mm Höhe | Passt in Lücken |
| **Max-Füller/Seite** | 3 Stück | Lesbarkeit |
| **Max-Zeichen/Füller** | 200 | Umsonst nicht mehr |
| **Min-Zeichen/Füller** | 40 | Nicht zu kurz |

---

## 9. Konfigurations-Datei

```yaml
# config/dynamic_filler.yaml
schwellenwert_prozent: 20
max_fueller_pro_seite: 3
min_platz_mm: 30
filler_order:
  - typ: factoid
    prioritaet: 1
  - typ: quick-tip
    prioritaet: 2
  - typ: studie
    prioritaet: 3
seiten_konfiguration:
  seite_1:
    kategorien: [gesundheit_facts, statistiken]
    parameter_filter: false
  seite_2:
    kategorien: [parameter_tips, studien]
    parameter_filter: true
  seite_3:
    kategorien: [ernaehrung, nahrwertinfos]
    parameter_filter: false
```

---

## 10. Todo-Liste (für Implementierung)

- [ ] JSON-Schema für Filler definieren
- [ ] Ordner-Struktur in KB erstellen
- [ ] 50 Beispiel-Füller erstellen
- [ ] `kb.get_dynamic_filler()` implementieren
- [ ] `berechne_verfuegbaren_platz()` implementieren
- [ ] Template-Variable in Generator einbauen
- [ ] CSS-Styling für .dynamic-filler
- [ ] End-to-End Test
- [ ] Konfiguration YAML erstellen

---

**Status:** Plan fertig — technisch umsetzbar
**Nächster Schritt:** Implementierung Phase 1 starten
