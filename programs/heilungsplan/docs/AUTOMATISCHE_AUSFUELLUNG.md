# Plan: Automatische Template-Ausfüllung

**Status:** Planung  
**Erstellt:** 2026-04-03  
**Ziel:** Heilungsplan automatisch mit Arzt- und Patientendaten befüllen

---

## 1. Verzeichnisstruktur

```
~/.openfraime/workspace/arztdaten/
└── {arzt_id}_{name_kurz}/           # z.B. 001_Wiegand/
    ├── arzt.yaml                     # Arzt-Stammdaten
    └── {patient_id}/                  # z.B. ID00001_TEST/
        └── patient.yaml               # Patienten-Daten
```

### Arzt-Stammdaten (`arzt.yaml`)

```yaml
arzt_id: "001"
name: "Dr. Georg Wiegand"
strasse: "Marienpl. 1"
plz_ort: "33098 Paderborn"
telefon: "05251 25356"
status: "aktiv"
angelegt: "2026-04-03"
```

### Patienten-Daten (`patient.yaml`)

```yaml
patient_id: "ID00001_TEST"
# DSGVO: Kein Name aus Datenschutzgründen
arzt_id: "001"
status: "testdaten"
angelegt: "2026-04-03"
# Weitere Felder später erweiterbar
```

---

## 2. Template-Variablen

### Arzt-Variablen

| Variable | Quelle | Pflicht | Beispiel |
|----------|--------|---------|----------|
| `{{ARZT_NAME}}` | arzt.yaml | Ja | Dr. Georg Wiegand |
| `{{ARZT_STRASSE}}` | arzt.yaml | Ja | Marienpl. 1 |
| `{{ARZT_PLZ_ORT}}` | arzt.yaml | Ja | 33098 Paderborn |
| `{{ARZT_TEL}}` | arzt.yaml | Nein | 05251 25356 |

### Patienten-Variablen

| Variable | Quelle | Pflicht | Fallback |
|----------|--------|---------|----------|
| `{{PATIENT_ID}}` | patient.yaml | Ja | — |
| `{{PATIENT_NAME}}` | patient.yaml | Nein | "___________" |
| `{{BERICHT_DATUM}}` | Generierung | Ja | Aktuelles Datum |

---

## 3. Generator-Anpassung

### 3.1 Daten-Layer erstellen (`data_loader.py`)

```python
from pathlib import Path
import yaml
from typing import Optional, Dict

class ArztDatenLoader:
    """Lädt Arzt- und Patientendaten aus dem arztdaten-Verzeichnis."""
    
    BASE_PATH = Path("~/.openfraime/workspace/arztdaten").expanduser()
    
    def lade_arzt(self, arzt_id: str) -> Optional[Dict]:
        """Lädt Arzt-Daten aus {arzt_id}_*/arzt.yaml"""
        for arzt_dir in self.BASE_PATH.glob(f"{arzt_id}_*/"):
            arzt_yaml = arzt_dir / "arzt.yaml"
            if arzt_yaml.exists():
                with open(arzt_yaml) as f:
                    return yaml.safe_load(f)
        return None
    
    def lade_patient(self, arzt_id: str, patient_id: str) -> Optional[Dict]:
        """Lädt Patienten-Daten aus {arzt_id}_*/{patient_id}/patient.yaml"""
        for arzt_dir in self.BASE_PATH.glob(f"{arzt_id}_*/"):
            patient_yaml = arzt_dir / patient_id / "patient.yaml"
            if patient_yaml.exists():
                with open(patient_yaml) as f:
                    return yaml.safe_load(f)
        return None
    
    def template_variablen(self, arzt_id: str, patient_id: str) -> Dict[str, str]:
        """Generiert alle Template-Variablen für einen Patienten."""
        variablen = {}
        
        # Arzt-Daten
        arzt = self.lade_arzt(arzt_id)
        if arzt:
            variablen["ARZT_NAME"] = arzt.get("name", "")
            variablen["ARZT_STRASSE"] = arzt.get("strasse", "")
            variablen["ARZT_PLZ_ORT"] = arzt.get("plz_ort", "")
            variablen["ARZT_TEL"] = arzt.get("telefon", "")
        
        # Patienten-Daten
        patient = self.lade_patient(arzt_id, patient_id)
        if patient:
            variablen["PATIENT_ID"] = patient.get("patient_id", "")
            name = patient.get("name", "").strip()
            variablen["PATIENT_NAME"] = name if name else "___________"
        else:
            variablen["PATIENT_ID"] = patient_id
            variablen["PATIENT_NAME"] = "___________"
        
        # Bericht-Datum
        from datetime import date
        variablen["BERICHT_DATUM"] = date.today().strftime("%d.%m.%Y")
        
        return variablen
```

### 3.2 Template-Ausfüllung

```python
def fuelle_template(html: str, variablen: Dict[str, str], streng_modus: bool = False) -> str:
    """
    Ersetzt Template-Variablen durch Werte.
    
    Args:
        html: HTML-Template
        variablen: Dict mit {{VARIABLE}} -> wert
        streng_modus: Wenn True, Fehler wenn Variable nicht ersetzt
    
    Returns:
        Ausgefülltes HTML
    """
    import re
    
    # Alle Variablen im Template finden
    template_vars = set(re.findall(r'\{\{(\w+)\}\}', html))
    
    fehlende = []
    for var in template_vars:
        if var not in variablen:
            fehlende.append(var)
            if streng_modus:
                raise ValueError(f"Fehlende Variable: {var}")
    
    # Ersetzen
    for var, wert in variablen.items():
        html = html.replace(f"{{{{{var}}}}}", str(wert))
    
    # Undefinierte als leer markieren
    if streng_modus:
        for var in fehlende:
            html = html.replace(f"{{{{{var}}}}}", "[FEHLT]")
    
    return html
```

