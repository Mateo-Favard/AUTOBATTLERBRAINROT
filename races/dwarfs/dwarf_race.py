"""
Configuration complète de la race Naine
Défense, artillerie et résistance des montagnes
"""
from typing import Dict, List, Tuple
from core.enums import RaceType, FormationType, RacialFormationType, UnitType
from races.race_base import RaceBase
from core.registry.race_registry import register_race
from core.config_manager import ConfigManager


@register_race(RaceType.DWARF)
class DwarfRace(RaceBase):
    """Race Naine - Défense et Artillerie (Configuration modulaire)"""
    
    def __init__(self, race_type: RaceType):
        # Charger la configuration depuis le fichier JSON
        self.config = ConfigManager.get_race_config(race_type)
        super().__init__(race_type)
    
    def get_race_name(self) -> str:
        return self.config.get("race_info", {}).get("name", "Royaume Nain")
    
    def get_race_description(self) -> str:
        return self.config.get("race_info", {}).get("description", "Maîtres des montagnes")
    
    def get_race_color(self) -> Tuple[int, int, int]:
        color = self.config.get("race_info", {}).get("color", [180, 140, 100])
        return tuple(color)
    
    def get_stat_modifiers(self) -> Dict[str, Dict[str, float]]:
        """Chargés depuis dwarf_config.json"""
        return self.config.get("unit_modifiers", {})
    
    def get_army_compositions(self) -> Dict[str, Dict[str, int]]:
        """Chargées depuis dwarf_config.json"""
        return self.config.get("army_compositions", {})
    
    def get_available_formations(self) -> List[FormationType]:
        """Formations disponibles pour les Nains"""
        return [
            # Formations génériques
            FormationType.LINES,
            FormationType.GRID,
            FormationType.WEDGE,
            
            # Formations spécifiques Nains
            FormationType.DWARF_FORTRESS,
            FormationType.DWARF_PHALANX,
            FormationType.DWARF_BASTION
        ]
    
    def get_default_formations(self) -> Dict[RacialFormationType, FormationType]:
        """Formations par défaut chargées depuis config"""
        formation_config = self.config.get("formations", {})
        
        return {
            RacialFormationType.AGGRESSIVE: FormationType(formation_config.get("aggressive", "DWARF_FORTRESS")),
            RacialFormationType.DEFENSIVE: FormationType(formation_config.get("defensive", "DWARF_PHALANX")),
            RacialFormationType.BALANCED: FormationType(formation_config.get("balanced", "DWARF_BASTION"))
        }
