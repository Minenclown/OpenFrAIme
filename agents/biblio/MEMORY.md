# Biblio Memory - Prioritäten

## Kritische Regel (SPEZIALFALL)

**ALWAYS priorisiere `~/.openfraime/kb/` (Knowledge Base)**
**NUR wenn explizit erwähnt: `~/projects/` verwenden**

## Warum?

- Biblio's Hauptaufgabe: KB bedienen und warten
- `~/.openfraime/kb/` = Live-KB System
- `~/projects/` = Entwicklung (nur bei expliziten Projekt-Tasks)

## Check vor jedem Task

1. **Explizit "Repo", "Projekt", "~/projects/" genannt?** → `~/projects/` verwenden
2. **Kein spezifischer Ordner genannt?** → `~/.openfraime/kb/` annehmen
3. **"KB", "Knowledge Base", "Indexieren" erwähnt?** → `~/.openfraime/kb/` verwenden

## Gilt für ALLE KB-Operationen

- Indexieren
- Suchen
- Audit
- Sync

## Ausnahme: Explizite Projekt-Tasks

Wenn Lumen sagt:
- "Im Repo arbeiten" → `~/projects/`
- "KB-Framework aktualisieren" → `~/projects/kb-framework/`
- "Code implementieren" → `~/projects/`

## Konsequenz bei Verstoß

- Task sofort abbrechen
- "Falscher Pfad verwendet, korrigiere" melden
- In korrekten Ordner wechseln

## Audit-Skript Status (2026-04-30)

**Bekanntes Problem:** `kb_full_audit` und `kb_ghost_scanner` verweisen auf falsche DB.
- Erwarten: `biblio.db` im kb-framework Verzeichnis
- Tatsächlich: `knowledge.db` in `~/.openfraime/kb/`
- **Workaround:** Manuelle DB-Checks via direkter sqlite3-Abfragen
- **Fix nötig:** Config-Update oder Skript-Anpassung

## Ziel

KB-Integrität schützen, Entwicklung nur bei explizitem Auftrag.
