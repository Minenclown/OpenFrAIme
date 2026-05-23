# Coding Task Template: Fix After Analysis

## Meta
- Project: {PROJECT_NAME}
- Based on: {Pfad zur Analyse}
- Priority: {CRITICAL|HIGH|MEDIUM|LOW}
- Est. Duration: {X} minutes

## Context
- Analysis: {Pfad zur Analyse-Datei}
- Root-Cause: {Kurze Beschreibung}

---

## Task Type: Fix

Fix-Plan:
- [ ] {Konkrete Änderung 1}
- [ ] {Konkrete Änderung 2}
- [ ] {Konkrete Änderung 3}

---

## Implementation

### Change 1
**File:** `{path}`
**Change:** {description}
```python
# Before:
{old_code}

# After:
{new_code}
```

### Change 2
**File:** `{path}`
**Change:** {description}
```python
# Before:
{old_code}

# After:
{new_code}
```

## Rollback Plan
- {Wie rückgängig machen?}
- {Backup vorhanden?}

## Verification
- [ ] Syntax-Check: `python3 -m py_compile {files}`
- [ ] Import-Test: `python3 -c "from {module} import {class}"`
- [ ] Reproducer läuft jetzt durch
- [ ] Regression tests: `pytest {test_path}`

## Output
- Status-Datei: `~/.openfraime/workspace/.task_{TASK_ID}_status`
- Zusammenfassung in Chat
