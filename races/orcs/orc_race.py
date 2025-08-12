"""
Configuration complète de la race Orc
Force brute, résilience et formations agressives
"""
from typing import Dict, List, Tuple
from core.enums import RaceType, FormationType, RacialFormationType, UnitType
from races.race_base import RaceBase
from core.registry.race_registry import register_race


@register_race(RaceType.ORC)
class OrcRace(RaceBase):
    """Race Orc - Force Brute et Résilience"""
    
    def get_race_name(self) -> str:
        return "Clan des Orcs"
    
    def get_race_description(self) -> str:
        return "Guerriers brutaux privilégiant la force brute et les attaques frontales massives"
    
    def get_race_color(self) -> Tuple[int, int, int]:
        return (120, 200, 120)  # Vert Orc
    
    def get_stat_modifiers(self) -> Dict[str, Dict[str, float]]:
        """Modificateurs raciaux Orcs: +HP +Dégâts -Vitesse"""
        return {
            # Unités communes avec modificateurs Orcs
            "WARRIOR": {
                "max_hp": 1.3, "damage": 1.1, "dash_speed": 0.85,
                "attack_cooldown_max": 1.0, "movement_cooldown_max": 1.1
            },
            "ARCHER": {
                "max_hp": 1.2, "damage": 1.2, "dash_speed": 0.8,
                "attack_cooldown_max": 0.95, "movement_cooldown_max": 1.0
            },
            
            # Unités spécifiques Orcs
            "ORC_WARRIOR": {
                "max_hp": 1.4, "damage": 1.15, "dash_speed": 0.8,
                "attack_cooldown_max": 0.9, "movement_cooldown_max": 1.0
            },
            "ORC_BERSERKER": {
                "max_hp": 1.1, "damage": 1.5, "dash_speed": 1.2,  # Berserker = rapide mais fragile
                "attack_cooldown_max": 0.7, "movement_cooldown_max": 0.8
            },
            "ORC_WARLORD": {
                "max_hp": 1.0, "damage": 1.0, "dash_speed": 1.0,
                "attack_cooldown_max": 1.0, "movement_cooldown_max": 1.0,
                "shield_hp": 1.2, "shield_regen_delay": 0.8, "shield_regen_rate": 1.3
            }
        }
    
    def get_army_compositions(self) -> Dict[str, Dict[str, int]]:
        """Compositions d'armée Orc par stance"""
        return {
            "aggressive": {
                "ORC_WARRIOR": 2,
                "ORC_BERSERKER": 2,
                "ARCHER": 2,
                "ORC_WARLORD": 2
            },
            "defensive": {
                "ORC_WARRIOR": 4,
                "ARCHER": 2,
                "ORC_WARLORD": 2
            },
            "balanced": {
                "ORC_WARRIOR": 3,
                "ARCHER": 2,
                "ORC_BERSERKER": 1,
                "ORC_WARLORD": 1
            }
        }
    
    def get_available_formations(self) -> List[FormationType]:
        """Formations disponibles pour les Orcs"""
        return [
            # Formations génériques
            FormationType.LINES,
            FormationType.WEDGE,
            FormationType.GRID,
            
            # Formations spécifiques Orcs
            FormationType.ORC_HORDE,
            FormationType.ORC_WALL,
            FormationType.ORC_WEDGE
        ]
    
    def get_default_formations(self) -> Dict[RacialFormationType, FormationType]:
        """Formations par défaut Orcs par stance"""
        return {
            RacialFormationType.AGGRESSIVE: FormationType.ORC_HORDE,
            RacialFormationType.DEFENSIVE: FormationType.ORC_WALL,
            RacialFormationType.BALANCED: FormationType.ORC_WEDGE
        }
