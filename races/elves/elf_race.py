"""
Configuration complète de la race Elfe
Agilité, magie et tactiques sophistiquées
"""
from typing import Dict, List, Tuple
from core.enums import RaceType, FormationType, RacialFormationType, UnitType
from races.race_base import RaceBase
from core.registry.race_registry import register_race


@register_race(RaceType.ELF)
class ElfRace(RaceBase):
    """Race Elfe - Agilité et Magie"""
    
    def get_race_name(self) -> str:
        return "Conclave Elfique"
    
    def get_race_description(self) -> str:
        return "Maîtres de l'agilité et de la magie, privilégiant les tactiques mobiles et le soutien"
    
    def get_race_color(self) -> Tuple[int, int, int]:
        return (120, 160, 255)  # Bleu Elfe
    
    def get_stat_modifiers(self) -> Dict[str, Dict[str, float]]:
        """Modificateurs raciaux Elfes: +Vitesse +Précision -HP"""
        return {
            # Unités communes avec modificateurs Elfes
            "WARRIOR": {
                "max_hp": 0.8, "damage": 0.95, "dash_speed": 1.4,
                "attack_cooldown_max": 0.8, "movement_cooldown_max": 0.7
            },
            "ARCHER": {
                "max_hp": 1.0, "damage": 1.1, "dash_speed": 1.35,
                "attack_cooldown_max": 0.7, "movement_cooldown_max": 0.75
            },
            
            # Unités spécifiques Elfes
            "ELF_RANGER": {
                "max_hp": 0.9, "damage": 1.3, "dash_speed": 1.6,  # Ranger = assassin elfe agile
                "attack_cooldown_max": 0.6, "movement_cooldown_max": 0.5
            },
            "ELF_HEALER": {
                "max_hp": 1.0, "damage": 1.0, "dash_speed": 1.2,
                "attack_cooldown_max": 1.0, "movement_cooldown_max": 0.8,
                "heal_amount": 1.2, "heal_range": 1.3, "aura_range": 1.4, "aura_heal": 1.5
            }
        }
    
    def get_army_compositions(self) -> Dict[str, Dict[str, int]]:
        """Compositions d'armée Elfe par stance"""
        return {
            "aggressive": {
                "ELF_RANGER": 2,
                "ARCHER": 4,
                "WARRIOR": 1,
                "ELF_HEALER": 1
            },
            "defensive": {
                "WARRIOR": 3,
                "ARCHER": 3,
                "ELF_HEALER": 2
            },
            "balanced": {
                "WARRIOR": 2,
                "ARCHER": 3,
                "ELF_RANGER": 1,
                "ELF_HEALER": 1
            }
        }
    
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
        """Formations par défaut Elfes par stance"""
        return {
            RacialFormationType.AGGRESSIVE: FormationType.ELF_SKIRMISH,
            RacialFormationType.DEFENSIVE: FormationType.ELF_CIRCLE,
            RacialFormationType.BALANCED: FormationType.ELF_CRESCENT
        }
