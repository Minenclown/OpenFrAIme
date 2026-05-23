# WeasyPrint CSS-Anpassung für Heilungsplan

## Problem

### Horizontales Strecken statt vertikaler Flow

Beim Rendern von HTML zu PDF mit WeasyPrint wurde der Content horizontal gestreckt statt vertikal zu fließen.

**Ursache:**
```css
.two-col { 
  display: grid; 
  /* default: align-items: stretch */
}
```

In CSS Flexbox und Grid ist `align-items: stretch` der Default-Wert. Das bedeutet:
- Flex/Grid-Items werden so hoch wie ihr Container
- Ihr Content wird horizontal gestreckt um die verfügbare Breite auszufüllen
- In WeasyPrint/Paged Media wird die Seite als Container behandelt

**Ergebnis:**
- Content wird nicht vertikal nach unten fortgesetzt
- Stattdessen wird er horizontal ausgedehnt
- Seitenumbrüche geschehen frühzeitig weil der Content "zu groß" ist

## Lösung

### Option 1: align-items: flex-start

```css
.two-col { 
  display: flex; 
  flex-wrap: wrap;
  align-items: flex-start;  /* NICHT stretch */
  gap: 8px;
}
```

**Vorteil:** Content fließt vertikal, Höhe passt sich an Content an
**Nachteil:** Kann zu ungleichmäßigen Spaltenhöhen führen

### Option 2: Block-Layout (empfohlen für Heilungsplan)

Für komplexe Dokumente mit variablen Content-Mengen ist reines Block-Layout am zuverlässigsten:

```css
/* Keine Flexbox, keine Grid */
.content-container {
  display: block;
}

/* Für nebeneinanderliegende Elemente: */
.inline-box {
  display: inline-block;
  vertical-align: top;
  width: 48%;
}
```

### Option 3: Explizite Höhe mit min-height

```css
.two-col { 
  display: flex; 
  align-items: stretch;
}
.col { 
  min-height: auto;  /* Default überschreiben */
}
```

## WeasyPrint CSS-Support (Stand 2026-04)

### Unterstützt
- CSS Flexbox Level 1 (`display: flex`, `flex-wrap`, `flex-direction`)
- `align-items`, `align-self`, `justify-content`, `order`
- CSS Grid (eingeschränkt)
- CSS Paged Media Module (`@page`, `page-break-before`, `page-break-after`, `orphans`, `widows`)
- CSS Generated Content for Paged Media Module (GCPM)

### Nicht unterstützt oder eingeschränkt
- `align-content` (keine Wirkung)
- `flex-basis` als Schlüsselwort "content"
- Flexbox in Kombination mit `position: fixed` in Page Margin Boxes
- `text-wrap: balance` (CSS Text Module Level 4)
- WOFF/WOFF2 Font-Formate

### Bekannte Issues
1. **Flexbox img-Alignment** (seit v65): Bilder in Flexbox alignieren nicht korrekt
2. **Align-self mit stretch** kann in manchen Kontexten anders funktionieren als in Browsern
3. **Flex-Schrumpfen** (`flex-shrink`) kann sich anders verhalten als erwartet

## Best Practice für Heilungsplan

### Dokumentation

1. **Seitenlayout:**
```css
html { size: A4; }
body {
  width: 210mm;
  padding: 10px 12px;
  font-size: 8pt;
  line-height: 1.25;
}
```

2. **Content-Sektionen:**
```css
.section {
  margin-bottom: 6px;  /* Klein, damit mehr passt */
  page-break-inside: avoid;  /* Nicht mitten trennen */
}
```

3. **Spalten-Layout:**
```css
.two-col {
  display: block;  /* Normaler Flow */
}
.col-left, .col-right {
  display: inline-block;
  vertical-align: top;
  width: 48%;
}
```

