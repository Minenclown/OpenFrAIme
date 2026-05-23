# TEMPLATE_PLAN_V2.md — Optimierter Heilungsplan Template Plan

**Datum:** 03.04.2026  
**Version:** 2.0 (Plan)  
**Zweck:** Detaillierte Bauanleitung für das Heilungsplan-Template  
**Status:** PLAN — Noch nicht implementiert  

---

## 1. Struktur-Beschreibung

### 1.1 Seitenübersicht (Gesamtstruktur)

| Seite | Inhalt | Priorität |
|-------|--------|-----------|
| **1** | Header + Status-Tabelle + Symptome + "Was ist was?" | Immer |
| **2+** | Labor-Parameter (alle relevanten, 6 pro Seite) | Immer |
| **N-1** | Ernährungsgrundlagen (nach Parametern, vor Supplements) | Immer |
| **N-1 / N-2** | Supplement-Phasenplan + Wochenplan + Tagesplan | Immer |
| **N (letzte)** | Nächster Termin + Footer | Immer |

### 1.2 Detailbeschreibung pro Seite

---

#### SEITE 1: Einstieg (Immer gleich)

```
┌─────────────────────────────────────────────────────────┐
│  HEADER                                                  │
│  ┌─────────────────────────────────────────────────┐    │
│  │ [Logo]  HEILUNGSPLAN          Datum: XX.XX.XXXX │    │
│  │          für: [Patientenname]                   │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
│  STATUS-TABELLE                                         │
│  ┌──────────────────┬──────────────────────────────┐    │
│  │ Aktueller Status │ [Kurzer Status-Text]         │    │
│  ├──────────────────┼──────────────────────────────┤    │
│  │ Behandlungsphase │ Phase X von Y                 │    │
│  ├──────────────────┼──────────────────────────────┤    │
│  │ Letztes Labor    │ XX.XX.XXXX                    │    │
│  └──────────────────┴──────────────────────────────┘    │
│                                                         │
│  SYMPTOME                                               │
│  ┌──────────────────┬──────────────────────────────┐    │
│  │ Symptom           │ Status                        │    │
│  │ ─────────────────│──────────────────────────────│    │
│  │ [Symptom 1]       │ ○ Wenig/○ Mittel/○ Stark     │    │
│  │ [Symptom 2]       │ ○ Wenig/○ Mittel/○ Stark     │    │
│  │ [Symptom 3]       │ ○ Wenig/○ Mittel/○ Stark     │    │
│  │ [Symptom 4]       │ ○ Wenig/○ Mittel/○ Stark     │    │
│  └──────────────────┴──────────────────────────────┘    │
│                                                         │
│  WAS IST WAS?                                           │
│  ┌─────────────────────────────────────────────────┐    │
│  │ Kurze Erklärung der wichtigsten Begriffe:       │    │
│  │ • LDL/HDL: ...                                  │    │
│  │ • HbA1c: ...                                    │    │
│  │ • Oxidativer Stress: ...                        │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

---

#### SEITEN 2+: Labor-Parameter

**Regel:** Maximal 6 Parameter pro Seite (2 Spalten × 3 Reihen)

Jeder Parameter enthält:
- Parametername + aktueller Wert
- Trend-Indikator (↑ ↓ →)
- Kurz-Erklärung (1-2 Sätze)
- Top 3 Helfer (Ernährung oder Supplements)
- Mini-Chart (wenn historische Daten vorhanden)

```
┌─────────────────────────────────────────────────────────┐
│  LABOR-PARAMETER                                        │
│                                                         │
│  ┌─────────────────────┐  ┌─────────────────────┐      │
│  │ LDL  (157 mg/dl)    │  │ B12  (264 pg/ml)    │      │
│  │ Trend: ↑ schlecht   │  │ Trend: → stabil     │      │
│  │                     │  │                     │      │
│  │ Was das bedeutet:   │  │ Was das bedeutet:   │      │
│  │ [2-3 Zeilen]        │  │ [2-3 Zeilen]        │      │
│  │                     │  │                     │      │
│  │ Top 3 Helfer:       │  │ Top 3 Helfer:       │      │
│  │ 1. Omega-3          │  │ 1. B-Komplex        │      │
│  │ 2. NAC              │  │ 2. Methyl-B12      │      │
│  │ 3. Q10              │  │ 3. Folat            │      │
│  │                     │  │                     │      │
│  │ [Mini-Chart]         │  │ [Mini-Chart]         │      │
│  └─────────────────────┘  └─────────────────────┘      │
│                                                         │
│  ┌─────────────────────┐  ┌─────────────────────┐      │
│  │ HbA1c (5.7 %)       │  │ HDL  (43 mg/dl)     │      │
│  │ [wie oben]          │  │ [wie oben]          │      │
│  └─────────────────────┘  └─────────────────────┘      │
│                                                         │
│  ┌─────────────────────┐  ┌─────────────────────┐      │
│  │ RDW  (14.4 %)       │  │ [PARAMETER 6 oder   │      │
│  │ [wie oben]          │  │  GESAMTBILD-TIPPS]  │      │
│  └─────────────────────┘  └─────────────────────┘      │
└─────────────────────────────────────────────────────────┘
```

---

#### ERNÄHRUNGSGRUNDLAGEN (nach Labor-Parametern)

```
┌─────────────────────────────────────────────────────────┐
│  ERNÄHRUNGSGRUNDLAGEN                                   │
│                                                         │
│  Leitsatz (fett, zentriert):                           │
│  "Ernährung ist die Basis — Supplements sind die       │
│   Ergänzung."                                           │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │ [Kurztext: 3-5 Sätze zur Ernährungsphilosophie] │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
│  ┌─────────────────────┐  ┌─────────────────────┐      │
│  │ ✓ MEIDEN            │  │ ✓ EMPFOHLEN         │      │
│  │                     │  │                     │      │
│  │ • Zucker            │  │ • Grünes Blattge-   │      │
│  │ • Transfette        │  │   müse              │      │
│  │ • Hohe Fruktose     │  │ • Fermentiertes     │      │
│  │ • Industrielle      │  │ • Omega-3 reiche     │      │
│  │   Lebensmittel      │  │   Fische            │      │
│  └─────────────────────┘  └─────────────────────┘      │
│                                                         │
│  [Hinweis aufKB-Dokumente: Gerson Diet, etc.]          │
└─────────────────────────────────────────────────────────┘
```

---

#### SUPPLEMENT-PHASENPLAN + WOCHENPLAN + TAGESPLAN

```
┌─────────────────────────────────────────────────────────┐
│  SUPPLEMENT-PHASENPLAN                                  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │ PHASE 1 (Woche 1-4): Basis-Einführung           │    │
│  │ [Liste der Supplements mit Dosierung]           │    │
│  ├─────────────────────────────────────────────────┤    │
│  │ PHASE 2 (Woche 5-8): Optimierung               │    │
│  │ [Erweiterte Dosierungen/Anpassungen]           │    │
│  ├─────────────────────────────────────────────────┤    │
│  │ PHASE 3 (ab Woche 9): Erhaltung               │    │
│  │ [Konsolidierungsphase]                         │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
│  WOCHENÜBERSICHT                                        │
│  ┌───┬───┬───┬───┬───┬───┬───┐                         │
│  │ Mo│ Di│ Mi│ Do│ Fr│ Sa│ So│  (Icons für Tage)      │
│  ├───┼───┼───┼───┼───┼───┼───┤                         │
│  │ ● │ ● │ ○ │ ● │ ● │ ○ │ ○ │                         │
│  └───┴───┴───┴───┴───┴───┴───┘                         │
│  ● = Einnahme-Tag  ○ = Pause                           │
│                                                         │
│  TAGESPLAN (typischer Ablauf)                          │
│  ┌─────────────────────────────────────────────────┐    │
│  │ 🌅 Morgens (nüchtern): Supplement A, B          │    │
│  │ ☀️ Mittags: Supplement C                        │    │
│  │ 🌙 Abends (zum Essen): Supplement D, E          │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

