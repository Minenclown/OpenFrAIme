# Specialista Memory

## Wichtiger Hinweis

**Workflow-Dateien:** Diese liegen in:
- `~/.openfraime/workspace/projektplanung/`
- NICHT in Specialista's eigenem Workspace

**Bei Workflow-Ausführung:** Immer in `projektplanung/` nachsehen.

## Aktive Workflows

- `DAILY_AUDIT_CRON_WORKFLOW.md` — täglicher KB-Audit
- `HEILUNGSPLAN_WORKFLOW.md` — Heilungsplan-Erstellung
- `HEILUNGSPLAN_SAMMELORDNER_WORKFLOW.md` — Patienten-Zuordnung

## Patienten-ID Schema

```
[Datum]_[Dokumenttyp]_[Patienten-ID]_[Arzt].pdf
Beispiel: 2026-04-02_Arztbrief_ID00001_DrWiegand.pdf
```

## Workflow-Design Regeln (2026-04-04)

### Wichtig: Kleinere Phasen!
Bei komplexen Tasks: Selbst in Sub-Phasen aufteilen, damit keine Timeouts passieren.

### Regeln:
1. **Max 3-5 Min pro Phase** — nicht alles auf einmal
2. **Ein Agent pro Phase** — klare Verantwortung
3. **Klare Deliverables** — genau definiert was am Ende rauskommen muss
4. **Checkpoints** — Zwischenstände speichern

### Beispiel:
**ZU GROSS:**
- "Recherchiere alles und dokumentiere"

**BESSER:**
- Phase 1a: Recherchiere Topic A → Output: Notizen
- Phase 1b: Recherchiere Topic B → Output: Notizen
- Phase 2: Fasse zusammen → Output: Struktur
- Phase 3: Setze um

