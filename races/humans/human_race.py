# races/humans/human_race.py
from typing import Dict, List, Tuple
from core.enums import RaceType, FormationType, RacialFormationType
from races.race_base import RaceBase
from core.registry.race_registry import register_race
from core.config_manager import ConfigManager
from typing import Dict, List, Tuple
from core.enums import RaceType, FormationType, RacialFormationType, UnitType
from races.race_base import RaceBase
from core.registry.race_registry import register_race
from core.config_manager import ConfigManager

@register_race(RaceType.HUMAN)
class HumanRace(RaceBase):
    def __init__(self, race_type: RaceType):
        self.config = ConfigManager.get_race_config(race_type)
        super().__init__(race_type)

    def get_race_name(self) -> str:
        return self.config.get("race_info", {}).get("name", "Royaume Humain")

    def get_race_description(self) -> str:
        return self.config.get("race_info", {}).get("description", "Équilibre et protection")

    def get_race_color(self) -> Tuple[int, int, int]:
        return tuple(self.config.get("race_info", {}).get("color", [250,150,100]))

    def get_stat_modifiers(self) -> Dict[str, Dict[str, float]]:
        return self.config.get("unit_modifiers", {})

    def get_army_compositions(self) -> Dict[str, Dict[str, int]]:
        # ⚠️ C'est *army_compositions* (comme chez les Orcs)
        return self.config.get("army_compositions", {})

    def get_available_formations(self) -> List[FormationType]:
        return [
            FormationType.LINES, FormationType.WEDGE, FormationType.GRID,
            FormationType.HUMAN_PHALANX, FormationType.HUMAN_SHIELD_WALL, FormationType.HUMAN_FORMATION
        ]

    def get_default_formations(self) -> Dict[RacialFormationType, FormationType]:
        f = self.config.get("formations", {})
        return {
            RacialFormationType.AGGRESSIVE: FormationType(f.get("aggressive", "HUMAN_PHALANX")),
            RacialFormationType.DEFENSIVE:  FormationType(f.get("defensive",  "HUMAN_SHIELD_WALL")),
            RacialFormationType.BALANCED:   FormationType(f.get("balanced",   "HUMAN_FORMATION")),
        }

