"""
Configuration complète de la race Elfe
Agilité, magie et tactiques sophistiquées
"""
from typing import Dict, List, Tuple
from core.enums import RaceType, FormationType, RacialFormationType, UnitType
from races.race_base import RaceBase
from core.registry.race_registry import register_race
from core.config_manager import ConfigManager


@register_race(RaceType.ELF)
class ElfRace(RaceBase):
    """Race Elfe - Agilité et Magie (Configuration modulaire)"""
    
    def __init__(self, race_type: RaceType):
        # Charger la configuration depuis le fichier JSON
        self.config = ConfigManager.get_race_config(race_type)
        super().__init__(race_type)
    
    def get_race_name(self) -> str:
        return self.config.get("race_info", {}).get("name", "Conclave Elfique")
    
    def get_race_description(self) -> str:
        return self.config.get("race_info", {}).get("description", "Maîtres de l'agilité")
    
    def get_race_color(self) -> Tuple[int, int, int]:
        color = self.config.get("race_info", {}).get("color", [120, 160, 255])
        return tuple(color)
    
    def get_stat_modifiers(self) -> Dict[str, Dict[str, float]]:
        """Chargés depuis elf_config.json"""
        return self.config.get("unit_modifiers", {})
    
    def get_army_compositions(self) -> Dict[str, Dict[str, int]]:
        """Chargées depuis elf_config.json"""
        return self.config.get("army_compositions", {})
    
    def get_available_formations(self) -> List[FormationType]:
        """Formations disponibles pour les Elfes"""
        return [
            # Formations génériques
            FormationType.LINES,
            FormationType.TRIANGLE,
            FormationType.CIRCLE,
            
            # Formations spécifiques Elfes
            FormationType.ELF_CRESCENT,
            FormationType.ELF_CIRCLE,
            FormationType.ELF_SKIRMISH
        ]
    
    def get_default_formations(self) -> Dict[RacialFormationType, FormationType]:
        """Formations par défaut chargées depuis config"""
        formation_config = self.config.get("formations", {})
        
        return {
            RacialFormationType.AGGRESSIVE: FormationType(formation_config.get("aggressive", "ELF_SKIRMISH")),
            RacialFormationType.DEFENSIVE: FormationType(formation_config.get("defensive", "ELF_CIRCLE")),
            RacialFormationType.BALANCED: FormationType(formation_config.get("balanced", "ELF_CRESCENT"))
        }