---

## 4. Patienten-Workflow

### Neuer Patient anlegen

```bash
# Verzeichnis erstellen
mkdir -p ~/.openfraime/workspace/arztdaten/001_Wiegand/ID00002

# patient.yaml erstellen
cat > ~/.openfraime/workspace/arztdaten/001_Wiegand/ID00002/patient.yaml << EOF
patient_id: "ID00002"
name: ""
arzt_id: "001"
status: "aktiv"
angelegt: "2026-04-03"
EOF
```

### Heilungsplan generieren

```python
from data_loader import ArztDatenLoader

loader = ArztDatenLoader()
variablen = loader.template_variablen("001", "ID00001_TEST")

with open("HEILUNGSPLAN_V3.html") as f:
    html = f.read()

html_ausgefuellt = fuelle_template(html, variablen)
```

---

## 5. Pflichtfelder & Fehlerbehandlung

### Pflichtfelder

| Kategorie | Feld | Streng-Modus | Normal-Modus |
|-----------|------|--------------|--------------|
| Arzt | name | ❌ Fehler | ❌ Fehler |
| Arzt | strasse | ⚠️ Warnung | Leer |
| Arzt | plz_ort | ❌ Fehler | ❌ Fehler |
| Patient | patient_id | ❌ Fehler | ❌ Fehler |
| Patient | name | ⚠️ Warnung | "___________" |

### Fehlerverhalten

```python
class TemplateFehler(ValueError):
    """Basis-Fehler für Template-Probleme."""
    pass

class FehlendePflichtfeld(TemplateFehler):
    """Ein Pflichtfeld fehlt."""
    pass

class ArztNichtGefunden(TemplateFehler):
    """Arzt-ID existiert nicht."""
    pass

class PatientNichtGefunden(TemplateFehler):
    """Patienten-ID existiert nicht."""
    pass
```

### Empfohlene Konfiguration

```yaml
# config.yaml (optional)
template:
  streng_modus: false      # false = tolerant, true = strikt
  fehlende_name: "___________"
  warnung_bei_leer: true
```

---

## 6. Erweiterungsmöglichkeiten (Phase 2+)

### Geplant

- `{{PATIENT_GEBURTSDATUM}}` - für Altersberechnung
- `{{PATIENT_DIAGNOSE}}` - Hauptdiagnose
- `{{ARZT_EMAIL}}` - Kontakt
- `{{BEFUND_DATUM}}` - Datum der Laborwerte
- `{{UNTERSCHRIFT_BILD}}` - Arzt-Unterschrift als Base64

### Konfiguration pro Patient

```yaml
# patient.yaml erweitert
patient_id: "ID00001_TEST"
name: "Max Mustermann"
arzt_id: "001"
geburtsdatum: "1980-01-15"
diagnosen:
  - "Hypertonie"
  - "Diabetes Typ 2"
status: "aktiv"
```

---

## 7. Integration in bestehenden Generator

```python
# generate_heilungsplan_pdf.py - Anpassung

from data_loader import ArztDatenLoader

def generiere_mit_patient(arzt_id: str, patient_id: str, output_pdf: str):
    # 1. Template laden
    with open(TEMPLATE_PATH) as f:
        html = f.read()
    
    # 2. Daten laden
    loader = ArztDatenLoader()
    variablen = loader.template_variablen(arzt_id, patient_id)
    
    # 3. Template füllen
    html_ausgefuellt = fuelle_template(html, variablen)
    
    # 4. PDF generieren (bestehender Code)
    generiere_pdf(html_ausgefuellt, output_pdf)
```

---

## 8. Test-Szenarien

| Test | Eingabe | Erwartung |
|------|---------|-----------|
| Vollständige Daten | 001 + ID00001_TEST | Alle Variablen ersetzt |
| Fehlender Arzt | 999 + ID00001_TEST | Fehler: Arzt nicht gefunden |
| Fehlende Patient | 001 + ID99999 | Fehler: Patient nicht gefunden |
| Leerer Patientenname | 001 + Test-Patient mit name="" | `{{PATIENT_NAME}}` → "___________" |
| Fehlende Arzt-Tel | 001 + Patient (kein tel) | `{{ARZT_TEL}}` → leer |

---

## 9. Nächste Schritte

1. ✅ Plan erstellen (dieses Dokument)
2. ⬜ `data_loader.py` implementieren
3. ⬜ Template-Variablen in `HEILUNGSPLAN_V3.html` einbauen
4. ⬜ `generate_heilungsplan_pdf.py` anpassen
5. ⬜ Tests schreiben
6. ⬜ Dokumentation aktualisieren

---

## 10. Wichtige Hinweise

- **Keine Hardcoded-Werte im Template** — Alle Daten kommen aus YAML-Dateien
- **Toleranter Modus (Standard)** — System arbeitet auch mit unvollständigen Daten
- **Strenger Modus (optional)** — Für Qualitätskontrolle, wirft Fehler bei fehlenden Pflichtfeldern
- **Rückwärtskompatibilität** — Alte Templates ohne Variablen funktionieren weiterhin

---

## DSGVO-Update (2026-04-03)

**Entscheidung:** Keine Patientennamen speichern (DSGVO-konform)

### Angepasste Patienten-Daten:
```yaml
patient_id: "ID00001_TEST"
arzt_id: "001"
# KEIN name-Feld!
```

### Angepasste Template-Variable:
- `{{PATIENT_NAME}}` = immer "_____________" zum Handschreiben
- `{{PATIENT_ID}}` = Patienten-ID aus patient.yaml

