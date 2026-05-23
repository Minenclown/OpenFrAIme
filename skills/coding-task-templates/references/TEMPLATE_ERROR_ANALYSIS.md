# Coding Task Template: Error Analysis

## Meta
- Project: {PROJECT_NAME}
- Priority: {CRITICAL|HIGH|MEDIUM|LOW}
- Est. Duration: {X} minutes
- Domain: {CORE|INDEXING|SEARCH|LLM|CLI|INTEGRATION|ALL}

## Context
- Read First: {Liste von Dateien zum Lesen}
- Related Issues: {Verwandte Tickets/PRs}

---

## Task Type: Error Analysis

Symptoms:
- {Was passiert? Hängt? Crash? Falsches Ergebnis?}
- {Error Message}
- {Wann tritt es auf?}

Scope:
- [ ] Dateien lesen und verstehen
- [ ] Reproducer erstellen (minimaler Testfall)
- [ ] Root-Cause identifizieren

---

## Analysis Steps

1. **Gather Evidence**
   - Logs: `{log_path}`
   - Stack traces
   - Configuration: `{config_path}`

2. **Reproduce**
   - Minimal case: `{steps}`
   - Expected: {expected}
   - Actual: {actual}

3. **Isolate**
   - Last known good: {version/commit}
   - First bad: {version/commit}
   - Bisect if needed

4. **Root Cause**
   - File: {file}
   - Line: {line}
   - Problem: {description}

## Deliverables
- [ ] Analyse-Bericht: `{Pfad}`
- [ ] Reproducer-Skript: `{Pfad}`

## Output
- Status-Datei: `~/.openfraime/workspace/.task_{TASK_ID}_status`
- Zusammenfassung in Chat