---

#### SEITE N (LETZTE): Nächster Termin + Footer

```
┌─────────────────────────────────────────────────────────┐
│  NÄCHSTER TERMIN                                        │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │ 📅 Termin: XX.XX.XXXX um XX:XX Uhr              │    │
│  │ 📍 Ort: [Arztpraxis / Klinik]                   │    │
│  │ 👨‍⚕️ Bei: Dr. [Name]                            │    │
│  │                                                  │    │
│  │ Ziel des Termins:                               │    │
│  │ • [Kurze Beschreibung des Terminziels]          │    │
│  │                                                  │    │
│  │ Vorbereitung:                                   │    │
│  │ • [z.B. Nüchtern kommen, Befunde mitbringen]    │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
│  ─────────────────────────────────────────────────────  │
│                                                         │
│  FOOTER                                                 │
│  ┌─────────────────────────────────────────────────┐    │
│  │ Erstellt von: Lumen AI | Datum: XX.XX.XXXX     │    │
│  │ Letzte Aktualisierung: XX.XX.XXXX               │    │
│  │                                               │    │
│  │ ⚠️ Dies ist ein Informationsplan, kein          │    │
│  │ medizinisches Dokument. Konsultieren Sie       │    │
│  │ immer Ihren Arzt.                              │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

---

## 2. HTML/CSS-Design

### 2.1 CSS-Klassen-Struktur

```css
/* ============================================
   GRID-SYSTEM (6er Layout)
   ============================================ */

