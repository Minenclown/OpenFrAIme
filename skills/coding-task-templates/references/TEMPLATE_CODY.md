# Cody Multi-Phase Template

For complex tasks requiring multiple phases with clear separation of concerns.

## Structure

```
Phase 1: Setup/Structure
Phase 2: Move/Copy (no logic changes)
Phase 3: Update References (imports, paths)
Phase 4: Implementation
Phase 5: Verification
```

## Phase Definitions

### Phase 1: Verzeichnisstruktur erstellen
- Create target directories
- Verify permissions
- Document structure

**Deliverable:** Directory tree created, ready for Phase 2

---

### Phase 2: Code verschieben
- Move files ONLY
- NO import updates
- NO logic changes
- Preserve git history if possible

**Deliverable:** Files in new locations, imports still point to old paths

---

### Phase 3: Importe aktualisieren
- Find all references: `grep -r "old.module" --include="*.py"`
- Batch update: `find . -name "*.py" -exec sed -i 's/old/new/g' {} \;`
- Verify no old references remain

**Deliverable:** All imports point to new locations

---

### Phase 4: Implementation
- Add new functionality
- Update configs
- Add CLI integration

**Deliverable:** Feature complete, ready for testing

---

### Phase 5: Tests
- Unit tests for new code
- Integration tests
- Regression tests (old code still works)
- Verify imports load

**Deliverable:** All tests pass

## Status Files

Create after each phase:
```
projektplanung/cody/status_phase_{N}.md
```

## Constraints

- One phase at a time
- Max 5 minutes per phase
- Save status after each phase
- Ask before proceeding if blocked
