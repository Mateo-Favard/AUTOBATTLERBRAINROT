"""
Classe abstraite pour toutes les races
Interface unifiée pour l'extensibilité
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional
from core.enums import RaceType, Kingdom, UnitType, FormationType, RacialFormationType
from core.utils import Vector2


class RaceBase(ABC):
    """Classe abstraite pour toutes les races"""
    
    def __init__(self, race_type: RaceType):
        self.race_type = race_type
        self.name = self.get_race_name()
        self.description = self.get_race_description()
        self.color = self.get_race_color()
        
        # Modificateurs raciaux
        self.stat_modifiers = self.get_stat_modifiers()
        
        # Compositions d'armée
        self.army_compositions = self.get_army_compositions()
        
        # Formations disponibles
        self.available_formations = self.get_available_formations()
        self.default_formations = self.get_default_formations()
    
    @abstractmethod
    def get_race_name(self) -> str:
        """Nom de la race"""
        pass
    
    @abstractmethod
    def get_race_description(self) -> str:
        """Description de la race"""
        pass
    
    @abstractmethod
    def get_race_color(self) -> Tuple[int, int, int]:
        """Couleur représentative de la race"""
        pass
    
    @abstractmethod
    def get_stat_modifiers(self) -> Dict[str, Dict[str, float]]:
        """Modificateurs de stats par type d'unité"""
        pass
    
    @abstractmethod
    def get_army_compositions(self) -> Dict[str, Dict[str, int]]:
        """Compositions d'armée disponibles pour cette race"""
        pass
    
    @abstractmethod
    def get_available_formations(self) -> List[FormationType]:
        """Formations disponibles pour cette race"""
        pass
    
    @abstractmethod
    def get_default_formations(self) -> Dict[RacialFormationType, FormationType]:
        """Formations par défaut par stance tactique"""
        pass
    
    def get_formation_for_stance(self, stance: RacialFormationType) -> FormationType:
        """Retourne la formation correspondant à une stance"""
        return self.default_formations.get(stance, self.available_formations[0])
    
    # races/race_base.py – remplace get_composition_for_stance
    def get_composition_for_stance(self, stance) -> Dict[str, int]:
        # accepte enum ou str, casse indifférente
        key_map = {
            "aggressive": "aggressive",
            "defensive": "defensive",
            "balanced": "balanced",
        }
        s = (stance.name if hasattr(stance, "name") else str(stance)).lower()
        comp_key = key_map.get(s, "balanced")
        comp = self.army_compositions or {}
        if comp_key in comp:
            return comp[comp_key]
        # fallback insensible à la casse
        lower_map = { (k.lower() if isinstance(k, str) else k): v for k, v in comp.items() }
        if comp_key in lower_map:
            return lower_map[comp_key]
        # derniers recours
        if "balanced" in comp: return comp["balanced"]
        return next(iter(comp.values()), {})

    
    def apply_racial_modifiers(self, base_stats: Dict[str, float], unit_type: UnitType) -> Dict[str, float]:
        """Applique les modificateurs raciaux aux stats de base"""
        unit_type_str = unit_type.value
        modifiers = self.stat_modifiers.get(unit_type_str, {})
        
        modified_stats = base_stats.copy()
        for stat_name, modifier in modifiers.items():
            if stat_name in modified_stats:
                modified_stats[stat_name] *= modifier
        
        return modified_stats
    
    def get_race_info(self) -> Dict:
        """Retourne les informations complètes de la race"""
        return {
            "type": self.race_type.value,
            "name": self.name,
            "description": self.description,
            "color": list(self.color) if isinstance(self.color, tuple) else self.color,
            "available_formations": [f.value for f in self.available_formations],
            "army_compositions": list(self.army_compositions.keys()),
            "stat_modifiers": self.stat_modifiers
        }