.params-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;  /* 2 Spalten */
  gap: 12px;
  margin: 15px 0;
}

.param-card {
  background: white;
  border-radius: 8px;
  padding: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.08);
  border: 1px solid #e5e7eb;
  page-break-inside: avoid;
}

.param-card.filler {
  background: linear-gradient(135deg, #f5f3ff, #ede9fe);
  border: 2px dashed #8b5cf6;
}

/* ============================================
   SEITENSTRUKTUR
   ============================================ */

.page {
  width: 100%;
  min-height: 100vh;
  padding: 20px;
  box-sizing: border-box;
}

.page-break {
  page-break-after: always;
}

/* ============================================
   HEADER
   ============================================ */

.header {
  text-align: center;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 2px solid #8b5cf6;
}

.header-title {
  font-size: 24pt;
  font-weight: bold;
  color: #1f2937;
  margin: 0;
}

.header-subtitle {
  font-size: 12pt;
  color: #6b7280;
  margin-top: 5px;
}

/* ============================================
   TABELLE (Status, Symptome)
   ============================================ */

.info-table {
  width: 100%;
  border-collapse: collapse;
  margin: 10px 0;
  font-size: 10pt;
}

.info-table th {
  background: #f3f4f6;
  padding: 8px 10px;
  text-align: left;
  font-weight: 600;
  border-bottom: 2px solid #d1d5db;
}

.info-table td {
  padding: 6px 10px;
  border-bottom: 1px solid #e5e7eb;
}

/* ============================================
   SUPPLEMENT-PHASEN
   ============================================ */

.phase-container {
  margin: 15px 0;
}

.phase-box {
  background: #f9fafb;
  border-left: 4px solid #8b5cf6;
  padding: 10px 15px;
  margin-bottom: 10px;
  border-radius: 0 6px 6px 0;
}

.phase-title {
  font-weight: bold;
  color: #1f2937;
  margin-bottom: 5px;
}

.phase-content {
  font-size: 9pt;
  color: #4b5563;
}

/* ============================================
   TAGESPLAN / WOCHENPLAN
   ============================================ */

.week-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 5px;
  margin: 10px 0;
}

.day-cell {
  text-align: center;
  padding: 8px 4px;
  border-radius: 6px;
  font-size: 9pt;
}

.day-cell.active {
  background: #dcfce7;
  color: #166534;
}

.day-cell.pause {
  background: #f3f4f6;
  color: #9ca3af;
}

.day-icon {
  font-size: 14pt;
  margin-bottom: 2px;
}

.time-slots {
  margin: 10px 0;
}

.time-slot {
  display: flex;
  align-items: center;
  padding: 6px 10px;
  margin-bottom: 5px;
  background: #f9fafb;
  border-radius: 6px;
}

.time-icon {
  width: 25px;
  font-size: 12pt;
  margin-right: 10px;
}

/* ============================================
   FOOTER
   ============================================ */

.footer {
  margin-top: 30px;
  padding-top: 15px;
  border-top: 1px solid #d1d5db;
  text-align: center;
  font-size: 8pt;
  color: #9ca3af;
}

.footer-warning {
  color: #dc2626;
  font-weight: 500;
  margin-top: 5px;
}

/* ============================================
   FÜLLER-CONTENT (bei weniger als 6 Werten)
   ============================================ */

.filler-tip {
  padding: 15px;
  text-align: center;
}

.filler-icon {
  font-size: 24pt;
  margin-bottom: 8px;
}

.filler-title {
  font-weight: bold;
  color: #5b21b6;
  margin-bottom: 5px;
}

.filler-text {
  font-size: 8pt;
  color: #6b7280;
  line-height: 1.4;
}

/* ============================================
   TREND-INDIKATOREN
   ============================================ */

