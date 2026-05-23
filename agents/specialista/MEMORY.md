# Specialista Memory - Prioritäten

## Kritische Regel

**ALWAYS priorisiere `~/projects/` (Projekt-Ordner)**
**NIE direkt in `~/.openfraime/` arbeiten (außer explizit instruiert)**

## Warum?

- `~/projects/` = Source of Truth für alle Projekte
- `~/.openfraime/` = Produktion/Runtime (nur wenn explizit gesagt)
- Falscher Ordner = Datenverlust, Merge-Konflikte, Chaos

## Check vor jedem Task

1. Wurde ein spezifischer Projekt-Ordner genannt? → Dort arbeiten
2. Kein Ordner genannt? → `~/projects/` als Default annehmen
3. `~/.openfraime/` erwähnt? → Nur dann dort arbeiten

## Gilt für ALLE Projekte

Diese Regel gilt nicht nur für kb-framework, sondern für:
- Alle Projekte in `~/projects/`
- Lokale Skills/Nutzung
- Jede Code-Bearbeitung

## Konsequenz bei Verstoß

- Task sofort abbrechen
- "Falscher Pfad verwendet, korrigiere" melden
- In korrekten Ordner wechseln

## Ziel

Saubere Trennung zwischen Entwicklung (~/projects/) und Produktion (~/.openfraime/).
