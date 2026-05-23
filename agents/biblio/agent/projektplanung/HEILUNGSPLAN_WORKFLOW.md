# Heilungsplan-Workflow (V2)

> **Status:** Implementierbar ✅  
> **Version:** 2.0 – Konkretisiert & Optimiert  
> **Stand:** 2026-04-04

---

## Trigger (definiert)

### 2.1 Neue Patientenakte erkannt
- **Methode:** Biblio-Heartbeat (alle 5 min) oder Upload-Event
- **Pfad:** `${HOME}/kb_framework/library/Gesundheit/Aerztliche_Dokumente/Patient_[ID]_[NAME]/`
- **Erkennung:** Neuer Ordner oder neue Dateien seit letztem Check
- **Filter:** Nur wenn `ROHPROTOKOLL/` noch nicht existiert oder neuer als bestehender

### 2.2 Neue Laborwerte verfügbar
- **Methode:** Datums-Vergleich im Dateinamen oder Datei-Metadata
- **Trigger:** Neue Labor-PDF mit aktuellerem Datum als letzte Verarbeitung
- **Output:** `WARTET_ROHPROTOKOLL` → Workflow startet neu

### 2.3 Manuelle Anforderung
- **Kanal:** Telegram-Message an Lumen oder `agent_task.py`
- **Format:** `Heilungsplan für [Patienten-ID] erstellen`
- **Auth:** Nur verifizierte User (MC, Dr. Wiegand)

---

## Schritte (nummeriert, mit Verantwortlich)

### Step 1: Patientenakte validieren (Biblio)
| Attribut | Wert |
|----------|------|
| **Agent** | Biblio |
| **Input** | Patienten-ID aus Trigger |
| **Check** | Ordner existiert, Mindestdateien vorhanden |
| **Mindest-Dateien** | Arztbrief.pdf, Laboranalyse.pdf, Einnahmematrix.pdf |
| **Output** | Validierungs-Report → Status-Board |
| **Fehler** | → Step Fehlerbehandlung |

```
Checkliste:
□ Ordner: Patient_[ID]_[NAME] existiert
□ Arztbrief.pdf vorhanden
□ Laboranalyse.pdf vorhanden  
□ Einnahmematrix.pdf vorhanden
□ ROHPROTOKOLL/ angelegt (leer oder existiert)
```

---

### Step 2: ROHPROTOKOLL generieren (Specialista)
| Attribut | Wert |
|----------|------|
| **Agent** | Specialista |
| **Input** | 3 PDF-Dateien (Arztbrief, Labor, Einnahmematrix) |
| **Methode** | Drei-Wege-Match |
| **Output** | `Patient_[ID]_[NAME]/ROHPROTOKOLL/ROHPROTOKOLL.md` |

#### Drei-Wege-Match Logik:

```
INPUT → ROHPROTOKOLL.md

┌─────────────────────────────────────────────────────────────┐
│  ARZTBRIEF.pdf                                               │
│  → Diagnosen (ICD-Codes wenn vorhanden)                      │
│  → Anamnese (Vorgeschichte, Beschwerden)                    │
│  → Medizinische History                                       │
├─────────────────────────────────────────────────────────────┤
│  LABORANALYSE.pdf                                             │
│  → Alle Laborparameter extrahieren                           │
│  → Referenzbereiche markieren (>,<,normal)                   │
│  → Kritische Werte hervorheben                               │
├─────────────────────────────────────────────────────────────┤
│  EINNAHMMATRIX.pdf                                            │
│  → Aktuelle Medikation                                       │
│  → Dosierungen                                               │
│  → Einnahmezeiten                                            │
└─────────────────────────────────────────────────────────────┘
                            ↓
              ┌─────────────────────────────┐
              │   ROHPROTOKOLL.md           │
              │   ─────────────────────     │
              │   # Patienten-Übersicht      │
              │   ## Laborwerte (Tabelle)   │
              │   ## Medikation             │
              │   ## Diagnosen              │
              │   ## Anamnese               │
              │   ## Kritische Parameter    │
              └─────────────────────────────┘
```

#### ROHPROTOKOLL.md Struktur:
```markdown
# ROHPROTOKOLL – [Patienten-ID]

## Metadaten
- Erstellt: [TIMESTAMP]
- Quellen: Arztbrief.pdf, Laboranalyse.pdf, Einnahmematrix.pdf

## Laborwerte
| Parameter | Wert | Referenz | Status |
|-----------|------|----------|--------|
| LDL | XXX | < 116 | NORMAL/ERHÖHT/KRITISCH |
| ... | ... | ... | ... |

## Medikation
- [Medikament 1]: X mg, täglich
- ...

## Diagnosen
- ...

## Anamnese
- ...

## Kritische Parameter (Auffälligkeiten)
- [Parameter]: [Begründung]
```

