# Plan: Patientenname-Feld im Template V3 einfügen

## Ziel
Ein handschriftlich ausfüllbares Feld für Patientendaten vor "① Blutwerte auf einen Blick" einfügen.

---

## 1. Position im Template

**Einfügeposition:** Direkt nach `</div>  <!-- /header -->` (Zeile ~836), VOR `<h2 class="section-title">` (Zeile ~839)

**Genauer Kontext:**
```html
    </div>  <!-- /header -->
    
    <!-- PATIENTENFELD EINFÜGEN -->
    
    <h2 class="section-title">
        <span class="section-number">①</span> Blutwerte auf einen Blick
    </h2>
```

---

## 2. Welche Felder

**Empfehlung: Zwei Felder**

| Feld | Beschriftung | Leerraum |
|------|-------------|----------|
| Patientennamen | Name: | ~25cm Linie |
| Datum | Datum: | ~10cm Linie |

Beide inline auf einer Zeile, durch Abstand getrennt.

---

## 3. Gestaltung (HTML)

```html
<div class="patient-field">
    <span class="patient-label">Name:</span>
    <span class="patient-line"></span>
    <span class="patient-label">Datum:</span>
    <span class="patient-line-short"></span>
</div>
```

---

## 4. CSS-Styling

**Datei:** Inline im `<style>` Block am Anfang der HTML-Datei suchen und hinzufügen:

```css
/* === PATIENTENFELD === */
.patient-field {
    font-family: 'Courier New', monospace;
    font-size: 14px;
    color: #333;
    padding: 15px 20px;
    margin-bottom: 25px;
    background: #f9f9f9;
    border: 1px solid #ddd;
    border-radius: 4px;
    display: flex;
    align-items: center;
    gap: 10px;
}

.patient-label {
    font-weight: bold;
    white-space: nowrap;
}

.patient-line {
    display: inline-block;
    width: 200px;
    border-bottom: 1px solid #333;
    height: 18px;
}

.patient-line-short {
    display: inline-block;
    width: 100px;
    border-bottom: 1px solid #333;
    height: 18px;
}
```

---

## 5. Umsetzungsschritte (5 Minuten)

1. **CSS einfügen:** Im `<style>` Block nach Zeile ~50 einfügen
2. **HTML einfügen:** Nach `</div>  <!-- /header -->` (~Zeile 836) einfügen
3. **Fertig** – keine anderen Änderungen

---

## 6. Erwartetes Ergebnis

```
┌──────────────────────────────────────────────────────────┐
│  Name: ________________________  Datum: __________      │
└──────────────────────────────────────────────────────────┘

① Blutwerte auf einen Blick
...
```

---

## Dateien

- **Template:** `${OPENFRAIME_DATA_HOME}/programs/heilungsplan/HEILUNGSPLAN_V3.html`
- **Änderungen:** Nur CSS (im `<style>`) und HTML (nach Header)
