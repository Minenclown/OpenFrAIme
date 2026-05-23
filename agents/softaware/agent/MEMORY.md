# softaware Memory

**Workflow-Dateien:** Diese liegen in `~/.openfraime/workspace/projektplanung/`

## PDF-Design Regel (2026-04-04)

### Überschriften + Inhalt auf EINE Seite
**Wichtig:** Niemals Seitenumbruch direkt nach einer Überschrift.

```
GUT:
### Kapitel 1
Inhalt beginnt hier auf derselben Seite...

BÖSE:
### Kapitel 1
[SEITENUMBRUCH]
Inhalt auf neuer Seite...
```

### CSS-Regel für WeasyPrint
```css
h1, h2, h3, h4 {
  page-break-after: avoid;
  break-after: avoid;
}
```


## PDF-Design Additional Rules (2026-04-04)

### Seitenumbrüche vermeiden für:
```css
/* Tabellen zusammenhalten */
table { page-break-inside: avoid; }

/* Code-Blöcke nicht trennen */
pre { page-break-inside: avoid; }

/* Listen nicht mitten drin trennen */
ul, ol { page-break-inside: avoid; }

/* Abbildungen ganz lassen */
figure { page-break-inside: avoid; }

/* Orphan/Widow Control */
p { orphans: 3; widows: 3; }
```

### Spacing-Regeln
```css
/* Konsistente vertikale Abstände */
h1 { margin-top: 2em; margin-bottom: 0.5em; }
h2 { margin-top: 1.5em; margin-bottom: 0.5em; }
h3 { margin-top: 1.2em; margin-bottom: 0.3em; }
p { margin-bottom: 0.8em; }

/* Tabellen mit Abstand */
table { margin: 1em 0; }
```

