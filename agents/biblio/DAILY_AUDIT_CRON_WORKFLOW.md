# Daily KB Audit Workflow

Dieser Cron-Job läuft täglich um 08:00 UTC und führt einen Audit der KB-Infrastruktur durch.

## Schritte

1. **Prüfe KB-Struktur**
   - Gibt es `~/.openfraime/kb/library/`?
   - Enthält `knowledge.db` die erwarteten Tabellen (`files`, `file_sections`, etc.)?
   - Vergleiche mit Backups in `~/.openfraime/kb/backups/`

2. **Führe Audit-Skripte aus**
   - `python3 kb_full_audit.py` (aus `~/.openfraime/agents/biblio/`)
   - `python3 kb_ghost_scanner.py` (aus `~/.openfraime/agents/biblio/`)

3. **Prüfe Chroma DB**
   - Größe und Datum von `chroma.sqlite3`
   - Vergleiche `library/chroma_db/` mit `chroma_db/`

4. **Bericht erstellen**
   - Speichere unter `memory/YYYY-MM-DD.md`
   - Benachrichtige User bei kritischen Problemen

## Bekannte Probleme

- Audit-Skripte zeigen auf falsche DB (`~/projects/kb-framework/kb/library/biblio.db` statt `~/.openfraime/kb/knowledge.db`)
- Ghost-Scanner meldet 16,704 Geister-Dateien — aber nur weil er `biblio.db` (0 Einträge) prüft statt `knowledge.db` (325 Dateien)
- Haupt-DB ist `~/.openfraime/kb/knowledge.db`, Backups in `~/.openfraime/libBackup/`
- `library/chroma_db/` existiert als veraltete Kopie (184 KB) – Haupt-DB ist `chroma_db/` (72 MB)
- Foreign Keys sind deaktiviert (SQLite-Standard, kein kritischer Fehler)