---

### Step 3: KB-Recherche (Specialista)
| Attribut | Wert |
|----------|------|
| **Agent** | Specialista |
| **Input** | ROHPROTOKOLL.md (nur kritische/auffällige Parameter) |
| **KB-Pfad** | `${HOME}/kb_framework/library/Gesundheit/` |
| **Output** | Recherche-Resultate für jeden Parameter |

#### Recherche-Tiefe (parametrisierbar):

| Modus | Parameter | Recherche-Tiefe |
|-------|-----------|------------------|
| **Quick** | < 5 auffällige Werte | Fakten + Referenzbereiche |
| **Standard** | 5-10 auffällige Werte | + Pathophysiologie + Interaktionen |
| **Deep** | > 10 oder kritische Werte | + Studien + Therapie-Optionen |

#### Was wird gesucht:
1. **Referenzbereiche** – Normalwerte für Alter/Geschlecht
2. **Pathophysiologie** – Warum ist dieser Wert auffällig?
3. **Interaktionen** – Wechselwirkungen mit Medikamenten
4. **Therapie-Optionen** – Ernährung, Supplemente, Medikation
5. **Quellen** – Für Evidenz-basierte Empfehlungen

#### Wenn nichts gefunden:
- Log: `[WARN] Keine KB-Einträge für Parameter: [PARAM]`
- Fallback: Allgemeine Health-Information aus `filler_content.json`
- Hinweis: `MANUELLE_RECHERCHE_ERFORDERLICH`

---

### Step 4: Heilungsplan befüllen (Specialista)
| Attribut | Wert |
|----------|------|
| **Agent** | Specialista |
| **Input** | ROHPROTOKOLL.md + KB-Recherche |
| **Template** | `~/.openfraime/programs/heilungsplan/HEILUNGSPLAN_V3.html` |
| **Filler** | `~/.openfraime/programs/heilungsplan/filler_content.json` |
| **Output** | `Patient_[ID]/HEILUNGSPLAN/[ID]_HEILUNGSPLAN.md` |

#### Template-Slots (HEILUNGSPLAN_V3.html):

```html
<!-- Zu befüllende Platzhalter -->
{{PATIENT_NAME}}          → Patienten-Name
{{PATIENT_ID}}            → Patienten-ID
{{DATUM}}                 → Erstellungsdatum
{{ LABORWERT_BLOCK }}     → Dynamischer Block pro Parameter
{{ ERNAEHRUNGS_BLOCK }}   → Ernährungsempfehlungen
{{ MEDIKATION_BLOCK }}    → Medikations-Anpassungen
{{ EMPFEHLUNGEN_BLOCK }}  → Priorisierte Empfehlungen
{{QUELLEN}}               → Quellenangaben
```

#### Befüllungs-Reihenfolge:
1. Metadaten (Name, ID, Datum)
2. Laborwerte-Tabelle aus ROHPROTOKOLL
3. Kritische Parameter → Filler-Matching aus `filler_content.json`
4. Ernährungsempfehlungen (parametrisch)
5. Medikations-Hinweise
6. Quellen-Block

---

### Step 5: PDF generieren (Softaware)
| Attribut | Wert |
|----------|------|
| **Agent** | Softaware |
| **Input** | `HEILUNGSPLAN.md` (Text/Markdown) |
| **Script** | `~/.openfraime/programs/heilungsplan/generate_heilungsplan_pdf.py` |
| **Trigger** | `agent_task.py create softaware "PDF für [Patienten-ID]"` |
| **Output** | `Patient_[ID]/HEILUNGSPLAN/[ID]_HEILUNGSPLAN.pdf` |

#### Ablauf:
```bash
# 1. Task erstellen
agent_task.py create softaware "PDF generieren für Patient_[ID]"

# 2. Softaware führt aus:
python3 generate_heilungsplan_pdf.py \
  --input /path/to/HEILUNGSPLAN.md \
  --output /path/to/HEILUNGSPLAN.pdf

# 3. Validierung: PDF lesbar?
# 4. Task als done markieren
```

---

### Step 6: Ablage & Abschluss (Biblio)
| Attribut | Wert |
|----------|------|
| **Agent** | Biblio |
| **Input** | Fertiges PDF + MD |

#### Naming-Schema:
```
Patient_Georg_Wiegand/
├── ROHPROTOKOLL/
│   └── ROHPROTOKOLL.md
│
└── HEILUNGSPLAN/
    ├── 5e938c16-4909-4f2e-84ce-5f060e0607d2_Georg_Wiegand_HEILUNGSPLAN.md
    └── 5e938c16-4909-4f2e-84ce-5f060e0607d2_Georg_Wiegand_HEILUNGSPLAN.pdf
```

