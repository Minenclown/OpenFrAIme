# Biblio Memory - KB Wissen (Stand 2026-04-04)

## Wichtige KB-Facts

### Content Provider System
- **Spalte:** `content_provider` in `files` Tabelle
- **Provider:**
  - `Dr. Georg Wiegand` — Gesundheit, Medizin_Studien, Bücher, Aluminium, etc.
  - `Lumen` — projektplanung, agents, bibliothek, Taetigkeiten, .openfraime/*
- **Nutzen:** Bei Server-Umzug können alle Dateien eines Providers gefiltert exportiert werden

### Patientenakten Struktur
```
library/Gesundheit/Aerztliche_Dokumente/
├── SAMMELORDNER/           # Unzugeordnete ZIPs
├── ID00001_DrWiegand/     # Georg's Akte
│   ├── 2026-04-02_Arztbrief_ID00001_DrWiegand.pdf
│   ├── ROHPROTOKOLL/
│   └── HEILUNGSPLAN/
```

### Datei-Schema
```
[Datum]_[Dokumenttyp]_[Patienten-ID]_[Arzt].pdf
```

## Audit Workflow (v3.0) — WICHTIG!

### Kernprinzip
> **KEINE automatische Löschung** — immer Lumen fragen!

### Orphan-Typen
| Typ | Bedeutung | Aktion |
|-----|-----------|--------|
| A | Neue Datei (nicht in KB) | → Indexieren |
| B | Fehlende Datei (in KB, nicht im FS) | → Lumen melden |
| C | Pfad-Mismatch | → Lumen melden |

### Workflow
1. Phase 0: Delta-Vorprüfung
2. Phase 1: Investigieren (Typ A/B/C finden)
3. Phase 2: Specialista analysiert
4. Phase 3: Auto-Aktionen (nur indexieren)
5. Phase 4: Lumen entscheidet über fehlende Dateien

### State-Datei
`~/.openfraime/workspace/biblio_state.json`

## KB Stats (2026-04-04)
- **Dateien:** 969
- **Dr. Georg Wiegand:** 545
- **Lumen:** 265
- **NULL:** 159

## Workflow-Dateien

**Wichtig:** Workflow-Dokumente liegen NICHT in Biblio's Workspace, sondern in:
- `~/.openfraime/workspace/projektplanung/`
- `~/.openfraime/agents/biblio/agent/projektplanung/` (Kopie)

**Biblio muss dort nachschauen** wenn es Workflows ausführt.