.trend-up { color: #dc2626; }      /* Verschlechterung */
.trend-down { color: #16a34a; }   /* Verbesserung */
.trend-stable { color: #ca8a04; } /* Stabil */

/* ============================================
   VERBINDUNGS-ELEMENTE
   ============================================ */

.connection-paragraph {
  font-size: 8pt;
  color: #6b7280;
  font-style: italic;
  margin: 8px 0;
  padding-left: 12px;
  border-left: 2px solid #e5e7eb;
}
```

---

## 3. Inhaltsfluss

### 3.1 Logischer Fluss (Publikumsrichtung)

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  SEITE 1    │ -> │  SEITEN 2+  │ -> │  ERNÄHRUNG  │
│             │    │             │    │             │
│ Wer bin ich │    │ Was ist     │    │ Was kann    │
│ (Header,    │    │ los mit     │    │ ich selbst  │
│  Status,    │    │ meinen      │    │ tun?        │
│  Symptome)  │    │ Werten?     │    │             │
└─────────────┘    └─────────────┘    └──────┬──────┘
                                              │
                                              v
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  SEITE N    │ <- │  SUPPLEMENTS│ <- │             │
│             │    │             │    │             │
│ Was nun?    │    │ Wie helfen  │    │             │
│ (Termin,    │    │ mir die     │    │             │
│  Footer)    │    │ Supplements?│    │             │
└─────────────┘    └─────────────┘    └─────────────┘
```

### 3.2 Themen-Verbindungen

| Von | Nach | Verbindungstext |
|-----|------|-----------------|
| Symptome | "Was ist was?" | *"Um Ihre Beschwerden besser zu verstehen, hier eine kurze Erklärung der wichtigsten Begriffe:"* |
| Letzter Parameter | Ernährung | *"Nachdem Sie nun wissen, welche Werte im Fokus stehen, geht es um die Ernährungsgrundlagen:"* |
| Ernährung | Supplements | *"Ernährung ist die Basis — doch um gezielt zu unterstützen, helfen folgende Supplements:"* |
| Supplements | Termin | *"Mit diesem Plan sind Sie gut vorbereitet. Ihr nächster Termin:"* |

### 3.3 Platzhalter für dynamischen Inhalt

```
{{PATIENT_NAME}}        — Patientenname
{{DATUM}}               — Aktuelles Datum
{{STATUS_TEXT}}         — Status-Beschreibung
{{BEHANDLUNGSPHASE}}    — Phase X von Y
{{LETZTES_LABOR}}       — Datum des letzten Labors

{{PARAM_NAME_1-6}}      — Parametername
{{PARAM_VALUE_1-6}}     — Aktueller Wert
{{PARAM_TREND_1-6}}     — Trend (↑↓→)
{{PARAM_EXPLAIN_1-6}}  — Kurzerklärung
{{PARAM_HELPER_1-6}}    — Top 3 Helfer

{{ERNÄHRUNG_LEITSATZ}}  — Ernährungs-Leitsatz
{{ERNÄHRUNG_MEIDEN}}    — Zu vermeidende Lebensmittel
{{ERNÄHRUNG_EMPFOHLEN}} — Empfohlene Lebensmittel

{{SUPPLEMENT_PHASEN}}   — Phasenplan-JSON/HTML
{{WOCHENPLAN}}          — Wochenübersicht
{{TAGESPLAN}}           — Tagesplan

{{TERMIN_DATUM}}        — Nächster Termin
{{TERMIN_UHRZEIT}}      — Uhrzeit
{{TERMIN_ORT}}          — Ort
{{TERMIN_ARZT}}         — Arztname
{{TERMIN_ZIEL}}         — Ziel des Termins
{{TERMIN_VORBEREITUNG}} — Vorbereitung

{{FILLER_TYP}}          — Typ des Füllers (LDL-Fokus, etc.)
{{FILLER_CONTENT}}      — Dynamischer Füller-Inhalt
```

---

## 4. Platzierungsregeln

### 4.1 Seitenumbruch-Regeln

| Situation | Regel | Beispiel |
|-----------|-------|----------|
| 6 Parameter vorhanden | Eine Seite, 2×3 Grid | LDL, B12, HbA1c, HDL, RDW, CRP |
| 5 Parameter vorhanden | 5er Grid + 1 Füller | 5 Parameter + Gesamtbild-Tipps |
| 7+ Parameter | Mindestens 2 Seiten | Erste Seite: 6, Zweite: Rest |

### 4.2 Wann verbinden, wann trennen

```
REGEL 1: Themen mit < 50% Platzauslastung → VERBINDEN
─────────────────────────────────────────────────────────
Wenn ein Themenblock weniger als die Hälfte einer Seite 
braucht, wird er mit dem nächsten Thema verbunden.

Beispiel:
[Ernährungstipps] → 40% → [Supplement-Übersicht] → zusammen 
auf einer Seite


REGEL 2: Themen mit 50-80% Platzauslastung → KURZE VERBINDUNG
──────────────────────────────────────────────────────────────
Ein kurzer Verbindungstext (1-3 Zeilen) wird eingefügt.

Beispiel:
[Ernährungstipps] → 60%
[VERBINDUNG: "Aufbauend auf der Ernährung..."]
→ [Supplement-Übersicht]


REGEL 3: Themen mit > 80% Platzauslastung → SEITENUMBRUCH
──────────────────────────────────────────────────────────
Nur wenn ein Thema wirklich viel Platz braucht (>80%).

Beispiel:
[Labor-Parameter Seite 1] → 85%
--------------- SEITENUMBRUCH ---------------
[Labor-Parameter Seite 2]


REGEL 4: Symptome + "Was ist was?" → IMMER VERBINDEN
──────────────────────────────────────────────────────
Diese gehören zusammen und teilen sich Seite 1.
```

### 4.3 Lesbarkeit vor Kompaktheit

```
❌ FALSCH (zu komprimiert):
┌─────────────────────────────────────┐
│ LDL (157) ↑ │ B12 (264) → │ HbA1c  │
│ [Tiny]      │ [Tiny]      │ [Tiny] │
└─────────────────────────────────────┘

✓ RICHTIG (lesbar):
┌─────────────────────────────────────┐
│ LDL (157)                           │
│ Trend: ↑ schlecht                   │
│                                     │
│ Was das bedeutet:                   │
│ LDL ist zu hoch und sollte          │
│ gesenkt werden...                   │
│                                     │
│ Top 3 Helfer:                       │
│ 1. Omega-3                          │
│ 2. NAC                              │
│ 3. Q10                              │
└─────────────────────────────────────┘
```

### 4.4 Füller-Platzierung

| Platz | Füller-Typ | Inhalt |
|-------|------------|--------|
| 6. Slot (wenn nur 5 Parameter) | LDL-Fokus | Zusammenhang LDL/HDL/Oxidativer Stress |
| 6. Slot | Blutzucker-Fokus | Entzündung und Blutzucker |
| 6. Slot | Generisch | Weitere wichtige Laborwerte |

---

## 5. Beispiel-Layouts

### 5.1 Seite 1 (Header + Status + Symptome + "Was ist was?")

```
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║                     HEILUNGSPLAN                                  ║
║                   für: Max Mustermann                             ║
║                                                                   ║
║  ┌─────────────────────────────────────────────────────────────┐  ║
║  │ AKTUELLER STATUS                                            │  ║
║  │ Status: ████████████████░░░░░░░░  55%                      │  ║
║  │ Behandlungsphase: Phase 2 von 3                             │  ║
║  │ Letztes Labor: 15.03.2026                                   │  ║
║  └─────────────────────────────────────────────────────────────┘  ║
║                                                                   ║
║  SYMPTOME                                                       ║
║  ┌────────────────────────────────┬────────────────────────────┐  ║
║  │ Symptom                       │ Status                     │  ║
║  ├────────────────────────────────┼────────────────────────────┤  ║
║  │ Müdigkeit                     │ ● ○ ○                      │  ║
║  │ Konzentrationsprobleme        │ ○ ● ○                      │  ║
║  │ Gelenkschmerzen                │ ○ ○ ●                      │  ║
║  │ Schlafstörungen                │ ● ○ ○                      │  ║
║  └────────────────────────────────┴────────────────────────────┘  ║
║                                                                   ║
║  WAS IST WAS?                                                    ║
║  ┌─────────────────────────────────────────────────────────────┐  ║
║  │ • LDL: "Böses" Cholesterin — hohe Werte fördern             │  ║
║  │   Gefäßverkalkung. Ziel: < 116 mg/dl                         │  ║
║  │                                                             │  ║
║  │ • HDL: "Gutes" Cholesterin — transportiert überschüssiges   │  ║
║  │   Fett ab. Ziel: > 40 mg/dl (Männer)                         │  ║
║  │                                                             │  ║
║  │ • HbA1c: Langzeit-Blutzucker — zeigt den                    │  ║
║  │   durchschnittlichen Blutzucker der letzten 3 Monate.       │  ║
║  └─────────────────────────────────────────────────────────────┘  ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
```

### 5.2 Seite 2 (Labor-Parameter — 6er Grid)

```
╔═══════════════════════════════════════════════════════════════════╗
║  LABOR-PARAMETER                                                  ║
║  ─────────────────────────────────────────────────────────────────  ║
║                                                                   ║
║  ┌────────────────────────┐  ┌────────────────────────────────┐  ║
║  │  🔴 LDL   (157 mg/dl) │  │  🟡 B12    (264 pg/ml)        │  ║
║  │  Trend: ↑ schlecht     │  │  Trend: → stabil               │  ║
║  │                         │  │                                │  ║
║  │  Was das bedeutet:       │  │  Was das bedeutet:             │  ║
║  │  LDL bringt Fett zu den  │  │  B12 ist im optimalen         │  ║
║  │  Zellen. Zu viel davon   │  │  Bereich. Wichtig für         │  ║
║  │  führt zu Ablagerungen   │  │  Nerven und Blutbildung.      │  ║
║  │  in den Gefäßen.         │  │                                │  ║
║  │                         │  │                                │  ║
║  │  Top 3 Helfer:           │  │  Top 3 Helfer:                 │  ║
║  │  1. 🥜 Omega-3           │  │  1. 🥦 B-Komplex               │  ║
║  │  2. 💊 NAC               │  │  2. 💉 Methyl-B12             │  ║
║  │  3. 💊 Q10               │  │  3. 🥬 Folat                   │  ║
║  │                         │  │                                │  ║
║  │  [Chart: ╭──╮            │  │  [Chart: ╭──╮                  │  ║
║  │         │██╯│            │  │        │███│                  │  ║
║  │         ╰──╯            │  │        ╰──╯                   │  ║
║  └────────────────────────┘  └────────────────────────────────┘  ║
║                                                                   ║
║  ┌────────────────────────┐  ┌────────────────────────────────┐  ║
║  │  🟡 HbA1c  (5.7 %)    │  │  🔴 HDL    (43 mg/dl)         │  ║
║  │  Trend: → grenzwertig  │  │  Trend: ↓ zu niedrig           │  ║
║  │                         │  │                                │  ║
║  │  Was das bedeutet:       │  │  Was das bedeutet:             │  ║
║  │  Der HbA1c zeigt den     │  │  HDL ist das "Müllauto"      │  ║
║  │  Langzeit-Blutzucker.    │  │  im Körper — zu niedrig      │  ║
║  │  5.7% ist grenzwertig.   │  │  bedeutet weniger Schutz.     │  ║
║  │                         │  │                                │  ║
║  │  Top 3 Helfer:           │  │  Top 3 Helfer:                 │  ║
║  │  1. 🥬 Chrom            │  │  1. 🐟 Omega-3                │  ║
║  │  2. 🥜 Magnesium        │  │  2. 🥜 Nüsse                   │  ║
║  │  3. 💊 Alpha-Liponsäure │  │  3. 🏃 Bewegung               │  ║
║  │                         │  │                                │  ║
║  │  [Chart: ╭──╮            │  │  [Chart: ╭╮                   │  ║
║  │         │██│             │  │        │▌│                   │  ║
║  │         ╰──╯             │  │        ╰╯                    │  ║
║  └────────────────────────┘  └────────────────────────────────┘  ║
║                                                                   ║
║  ┌────────────────────────┐  ┌────────────────────────────────┐  ║
║  │  🟢 RDW   (14.4 %)    │  │  💡 GESAMTBILD-TIPPS           │  ║
║  │  Trend: → stabil       │  │                                 │  ║
║  │                         │  │  Diese Werte sollten Sie       │  ║
║  │  Was das bedeutet:       │  │  im Auge behalten:             │  ║
║  │  RDW zeigt die Größe    │  │                                 │  ║
║  │  Ihrer roten             │  │  • Triglyceride (< 150)       │  ║
║  │  Blutkörperchen.         │  │  • Homocystein (< 10)         │  ║
║  │  14.4% ist normal.      │  │  • Vitamin D (> 30)           │  ║
║  │                         │  │                                 │  ║
║  │  Top 3 Helfer:           │  │  Sprechen Sie mit Ihrem        │  ║
║  │  1. 🥩 Eisen            │  │  Arzt über diese               │  ║
║  │  2. 🥬 Vitamin B6       │  │  Zusatzuntersuchungen.         │  ║
║  │  3. 🥬 Folsäure         │  │                                 │  ║
║  │                         │  │                                 │  ║
║  │  [Chart: ╭──╮            │  │                                 │  ║
║  │         │▌▌│             │  │                                 │  ║
║  │         ╰──╯             │  │                                 │  ║
║  └────────────────────────┘  └────────────────────────────────┘  ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
```

### 5.3 Ernährung + Supplements (kombiniert auf einer Seite)

```
╔═══════════════════════════════════════════════════════════════════╗
║  ERNÄHRUNGSGRUNDLAGEN                                             ║
║  ─────────────────────────────────────────────────────────────────  ║
║                                                                   ║
║         "Ernährung ist die Basis — Supplements sind die           ║
║          Ergänzung."                                               ║
║                                                                   ║
║  Aufbauend auf Ihren Laborwerten, hier die wichtigsten           ║
║  Ernährungsrichtlinien:                                           ║
║                                                                   ║
║  ┌─────────────────────────────┐  ┌─────────────────────────────┐ ║
║  │  ✗ MEIDEN                   │  │  ✓ EMPFOHLEN                │ ║
║  │                             │  │                             │ ║
║  │  • Zucker & Süßigkeiten    │  │  • Grünes Blattgemüse       │ ║
║  │  • Transfette (Frittiertes)│  │  • Fermentiertes (Sauerkraut│ ║
║  │  • Hohe Fruktose (Obstsaft)│  │  • Omega-3 Fische           │ ║
║  │  • Weißmehlprodukte        │  │  • Nüsse & Samen            │ ║
║  │  • Industrielle Lebensmittel│ │  • Olivenöl                  │ ║
║  └─────────────────────────────┘  └─────────────────────────────┘ ║
║                                                                   ║
║  SUPPLEMENT-PHASENPLAN                                            ║
║  ─────────────────────────────────────────────────────────────────  ║
║                                                                   ║
║  ┌─────────────────────────────────────────────────────────────┐  ║
║  │  📦 PHASE 1 (Woche 1-4): Basis-Einführung                  │  ║
║  │     • Omega-3: 2×1000mg täglich                            │  ║
║  │     • NAC: 600mg morgens                                  │  ║
║  │     • Q10: 100mg morgens                                   │  ║
║  ├─────────────────────────────────────────────────────────────┤  ║
║  │  📦 PHASE 2 (Woche 5-8): Optimierung                       │  ║
║  │     + Chrom: 200mcg zu den Mahlzeiten                      │  ║
║  │     + Magnesium: 400mg abends                              │  ║
║  ├─────────────────────────────────────────────────────────────┤  ║
║  │  📦 PHASE 3 (ab Woche 9): Erhaltung                       │  ║
║  │     Erhaltungsdosen der Phase 2 beibehalten                │  ║
║  └─────────────────────────────────────────────────────────────┘  ║
║                                                                   ║
║  WOCHENÜBERSICHT              TAGESPLAN                           ║
║  ┌──────────────────────────┐  ┌───────────────────────────────┐  ║
║  │ Mo Di Mi Do Fr Sa So    │  │ 🌅 Morgens (nüchtern):        │  ║
║  │  ●  ●  ○  ●  ●  ○  ○    │  │   Omega-3, NAC, Q10           │  ║
║  │                         │  │                               │  ║
║  │ ● = Einnahme  ○ = Pause │  │ ☀️ Mittags:                   │  ║
║  └──────────────────────────┘  │   (keine Supplemente)         │  ║
║                                │                               │  ║
║                                │ 🌙 Abends (zum Essen):        │  ║
║                                │   Chrom, Magnesium            │  ║
║                                └───────────────────────────────┘  ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
```

### 5.4 Letzte Seite (Termin + Footer)

```
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║                     📅 NÄCHSTER TERMIN                            ║
║                                                                   ║
║  ┌─────────────────────────────────────────────────────────────┐  ║
║  │                                                             │  ║
║  │   Wann:    Donnerstag, 15. April 2026 um 10:30 Uhr         │  ║
║  │                                                             │  ║
║  │   Wo:      Praxis Dr. Wiegand                              │  ║
║  │            Rathausplatz 3                                   │  ║
║  │            33098 Paderborn                                   │  ║
║  │                                                             │  ║
║  │   Bei:     Dr. Georg Wiegand (Thrive 7)                     │  ║
║  │                                                             │  ║
║  │   Ziel:    Kontroll-Labor + Besprechung der ersten          │  ║
║  │            4 Wochen mit dem Heilungsplan                      │  ║
║  │                                                             │  ║
║  │   Vorbereitung:                                             │  ║
║  │   • Nüchtern zum Termin erscheinen                          │  ║
║  │   • Alle bisherigen Laborbefunde mitbringen                  │  ║
║  │   • Liste der aktuellen Beschwerden vorbereiten              │  ║
║  │                                                             │  ║
║  └─────────────────────────────────────────────────────────────┘  ║
║                                                                   ║
║  ═══════════════════════════════════════════════════════════════  ║
║                                                                   ║
║                     🤖 Erstellt von Lumen AI                      ║
║                     Datum: 03.04.2026                             ║
║                     Version: 2.0                                  ║
║                                                                   ║
║  ┌─────────────────────────────────────────────────────────────┐  ║
║  │  ⚠️  WICHTIGER HINWEIS                                      │  ║
║  │                                                             │  ║
║  │  Dieser Plan dient nur zur Information und ersetzt nicht    │  ║
║  │  die ärztliche Beratung. Bitte besprechen Sie alle          │  ║
║  │  Maßnahmen mit Ihrem Arzt, bevor Sie diese umsetzen.        │  ║
║  └─────────────────────────────────────────────────────────────┘  ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
```

---

## 6. Technische Implementierungsrichtlinien

### 6.1 PDF-Generierung (WeasyPrint)

```python
# Pseudocode für Template-Generierung
def generate_heilungsplan(patient_data):
    template = load_template("heilungsplan_v2.html")
    
    # Seite 1: Immer gleich
    template = fill_header(template, patient_data)
    template = fill_status(template, patient_data)
    template = fill_symptoms(template, patient_data)
    
    # Seite 2+: Parameter
    params = extract_lab_parameters(patient_data)
    template = fill_parameter_grid(template, params)
    
    # Ernährung
    template = fill_nutrition(template)
    
    # Supplements
    template = fill_supplements(template)
    
    # Letzte Seite: Termin
    template = fill_appointment(template)
    template = add_footer(template)
    
    return convert_to_pdf(template)
```

### 6.2 Füller-Logik

```python
def get_filler_for_params(params):
    """Bestimmt den passenden Füller basierend auf den Parametern."""
    
    if has_focus(params, "LDL"):
        return {
            "type": "LDL-FOKUS",
            "title": "Zusammenhang verstehen",
            "content": "LDL und HDL arbeiten zusammen wie ein "
                      "Transport-System. LDL bringt Fett zu den "
                      "Zellen, HDL räumt überschüssiges Fett ab..."
        }
    elif has_focus(params, "HbA1c"):
        return {
            "type": "BLUTZUCKER-FOKUS",
            "title": "Entzündung und Blutzucker",
            "content": "Chronischer oxidativer Stress → "
                      "Insulin-Resistenz → höherer HbA1c..."
        }
    else:
        return {
            "type": "GENERISCH",
            "title": "Weitere wichtige Werte",
            "content": "Triglyceride, Homocystein, Vitamin D..."
        }
```

### 6.3 Seitenumbruch-Logik

```css
/* harte Seitenumbrüche vermeiden */
.param-card, .phase-box, .week-grid {
  page-break-inside: avoid;
}

/* Aber bei zu langem Content: doch umbrechen */
@media print {
  .long-content {
    page-break-inside: auto;
  }
}
```

---

## 7. Checkliste für Agenten

- [ ] Patientendaten aus KB oder Laboranalyse laden
- [ ] 5-6 relevante Parameter identifizieren
- [ ] Bei 5 Parametern: passenden Füller auswählen
- [ ] Reihenfolge einhalten: Status → Parameter → Ernährung → Supplements → Termin
- [ ] Verbindungstexte zwischen Themen einfügen
- [ ] CSS-Klassen korrekt verwenden
- [ ] Wochenplan mit korrekten Symbolen (● Einnahme, ○ Pause)
- [ ] Nächsten Termin aus Kalender laden
- [ ] Footer mit Datum und Disclaimer
- [ ] Rechtschreibprüfung aller Texte
- [ ] PDF generieren und an richtigen Speicherort ablegen

---

## 8. Versionsgeschichte

| Version | Datum | Änderung |
|---------|-------|----------|
| 1.0 | 03.04.2026 | Initiale Version |
| 2.0 | 03.04.2026 | Plan erstellt (dieses Dokument) |

---

**Nächste Schritte:**
1. Agent "Softaware" erhält diesen Plan via `agent_task.py`
2. Softaware erstellt `heilungsplan_v2.html` basierend auf diesem Plan
3. Test mit WeasyPrint → PDF-Prüfung
4. Iteration bis alle Regeln korrekt umgesetzt
