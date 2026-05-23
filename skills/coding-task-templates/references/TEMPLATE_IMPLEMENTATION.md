# Coding Task Template: Implementation

## Meta
- Project: {PROJECT_NAME}
- Version Target: {VERSION}
- Priority: {CRITICAL|HIGH|MEDIUM|LOW}
- Est. Duration: {X} minutes
- Domain: {CORE|INDEXING|SEARCH|LLM|CLI|INTEGRATION|ALL}

## Context
- Read First: {Liste von Dateien zum Lesen}
- Dependencies: {Welche Domains/Module müssen geladen sein?}
- Similar Patterns: {Existierende Implementationen als Vorlage}

---

## Task Type: Implementation

Requirements:
- [ ] {Konkrete Funktionalität 1}
- [ ] {Konkrete Funktionalität 2}
- [ ] {Konkrete Funktionalität 3}

Deliverables:
- [ ] Neue Dateien: {Liste}
- [ ] Geänderte Dateien: {Liste}

---

## Technical Constraints
- {Einschränkungen}
- {API-Versionen}
- {Breaking Changes?}

## Rollback Plan
- {Wie zurück?}
- {Was muss gesichert werden?}

## Checkpoints
- [ ] Nach Phase 1: {Zwischenstand speichern}
- [ ] Nach Phase 2: {Zwischenstand speichern}

## Verification
- [ ] Syntax-Check: `python3 -m py_compile {files}`
- [ ] Import-Test: `python3 -c "from {module} import {class}"`
- [ ] Unit tests: `pytest {test_path} -v`
- [ ] Integration test: {concrete test}

## Output
- Status-Datei: `~/.openfraime/workspace/.task_{TASK_ID}_status`
- Zusammenfassung in Chat