4. **Seitenumbrüche kontrollieren:**
```css
.page-break { 
  page-break-before: always; 
  margin: 0; 
  padding: 0;
}
.keep-together { 
  page-break-inside: avoid; 
}
```

## Getestete CSS-Eigenschaften für PDF-Generation

| Eigenschaft | Funktioniert | Anmerkung |
|------------|--------------|-----------|
| `display: flex` | ✅ | |
| `display: grid` | ⚠️ | Eingeschränkt |
| `align-items: stretch` | ⚠️ | Verursacht horizontales Strecken |
| `align-items: flex-start` | ✅ | Empfohlen |
| `inline-block` | ✅ | Zuverlässig für Spalten |
| `page-break-before: always` | ✅ | |
| `page-break-inside: avoid` | ✅ | |
| `position: fixed` | ❌ | Im Content nicht unterstützt |

## Seitenumbruch-Steuerung

### Forcieren
```css
.page-break { page-break-before: always; }
```

### Verhindern
```css
.keep-together { page-break-inside: avoid; }
```

### Orphan/Widow Control
```css
p {
  orphans: 3;  /* Min. Zeilen vor Seitenumbruch */
  widows: 3;    /* Min. Zeilen auf neuer Seite */
}
```

## Debugging

### Content fließt nicht vertikal
1. Prüfe `align-items` — Default `stretch` stretcht horizontal
2. Lösung: `align-items: flex-start` oder `display: block`

### Seitenumbrüche an falschen Stellen
1. Prüfe `page-break-inside: avoid` auf Containern
2. Prüfe `orphans` und `widows` Werte
3. Zu viel Content auf einer Seite = früher Umbruch

### Content wird abgeschnitten
1. Prüfe `overflow` Eigenschaften
2. Prüfe ob `height: 100%` auf Containern angewendet wird
3. In WeasyPrint sollte Höhe sich dem Content anpassen, nicht umgekehrt

## Quellen

- WeasyPrint Dokumentation: https://doc.courtbouillon.org/weasyprint/
- CSS Paged Media Module: https://www.w3.org/TR/css-page-3/
- CSS Flexible Box Layout: https://www.w3.org/TR/css-flexbox-1/
- WeasyPrint Feature Support: https://doc.courtbouillon.org/weasyprint/stable/features.html

---

Erstellt: 2026-04-03
Änderungen: Documentiert das Problem mit align-items: stretch und horizontales Strecken in WeasyPrint

---

## Design-Prinzip: Lesbarkeit vor Kompaktheit

### Regeln für den Heilungsplan

1. **Inhalt nicht quetschen** - Wenn mehr Parameter vorhanden sind, auf mehrere Seiten verteilen
2. **Natürlicher Flow** - Content fließt vertikal, Seitenumbrüche erfolgen wenn nötig
3. **Lesbarkeit priorisieren** - Mindestens 7pt Fontgröße, ausreichend Zeilenabstand
4. **Mobile-fähig** - Das Layout soll auf A4 funktionieren, aber bei mehr Content skalieren

### Technische Umsetzung

```css
/* NICHT: */
.param-card {
  font-size: 6pt; /* Zu klein! */
  line-height: 1.1;
}

/* SONDERN: */
.param-card {
  font-size: 8pt; /* Mindestens 8pt */
  line-height: 1.3;
  margin-bottom: 12px; /* Abstand zwischen Cards */
}
```

### Seitenaufteilung

| Parameter-Anzahl | Layout |
|-----------------|--------|
| 1-2 | 2 Spalten, groß |
| 3-4 | 2 Spalten, mittel |
| 5-6 | 2 Spalten, kompakt |
| 7+ | 1 Spalte oder 2 Spalten + neue Seite |

### Test-Methode

Bei neuen Patienten mit vielen auffälligen Werten:
1. PDF generieren
2. Prüfen ob alle Texte lesbar sind
3. Falls nötig: mehr Seitenumbruch einfügen oder Fontgröße anpassen
