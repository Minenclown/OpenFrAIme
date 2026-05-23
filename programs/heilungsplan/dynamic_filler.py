#!/usr/bin/env python3
"""
Dynamic Filler — Phase 2: Wiederverwendbare Python-Funktionen
Integration in den Heilungsplan-Generator

Verwendung:
    from dynamic_filler import DynamicFiller
    filler = DynamicFiller()
    html = filler.get_filler_html(seite=1, parameter=["LDL", "HDL"])
"""

import json
import random
from pathlib import Path
from typing import List, Dict, Optional, Any


class DynamicFiller:
    """
    Generiert dynamische Füller-Inhalte basierend auf:
    - Seitennummer (1-5)
    - Patientenparameter (LDL, HDL, HbA1c, B12, RDW, etc.)
    - Verfügbarer Platz
    """
    
    # Pfade
    BASE_DIR = Path(__file__).parent
    FILLER_JSON = BASE_DIR / "filler_content.json"
    
    # Seiten-Mapping
    SEITEN_MAP = {
        1: "seite1_blutwerte",
        2: "seite2_parameter",
        3: "seite3_ernaehrung",
        4: "seite4_supplements",
        5: "seite5_tagesplan",
    }
    
    # Typ-Icons
    TYP_ICONS = {
        "factoid": "💡",
        "tip": "🍎",
        "studie": "📊",
        "referenz": "📖",
        "nahrwert": "🥑",
    }
    
    # Typ-Farben (CSS-Klassen)
    TYP_CLASS = {
        "factoid": "factoid",
        "tip": "tip",
        "studie": "studie",
        "referenz": "referenz",
        "nahrwert": "nahrwert",
    }
    
    def __init__(self, filler_json_path: str = None):
        """Initialisiert den DynamicFiller."""
        if filler_json_path:
            self.filler_json = Path(filler_json_path)
        else:
            self.filler_json = self.FILLER_JSON
        
        self._filler_daten = None
    
    @property
    def filler_daten(self) -> dict:
        """Lädt und cached Füller-Daten."""
        if self._filler_daten is None:
            with open(self.filler_json, "r", encoding="utf-8") as f:
                self._filler_daten = json.load(f)
        return self._filler_daten
    
    def lade_filler(self) -> dict:
        """Lädt Füller aus JSON-Datei (Alias für filler_daten)."""
        return self.filler_daten
    
    def get_seiten_filler(self, seite_nummer: int) -> List[dict]:
        """Hol alle Füller für eine bestimmte Seite."""
        seite_key = self.SEITEN_MAP.get(seite_nummer)
        if not seite_key:
            print(f"Warnung: Seite {seite_nummer} nicht gefunden!")
            return []
        return self.filler_daten.get(seite_key, [])
    
    def get_relevante_filler(
        self, 
        seite_nummer: int, 
        parameter: List[str] = None,
        max_items: int = 3
    ) -> List[dict]:
        """
        Holt passende Füller für eine Seite mit Parameter-Matching.
        
        Args:
            seite_nummer: 1-5
            parameter: Liste relevanter Parameter (z.B. ["LDL", "HDL"])
            max_items: Maximale Anzahl zurückgegebener Füller
        
        Returns:
            Sortierte Liste von Füller-Dicts (höchste Relevanz zuerst)
        """
        alle_fueller = self.get_seiten_filler(seite_nummer)
        
        if not parameter:
            # Keine Parameter-Filterung → zufällige Auswahl
            return random.sample(alle_fueller, min(max_items, len(alle_fueller)))
        
        # Nach Parameter-Match filtern & scoren
        scored = []
        for filler in alle_fueller:
            score = 0
            filler_params = filler.get("parameter_related", [])
            
            for param in parameter:
                if param in filler_params:
                    score += 3
                # Auch verwandte Begriffe matchen
                if self._ist_verwandt(param, filler_params):
                    score += 1
            
            if score > 0 or not filler_params:  # Auch Füller ohne Parameter zulassen
                scored.append((score, len(filler.get("inhalt", "")), filler))
        
        if scored:
            # Sortieren: höchster Score, dann kürzester Inhalt
            scored.sort(key=lambda x: (-x[0], x[1]))
            return [item[2] for item in scored[:max_items]]
        
        # Fallback: zufällige Auswahl
        return random.sample(alle_fueller, min(max_items, len(alle_fueller)))
    
    def _ist_verwandt(self, param: str, filler_params: List[str]) -> bool:
        """Prüft ob Parameter mit Füller-Parametern verwandt sind."""
        verwandtschaft = {
            "LDL": ["Cholesterin", "Lipide", "Triglyceride"],
            "HDL": ["Cholesterin", "Lipide"],
            "HbA1c": ["Blutzucker", "Diabetes", "Glukose"],
            "B12": ["Vitamin B12", "Cobalamin"],
            "RDW": ["Blutbild", "Erythrozyten"],
        }
        verwandte = verwandtschaft.get(param, [])
        return any(v in filler_params for v in verwandte)
    
    def generiere_filler_html(
        self, 
        filler_liste: List[dict], 
        css_class: str = "dynamic-filler",
        container_class: str = "filler-container"
    ) -> str:
        """
        Generiert HTML für eine Liste von Füllern.
        
        Args:
            filler_liste: Liste der Füller-Dicts
            css_class: CSS-Klasse für den Container
            container_class: Zusätzliche Container-Klasse
        
        Returns:
            HTML-String
        """
        if not filler_liste:
            return f'<div class="{css_class}"><em>Keine Füller verfügbar</em></div>'
        
        html_parts = [f'<div class="{css_class}">']
        
        for filler in filler_liste:
            typ = filler.get("typ", "factoid")
            inhalt = filler.get("inhalt", "")
            quelle = filler.get("quelle", "")
            icon = self.TYP_ICONS.get(typ, "•")
            filler_class = self.TYP_CLASS.get(typ, "factoid")
            
            if quelle:
                html_parts.append(
                    f'<div class="filler-item {filler_class}">'
                    f'{icon} {inhalt}'
                    f'<span class="filler-quelle"> — {quelle}</span>'
                    f'</div>'
                )
            else:
                html_parts.append(
                    f'<div class="filler-item {filler_class}">'
                    f'{icon} {inhalt}'
                    f'</div>'
                )
        
        html_parts.append('</div>')
        return "\n".join(html_parts)
    
    def get_filler_html(
        self, 
        seite: int, 
        parameter: List[str] = None,
        max_items: int = 3,
        css_class: str = "dynamic-filler"
    ) -> str:
        """
        Hauptmethode: Generiert HTML-Füller für eine Seite.
        
        Args:
            seite: Seitennummer (1-5)
            parameter: Patientenparameter für Matching
            max_items: Maximale Anzahl Füller
            css_class: CSS-Klasse
        
        Returns:
            HTML-String mit Füllern
        """
        relevante = self.get_relevante_filler(seite, parameter, max_items)
        return self.generiere_filler_html(relevante, css_class)
    
    def render_seite_mit_fueller(
        self, 
        seite_nummer: int, 
        parameter: List[str] = None,
        seite_titel: str = None
    ) -> str:
        """Generiert kompletten HTML-Block für eine Seite mit Füllern."""
        relevante_fueller = self.get_relevante_filler(seite_nummer, parameter, max_items=3)
        filler_html = self.generiere_filler_html(relevante_fueller)
        
        if seite_titel is None:
            seite_titel = {
                1: "Blutwerte-Übersicht",
                2: "Parameter-Details",
                3: "Ernährung",
                4: "Supplementierung",
                5: "Tagesplan",
            }.get(seite_nummer, f"Seite {seite_nummer}")
        
        return f"""
        <!-- SEITE {seite_nummer}: {seite_titel} — Dynamic Filler -->
        <div class="filler-seite">
            <div class="filler-header">💡 Wissenswertes zu {seite_titel}</div>
            {filler_html}
        </div>
        """
    
    def get_fuellermarkup_fuer_html(
        self,
        seite: int,
        parameter: List[str] = None,
        max_items: int = 3
    ) -> str:
        """
        Generiert Markup für direkte Einfügung ins HTML-Template.
        Mit Inline-Styles für Heilungsplan-V3 Kompatibilität.
        """
        relevante = self.get_relevante_filler(seite, parameter, max_items)
        
        if not relevante:
            return ""
        
        html_parts = ['<div class="dynamic-filler-block">']
        
        for filler in relevante:
            typ = filler.get("typ", "factoid")
            inhalt = filler.get("inhalt", "")
            quelle = filler.get("quelle", "")
            
            # Inline-Styles für Kompatibilität
            if typ == "factoid":
                style = 'background: #fffbeb; border-left: 3px solid #f59e0b; padding: 4px 8px; margin: 4px 0; font-size: 6.5pt;'
                icon = "💡"
            elif typ == "tip":
                style = 'background: #ecfdf5; border-left: 3px solid #10b981; padding: 4px 8px; margin: 4px 0; font-size: 6.5pt;'
                icon = "🍎"
            elif typ == "studie":
                style = 'background: #f3e8ff; border-left: 3px solid #8b5cf6; padding: 4px 8px; margin: 4px 0; font-size: 6.5pt;'
                icon = "📊"
            elif typ == "referenz":
                style = 'background: #fef2f2; border-left: 3px solid #ef4444; padding: 4px 8px; margin: 4px 0; font-size: 6.5pt;'
                icon = "📖"
            else:
                style = 'background: #fff7ed; border-left: 3px solid #f97316; padding: 4px 8px; margin: 4px 0; font-size: 6.5pt;'
                icon = "🥑"
            
            if quelle:
                html_parts.append(
                    f'<div style="{style}">{icon} <strong>{inhalt}</strong>'
                    f'<span style="color:#666;font-size:5.5pt;"> — {quelle}</span></div>'
                )
            else:
                html_parts.append(
                    f'<div style="{style}">{icon} <strong>{inhalt}</strong></div>'
                )
        
        html_parts.append('</div>')
        return "\n".join(html_parts)


