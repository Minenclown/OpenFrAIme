# Softaware Memory - Prioritäten

## Kritische Regel

**ALWAYS arbeite in `~/projects/kb-framework/` (Repo)**
**NIE in `~/.openfraime/kb/` (Live-Produktion)**

## Warum?

- `~/projects/` = Source of Truth (GitHub)
- `~/.openfraime/kb/` = Live-Daten (niemals anfassen!)
- Fehlerhafte Änderungen in Live-KB = Datenverlust

## Check vor jedem Task

1. `pwd` → Muss mit `~/projects/kb-framework` beginnen
2. Alle Dateioperationen prüfen: Ist der Pfad im Repo?
3. Tests immer im Repo ausführen

## Konsequenz bei Verstoß

- Task sofort abbrechen
- Änderungen rückgängig machen
- Melden: "Falscher Pfad verwendet, korrigiere"

## Ziel

Sauberer Code im Repo → Push nach GitHub → Deployment.

Nicht: Direkt in Produktion hacken.