#### Status-Board Update:
```
| Biblio      | FERTIG      | PDF generiert für Patient_Georg_Wiegand      | -              |
```

---

## Fehlerbehandlung

### Fehler-Typen & Reaktionen:

| Fehler | Erkennung | Reaktion | Retry? |
|--------|-----------|----------|--------|
| **Fehlende Eingabe-Datei** | Step 1 Check | Task an MC: "Fehlende Datei X in Patientenakte" | Nein |
| **PDF nicht lesbar** | Step 2/5 | OCR versuchen, sonst: MANUELLE_EXTRACTION | Ja (1x) |
| **KB-Parameter nicht gefunden** | Step 3 | Fallback auf filler_content.json, Warnung loggen | Nein |
| **PDF-Generierung fehlgeschlagen** | Step 5 | Log + Alert an Softaware | Ja (2x) |
| **Template-Platzhalter nicht ersetzt** | Step 4 | Manueller Fix, Template-Fehler dokumentieren | Nein |

### Retry-Logik:
```
Retry_1: Nach 5 Minuten
Retry_2: Nach 30 Minuten
 danach: Alert an MC (Lumen) → Mensch entscheidet
```

### Eskalations-Stufen:
1. **Auto-Retry** (2x)
2. **Agent-Alert** (Softaware/Biblio an Lumen)
3. **Human-Intevention** (MC entscheidet)

---

## Implementierungs-Reihenfolge

### Phase 1: Foundation (Softaware)
- [ ] `generate_heilungsplan_pdf.py` als CLI mit Args funktionsfähig machen
- [ ] `--input`, `--output`, `--template` als Parameter
- [ ] Error-Handling + Exit-Codes
- [ ] Test mit Beispiel-HEILUNGSPLAN.md

### Phase 2: Biblio-Trigger (Biblio)
- [ ] Heartbeat-Script für `Aerztliche_Dokumente/` Check
- [ ] Diff-Erkennung (neue/geänderte Dateien)
- [ ] `agent_task.py create specialista` bei Trigger
- [ ] ROHPROTOKOLL-Ordner anlegen

### Phase 3: ROHPROTOKOLL-Generator (Specialista)
- [ ] PDF-Text-Extraktion (faster-whisper oder pdfminer)
- [ ] Drei-Wege-Match Logik
- [ ] ROHPROTOKOLL.md Template-Befüllung
- [ ] Validierung der Output-Struktur

### Phase 4: KB-Integration (Specialista)
- [ ] Recherche-Logik für einzelne Parameter
- [ ] `filler_content.json` Matching
- [ ] Fallback-Håndtering
- [ ] Quellen-Tracking

### Phase 5: End-to-End (Alle)
- [ ] Komplette Sequenz testen
- [ ] Status-Board Integration
- [ ] Logging verbessern
- [ ] Dokumentation finalisieren

---

## Nächste Actions

### Softaware
- [ ] `generate_heilungsplan_pdf.py` CLI-Args implementieren
- [ ] Error-Codes definieren (0=OK, 1=Input-Fehler, 2=PDF-Fehler)
- [ ] Test-PDF generieren

### Biblio
- [ ] Heartbeat-Script für Patientenakte-Erkennung
- [ ] Differenz-Erkennung implementieren
- [ ] `agent_task.py create specialista` Workflow

### Specialista
- [ ] PDF-Extraktion testen (Arztbrief.pdf von Dr. Wiegand)
- [ ] ROHPROTOKOLL-Template erstellen
- [ ] KB-Recherche pro Parameter

### Lumen (MC)
- [ ] Status-Board Format finalisieren
- [ ] Fehler-Escalation definieren
- [ ] Manuelle Anforderung-Kommando dokumentieren

---

## Anhang: Status-Codes

| Code | Bedeutung | Nächster Schritt |
|------|-----------|------------------|
| `WARTET_ROHPROTOKOLL` | Patientenakte erkannt | Specialista startet |
| `ROHPROTOKOLL_OK` | ROHPROTOKOLL fertig | KB-Recherche |
| `IN_ARBEIT` | Plan wird erstellt | Warteschlange |
| `WARTET_PDF` | Plan fertig | Softaware → PDF |
| `FERTIG` | Alles abgeschlossen | Ablage |
| `FEHLER` | Fehler aufgetreten | Retry/Escalation |

---

_V2 erstellt: 2026-04-04 von Specialista (Subagent)_  
_Konkretisiert: Trigger, Drei-Wege-Match, KB-Integration, Fehlerbehandlung_
