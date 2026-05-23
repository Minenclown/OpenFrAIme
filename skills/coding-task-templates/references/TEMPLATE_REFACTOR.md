# Coding Task Template: Refactor

## Meta
- Project: {PROJECT_NAME}
- Priority: {CRITICAL|HIGH|MEDIUM|LOW}
- Est. Duration: {X} minutes
- Risk: {LOW|MEDIUM|HIGH}

## Context
- Read First: {Liste von Dateien}
- Tests: {Vorhandene Testabdeckung}

---

## Task Type: Refactor

Ziel: {Warum? Performance? Lesbarkeit? Dead-Code?}
Risiko: {Breaking Changes?}

---

## Plan

### ⚠️ Kontextfenster-Regel (kritisch für Agenten-Tasks)

**Max. 1-2 Dateien pro Phase** oder **max. 500 Code-Zeilen Gesamt.**

Wenn ein Fix mehr als 2 Dateien oder 500 Zeilen betrifft → in Sub-Phasen aufteilen.

Warum: Agenten scheitern bei zu vielen Dateien gleichzeitig (Kontextfenster-Überlastung → leere/abgebrochene Ergebnisse).

**Regel:**
- Kleine Fixes (1 Datei, <100 Zeilen): 1 Phase
- Mittlere Fixes (2 Dateien, <300 Zeilen): 1 Phase
- Große Fixes (3+ Dateien, >300 Zeilen): In Sub-Phasen aufteilen

---

### Phase 1: Vorbereitung
- [ ] Tests schreiben/verifizieren (sollten vor Refactor grün sein)
- [ ] Backup erstellen
- [ ] Rollback-Plan dokumentieren

### Phase 2: Refactor (max. 2 Dateien pro Sub-Phase)
- [ ] {Konkrete Änderung 1 — max. 1 Datei}
- [ ] {Konkrete Änderung 2 — max. 1 Datei}
- [ ] {Konkrete Änderung 3 — max. 1 Datei}

**Wenn mehr als 2 Dateien:** Neue Phase 2b, 2c, etc. starten.

### Phase 3: Cleanup
- [ ] Alten Code entfernen
- [ ] Imports bereinigen
- [ ] Dokumentation aktualisieren

---

## Breaking Changes
- {Was ändert sich für Nutzer?}
- {Migration nötig?}

## Rollback Plan
- Branch: `{branch_name}`
- Backup: `{backup_path}`
- Command: `{rollback_command}`

## Checkpoints
- [ ] Nach Phase 1: Tests grün
- [ ] Nach Phase 2: Tests grün
- [ ] Nach Phase 3: Tests grün

## Verification
- [ ] Syntax-Check: `python3 -m py_compile {files}`
- [ ] Import-Test: `python3 -c "from {module} import {class}"`
- [ ] Alle Tests: `pytest {test_path}`
- [ ] Manuelle Prüfung: {was testen?}

## Output
- Status-Datei: `~/.openfraime/workspace/.task_{TASK_ID}_status`
- Zusammenfassung in Chat
