# Daily Audit Cron Workflow (v3.0)

> **Status:** Korrigiert — Keine automatische Löschung
> **Stand:** 2026-04-04

---

## Kernprinzip

> **KEINE automatische Löschung von KB-Einträgen oder Dateien**
> Jede Löschung braucht Lumen's explizite Entscheidung

---

## Orphan-Typen (3 Typen)

| Typ | Bedeutung | KB | Datei | Aktion |
|-----|-----------|-----|-------|--------|
| **A** | Neue Datei | ✗ | ✓ | → Indexieren |
| **B** | Fehlende Datei | ✓ | ✗ | → Lumen melden |
| **C** | Pfad-Mismatch | ✓ | ✓ | → Lumen melden |

---

## Workflow-Schritte

### Phase 0: Delta-Vorprüfung (10:00 - 10:02)
```
0.1  Lese last_audit aus biblio_state.json
0.2  Prüfe Vollscan-Bedingungen (Sonntag oder force_fullscan=true)
0.3  FILTERN: Nur Dateien mit last_modified > last_audit
0.4  STATUS:
     → Keine Änderungen → "Alles ok" → STOP
     → Änderungen gefunden → Weiter mit Phase 1
```

### Phase 1: Biblio Investigiert (10:00 - 10:10)
```
1.1  Typ A: Dateien ohne KB-Eintrag finden
     → find library/ -type f | vergleiche mit KB
     → Output: new_files[]

1.2  Typ B: KB-Einträge ohne Datei finden
     → Für jeden KB-Eintrag: existiert die Datei?
     → Output: missing_files[]

1.3  Typ C: Pfad-Mismatches finden
     → Stimmt gespeicherter Pfad mit tatsächlichem überein?
     → Output: path_conflicts[]

### Output: projektplanung/AUDIT_REPORTS/{datum}_pruefbericht.json
{
  "timestamp": "ISO8601",
  "mode": "delta|fullscan",
  "new_files": [{ "path": "...", "reason": "not_in_kb" }],
  "missing_files": [{ "kb_path": "...", "possible_reasons": ["renamed", "moved", "deleted"] }],
  "path_conflicts": [{ "kb_path": "...", "actual_path": "..." }],
  "summary": "..."
}
```

### Phase 2: Specialista Analysiert (10:10 - 10:20)
```
2.1  Für Typ A (neue Dateien):
     → Vorschlag: "indexieren" oder "ignorieren"

2.2  Für Typ B (fehlende Dateien):
     → Mögliche Gründe analysieren
     → Vorschlag: IMMER Lumen fragen

2.3  Für Typ C (Pfad-Konflikte):
     → Vorschlag: Lumen fragen

### Output: projektplanung/AUDIT_REPORTS/{datum}_loesungsplan.json
{
  "timestamp": "ISO8601",
  "auto_actions": [
    { "type": "index", "target": "...", "reason": "..." }
  ],
  "lumen_decisions_needed": [
    { "type": "missing_file", "kb_path": "...", "reason": "...", "suggestion": "..." },
    { "type": "path_conflict", "kb_path": "...", "actual_path": "...", "suggestion": "..." }
  ]
}
```

### Phase 3: Biblio Setzt Um (10:20 - 10:30)
```
3.1  Auto-Aktionen ausführen (nur Typ A: indexieren)
3.2  Lumen-Entscheidungen sammeln für Reporting
3.3  State aktualisieren
```

### Phase 4: Lumen Entscheidet (10:30)
```
4.1  Zusammenfassung:
     → Neue Dateien: N (davon indexiert: M)
     → Fehlende Dateien: N → Lumen muss entscheiden
     → Pfad-Konflikte: N → Lumen muss entscheiden

4.2  Für jede Lumen-Entscheidung:
     → "KB zeigt auf: /pfad/datei.pdf — existiert nicht"
     → "Möglicher Grund: [Analyse]"
     → "Aktion: [Vorschlag]"
     → Buttons: [KB-Eintrag löschen] [Pfad korrigieren] [Ignorieren]
```

---

## Wichtige Regeln

1. **Niemals automatisch löschen** — weder KB-Einträge noch Dateien
2. **Immer Lumen fragen** bei Typ B (fehlende Datei) und Typ C (Pfad-Mismatch)
3. **Nur auto-indexieren** für Typ A (neue Dateien)
4. **Volle Transparenz** — Lumen sieht alle Funde und Vorschläge

---

## State-Datei

```json
// ~/.openfraime/workspace/biblio_state.json
{
  "last_audit": "2026-04-04T10:00:00Z",
  "last_fullscan": "2026-04-05T10:00:00Z",
  "files_checked_normal": 15,
  "files_checked_full": 969,
  "issues_found": 3,
  "pending_lumen_decisions": 2
}
```

---

## Reporting an Lumen

### Telegram-Format (10:30)

```
📊 *Daily Audit* — {Datum}
🔍 Modus: {delta|fullscan}

━━━━━━━━━━━━━━━━━━

📁 *KB Status:*
• {total} Dateien indexiert
• {provider_Lumen} Lumen, {provider_Georg} Georg

🆕 *Neue Dateien gefunden:*
• {n} (davon {m} indexiert)

⚠️ *Lumen-Entscheidungen nötig:*

1. *Fehlende Datei*
   KB-Pfad: /pfad/datei.pdf
   Grund: [Analyse]
   → [KB säubern] [Pfad korrigieren] [Ignorieren]

━━━━━━━━━━━━━━━━━━
🔄 Nächster Audit: morgen 10:00
```

