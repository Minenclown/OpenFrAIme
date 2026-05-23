# Refactor-Workflow: KB-Ordnerstruktur

## Ziel
- `kb/knowledge_base/` → Delete (nur Redirect-Stubs)
- `src/library/` → `kb/framework/`
- Semantisch saubere Architektur: `kb/framework/` = Code-Gerüst, `kb/library/` = Nutzdaten

## Projekt-Kontext
- **Project:** `~/projects/kb-framework/`
- **Risk:** MEDIUM (Moving-Code + Path-Changes)
- **Est. Duration:** ~25-30 min (7 Phasen × 3-5 min)

---

## PHASE 1: Vorbereitung

### Actions
- [ ] Backup erstellen: `cp -r ~/projects/kb-framework ~/projects/kb-framework.backup.$(date +%Y%m%d_%H%M%S)`
- [ ] Tests laufen lassen: `cd ~/projects/kb-framework && pytest tests/ -q`
- [ ] Aktuelle Imports erfassen: `grep -r "from.*library\|import.*library" --include="*.py" .`

### Deliverables
- Backup am Zielort
- Baseline-Test-Status dokumentiert
- Import-Map erstellt

### Checkpoint
- ✅ Backup vorhanden
- ✅ Tests grün (oder bekannte Failures dokumentiert)

### Rollback
```bash
rm -rf ~/projects/kb-framework
mv ~/projects/kb-framework.backup.* ~/projects/kb-framework
```

---

## PHASE 2: knowledge_base/ löschen + Imports anpassen

### Actions
- [ ] `kb/knowledge_base/` Inhalt prüfen (was ist drin?)
- [ ] Redirect-Stub erstellen: `kb/knowledge_base/__init__.py` mit Deprecation-Warning
- [ ] Imports in allen `.py`-Dateien finden: `grep -rn "knowledge_base" --include="*.py"`
- [ ] Imports auf neuen Pfad oder Stub umbiegen

### Deliverables
- Redirect-Stub in `kb/knowledge_base/__init__.py`
- Angepasste Import-Statements

### Checkpoint
- ✅ Stub existiert mit Deprecation-Warning
- ✅ `python3 -c "import kb.knowledge_base"` funktioniert noch

### Rollback
```bash
# Stub entfernen, Original wiederherstellen aus Backup
```

---

## PHASE 3: src/library/ → kb/framework/ verschieben

### Actions
- [ ] `src/library/` Inhalt verifizieren
- [ ] `kb/framework/` erstellen
- [ ] Verschieben: `mv src/library/* kb/framework/`
- [ ] `src/library/` leeren (nur __init__.py mit Redirect-Stub)

### Deliverables
- `kb/framework/` enthält den ehemaligen `src/library/` Code
- `src/library/` enthält nur noch Redirect-Stub

### Checkpoint
- ✅ `ls kb/framework/` zeigt alle Dateien
- ✅ `python3 -c "import kb.framework"` erfolgreich

### Rollback
```bash
rm -rf kb/framework/
mv kb-framework.backup.*/src/library/ src/library/
```

---

## PHASE 4: Config-Anpassungen (KBConfig.pfade)

### Actions
- [ ] KBConfig-Datei finden: `find . -name "*config*.py" -o -name "*KB*.py"`
- [ ] Pfad-Referenzen zu `library` oder `src.library` finden
- [ ] Auf `kb.framework` oder `kb.library` anpassen
- [ ] Neue Ordnerstruktur dokumentieren

### Deliverables
- Angepasste Config-Dateien
- Pfad-Variablen zeigen auf neue Struktur

### Checkpoint
- ✅ Config lädt ohne Fehler
- ✅ Pfade existieren alle

### Rollback
```bash
# Config aus Backup wiederherstellen
```

---

## PHASE 5: Tests fixen

### Actions
- [ ] Tests laufen lassen: `pytest tests/ -v`
- [ ] Import-Fehler identifizieren
- [ ] Fix: Imports in Test-Dateien anpassen
- [ ] Fix: Pfade in Test-Fixtures anpassen

### Deliverables
- Alle Tests grün
- Keine Hardcoded-Pfade mehr

### Checkpoint
- ✅ `pytest tests/ -q` = 0 Failures

### Rollback
```bash
# Test-Dateien aus Backup
```

---

## PHASE 6: Dokumentation anpassen

### Actions
- [ ] README, DOCSTRING_INVENTORY, etc. prüfen
- [ ] Pfade aktualisieren: `src/library` → `kb/framework`
- [ ] Architektur-Doku aktualisieren

### Deliverables
- Alle Docs mit korrekten Pfaden
- Keine veralteten Referenzen

### Checkpoint
- ✅ Grep auf `src/library` = 0 Results
- ✅ Alle .md-Files reviewed

---

## PHASE 7: Verifikation + Cleanup

### Actions
- [ ] Vollständiger Test: `pytest tests/ -q`
- [ ] Import-Test: Alle Hauptmodule importieren
- [ ] Backup bereinigen (oder behalten)
- [ ] Status-Datei schreiben

### Deliverables
- ✅ Refactor abgeschlossen
- ✅ Tests grün
- ✅ Struktur-Checkpoint dokumentiert

---

## Verification Commands

```bash
# Syntax-Check
python3 -m py_compile kb/framework/*.py

# Import-Test
python3 -c "from kb.framework import batching, chroma_integration"

# Alle Tests
cd ~/projects/kb-framework && pytest tests/ -q

# Keine alten Pfade
grep -rn "src/library\|knowledge_base" --include="*.py" . | grep -v "backup\|\.pyc"
```

---

## Status-Tracking

Speichere nach jeder Phase:
```
~/.openfraime/workspace/.refactor_kb_status
```

Format:
```
PHASE_N=COMPLETED|TODO|FAILED
TIMESTAMP=...
NOTES=...
```
