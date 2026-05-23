#!/usr/bin/env python3
"""
Data Loader für Heilungsplan - Lädt Arzt- und Patientendaten aus YAML
"""

from pathlib import Path
import yaml
from typing import Optional, Dict
from datetime import date


class ArztDatenLoader:
    """Lädt Arzt- und Patientendaten aus dem arztdaten-Verzeichnis."""
    
    BASE_PATH = Path("~/.openfraime/workspace/arztdaten").expanduser()
    
    def lade_arzt(self, arzt_id: str) -> Optional[Dict]:
        """Lädt Arzt-Daten aus {arzt_id}_*/arzt.yaml"""
        for arzt_dir in self.BASE_PATH.glob(f"{arzt_id}_*/"):
            arzt_yaml = arzt_dir / "arzt.yaml"
            if arzt_yaml.exists():
                with open(arzt_yaml, encoding='utf-8') as f:
                    return yaml.safe_load(f)
        return None
    
    def lade_patient(self, arzt_id: str, patient_id: str) -> Optional[Dict]:
        """Lädt Patienten-Daten aus {arzt_id}_*/{patient_id}/patient.yaml"""
        for arzt_dir in self.BASE_PATH.glob(f"{arzt_id}_*/"):
            patient_yaml = arzt_dir / patient_id / "patient.yaml"
            if patient_yaml.exists():
                with open(patient_yaml, encoding='utf-8') as f:
                    return yaml.safe_load(f)
        return None
    
    def template_variablen(self, arzt_id: str, patient_id: str) -> Dict[str, str]:
        """
        Generiert alle Template-Variablen für einen Patienten.
        
        DSGVO: PATIENT_NAME ist immer "_____________" - kein echter Name!
        """
        variablen = {}
        
        # Arzt-Daten
        arzt = self.lade_arzt(arzt_id)
        if arzt:
            variablen["ARZT_NAME"] = arzt.get("name", "")
            variablen["ARZT_STRASSE"] = arzt.get("strasse", "")
            variablen["ARZT_PLZ_ORT"] = arzt.get("plz_ort", "")
            variablen["ARZT_TEL"] = arzt.get("telefon", "")
        else:
            variablen["ARZT_NAME"] = ""
            variablen["ARZT_STRASSE"] = ""
            variablen["ARZT_PLZ_ORT"] = ""
            variablen["ARZT_TEL"] = ""
        
        # Patienten-Daten
        patient = self.lade_patient(arzt_id, patient_id)
        if patient:
            variablen["PATIENT_ID"] = patient.get("patient_id", patient_id)
            # DSGVO: KEIN echter Name! Immmer "_____________"
            variablen["PATIENT_NAME"] = "_____________"
        else:
            variablen["PATIENT_ID"] = patient_id
            variablen["PATIENT_NAME"] = "_____________"
        
        # Bericht-Datum
        variablen["BERICHT_DATUM"] = date.today().strftime("%d.%m.%Y")
        
        return variablen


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


# Convenience-Funktionen
def lade_arzt(arzt_id: str) -> dict:
    """Lädt Arzt-Daten aus arztdaten/{arzt_id}/arzt.yaml"""
    loader = ArztDatenLoader()
    return loader.lade_arzt(arzt_id) or {}


def lade_patient(arzt_id: str, patient_id: str) -> dict:
    """Lädt Patienten-Daten"""
    loader = ArztDatenLoader()
    return loader.lade_patient(arzt_id, patient_id) or {}


if __name__ == "__main__":
    # Test
    loader = ArztDatenLoader()
    
    # Test mit Dr. Wiegand
    arzt = loader.lade_arzt("001")
    print(f"Arzt geladen: {arzt}")
    
    patient = loader.lade_patient("001", "ID00001_TEST")
    print(f"Patient geladen: {patient}")
    
    variablen = loader.template_variablen("001", "ID00001_TEST")
    print(f"Template-Variablen: {variablen}")