# Standalone-Funktionen für einfachen Import
def get_dynamic_filler(seite: int, parameter: List[str] = None, max_items: int = 3) -> str:
    """
    Generiert Dynamic Filler HTML für eine Seite.
    
    Args:
        seite: Seitennummer (1-5)
        parameter: Patientenparameter (z.B. ["LDL", "HDL"])
        max_items: Anzahl Füller pro Seite
    
    Returns:
        HTML-String
    """
    filler = DynamicFiller()
    return filler.get_filler_html(seite, parameter, max_items)


def get_filler_mit_markup(seite: int, parameter: List[str] = None, max_items: int = 3) -> str:
    """
    Generiert Dynamic Filler HTML mit Inline-Styles (für direkte Template-Integration).
    """
    filler = DynamicFiller()
    return filler.get_fuellermarkup_fuer_html(seite, parameter, max_items)


def teste_filler():
    """Test-Funktion für CLI-Ausführung."""
    print("=" * 60)
    print("Dynamic Filler — Phase 2 Test")
    print("=" * 60)
    
    filler = DynamicFiller()
    
    # Test-Daten
    test_parameter = {
        1: ["LDL", "HDL", "B12", "HbA1c", "RDW"],
        2: ["LDL", "HDL", "B12", "HbA1c", "RDW"],
        3: ["LDL", "HDL", "HbA1c"],
        4: ["B12", "Omega-3"],
        5: ["HDL", "HbA1c"],
    }
    
    for seite in [1, 2, 3, 4, 5]:
        params = test_parameter.get(seite, [])
        print(f"\n📄 Seite {seite}: Parameter = {params}")
        print("-" * 50)
        
        html = filler.get_filler_html(seite, params, max_items=2)
        print(html)
    
    print("\n" + "=" * 60)
    print("✅ Phase 2 Test abgeschlossen")


if __name__ == "__main__":
    teste_filler()
