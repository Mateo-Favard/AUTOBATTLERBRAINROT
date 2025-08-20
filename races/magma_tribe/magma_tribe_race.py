from typing import Dict, List, Tuple
from core.enums import RaceType, FormationType, RacialFormationType
from races.race_base import RaceBase
from core.registry.race_registry import register_race
from core.config_manager import ConfigManager


@register_race(RaceType.MAGMA)
class MagmaRace(RaceBase):
    """Tribu du Magma - Maîtres du feu et des dégâts continus"""
    
    def __init__(self, race_type: RaceType):
        # Charger la configuration depuis le fichier JSON
        self.config = ConfigManager.get_race_config(race_type)
        super().__init__(race_type)
    
    def get_race_name(self) -> str:
        return self.config.get("race_info", {}).get("name", "Tribu du Magma")
    
    def get_race_description(self) -> str:
        return self.config.get("race_info", {}).get("description", 
                              "Maîtres du feu et de la lave, infligeant des dégâts continus")
    
    def get_race_color(self) -> Tuple[int, int, int]:
        color = self.config.get("race_info", {}).get("color", [255, 140, 46])
        return tuple(color)
    
    def get_stat_modifiers(self) -> Dict[str, Dict[str, float]]:
        """Modificateurs raciaux chargés depuis magma_config.json"""
        return self.config.get("unit_modifiers", {})
    
    def get_army_compositions(self) -> Dict[str, Dict[str, int]]:
        """Compositions d'armée chargées depuis magma_config.json"""
        return self.config.get("army_compositions", {})
    
    def get_available_formations(self) -> List[FormationType]:
        """Formations disponibles pour la Tribu du Magma"""
        return [
            # Formations génériques
            FormationType.LINES,
            FormationType.WEDGE,
            FormationType.GRID,
            
            # Formations spécifiques Magma
            FormationType.MAGMA_EMBER_LINE,
            FormationType.MAGMA_LAVA_RUSH,
            FormationType.MAGMA_INCANDESCENT
        ]
    
    def get_default_formations(self) -> Dict[RacialFormationType, FormationType]:
        """Formations par défaut chargées depuis config"""
        formation_config = self.config.get("formations", {})
        
        return {
            RacialFormationType.AGGRESSIVE: FormationType(
                formation_config.get("aggressive", "MAGMA_LAVA_RUSH")
            ),
            RacialFormationType.DEFENSIVE: FormationType(
                formation_config.get("defensive", "MAGMA_INCANDESCENT")
            ),
            RacialFormationType.BALANCED: FormationType(
                formation_config.get("balanced", "MAGMA_EMBER_LINE")
            )
        }