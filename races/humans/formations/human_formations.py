"""
Formations spécifiques pour la race Humaine
"""
from typing import List, Tuple, Dict
from core.utils import Vector2
from core.enums import Kingdom, FormationType, UnitType
from core.formations.formation_registry import register_formation, FormationStrategy


@register_formation(FormationType.HUMAN_PHALANX)
class HumanPhalanxFormation(FormationStrategy):
    """Phalange humaine - Formation offensive en pointe avec Paladin en tête"""

    def get_name(self) -> str:
        return "Phalange Humaine"

    def get_description(self) -> str:
        return "Formation offensive avec le Paladin en pointe pour protéger l'avancée"

    def calculate_positions(
        self,
        composition: Dict[str, int],
        kingdom: Kingdom,
        arena_bounds: Tuple[float, float, float, float]
    ) -> List[Tuple[Vector2, UnitType]]:
        positions: List[Tuple[Vector2, UnitType]] = []
        left, top, right, bottom = arena_bounds
        center_y = (top + bottom) / 2

        # Direction selon le royaume
        if kingdom == Kingdom.LEFT:
            start_x = left + 80
            direction = 1
        else:
            start_x = right - 80
            direction = -1

        # Ligne 0 : Paladin en pointe
        if composition.get("ARCHER", 0) > 0:
            pos = Vector2(start_x, center_y)
            print(f"[HUMAN_PHALANX] Ajout ARCHER à {pos}")
            positions.append((pos, UnitType("ARCHER")))

        # Ligne 1 : Warriors
        for i in range(composition.get("WARRIOR", 0)):
            y_offset = (i - composition["WARRIOR"] / 2) * 35 + 17.5
            pos = Vector2(start_x + direction * 40, center_y + y_offset)
            print(f"[HUMAN_PHALANX] Ajout Warrior {i+1} à {pos}")
            positions.append((pos, UnitType("WARRIOR")))

        # Ligne 2 : Archers
        for i in range(composition.get("HUMAN_PALADIN", 0)):
            y_offset = (i - composition["HUMAN_PALADIN"] / 2) * 40 + 20
            pos = Vector2(start_x + direction * 80, center_y + y_offset)
            print(f"[HUMAN_PHALANX] Ajout HUMAN_PALADIN {i+1} à {pos}")
            positions.append((pos, UnitType("HUMAN_PALADIN")))

        # Ligne 3 : Assassins
        for i in range(composition.get("ASSASSIN", 0)):
            y_offset = 80 if i % 2 == 0 else -80
            x_offset = 60 + (i // 2) * 30
            pos = Vector2(start_x + direction * x_offset, center_y + y_offset)
            print(f"[HUMAN_PHALANX] Ajout Assassin {i+1} à {pos}")
            positions.append((pos, UnitType("ASSASSIN")))

        # Ligne arrière : Healers
        for i in range(composition.get("HEALER", 0)):
            pos = Vector2(start_x + direction * 120, center_y)
            print(f"[HUMAN_PHALANX] Ajout Healer {i+1} à {pos}")
            positions.append((pos, UnitType("HEALER")))

        return positions


@register_formation(FormationType.HUMAN_SHIELD_WALL)
class HumanShieldWallFormation(FormationStrategy):
    """Mur de boucliers humain - Formation défensive avec Paladins en première ligne"""

    def get_name(self) -> str:
        return "Mur de Boucliers"

    def get_description(self) -> str:
        return "Formation défensive avec les Paladins formant un mur protecteur"

    def calculate_positions(
        self,
        composition: Dict[str, int],
        kingdom: Kingdom,
        arena_bounds: Tuple[float, float, float, float]
    ) -> List[Tuple[Vector2, UnitType]]:
        positions: List[Tuple[Vector2, UnitType]] = []
        left, top, right, bottom = arena_bounds
        center_y = (top + bottom) / 2

        if kingdom == Kingdom.LEFT:
            start_x = left + 100
            direction = 1
        else:
            start_x = right - 100
            direction = -1

        paladin_count = composition.get("HUMAN_PALADIN", 0)
        warrior_count = composition.get("WARRIOR", 0)
        tank_count = paladin_count + warrior_count
        current_tank = 0

        for i in range(paladin_count):
            y_offset = (current_tank - paladin_count / 2) * 35 + 17.5
            pos = Vector2(start_x + direction * 100, center_y + y_offset)
            print(f"[HUMAN_SHIELD_WALL] Ajout Paladin {i+1} à {pos}")
            positions.append((pos, UnitType("HUMAN_PALADIN")))
            current_tank += 1
        current_tank = 0
        for i in range(warrior_count):
            y_offset = (current_tank - warrior_count / 2) * 35 + 17.5
            pos = Vector2(start_x + direction * 140, center_y + y_offset)
            print(f"[HUMAN_SHIELD_WALL] Ajout Warrior {i+1} à {pos}")
            positions.append((pos, UnitType("WARRIOR")))
            current_tank += 1

        for i in range(composition.get("ARCHER", 0)):
            y_offset = (i - composition["ARCHER"] / 2) * 40 + 20
            pos = Vector2(start_x + direction , center_y + y_offset)
            print(f"[HUMAN_SHIELD_WALL] Ajout Archer {i+1} à {pos}")
            positions.append((pos, UnitType("ARCHER")))

        for i in range(composition.get("HEALER", 0)):
            y_offset = (i - composition["HEALER"] / 2) * 50 + 25
            pos = Vector2(start_x + direction * 90, center_y + y_offset)
            print(f"[HUMAN_SHIELD_WALL] Ajout Healer {i+1} à {pos}")
            positions.append((pos, UnitType("HEALER")))

        for i in range(composition.get("ASSASSIN", 0)):
            y_offset = (i - composition["ASSASSIN"] / 2) * 60 + 30
            pos = Vector2(start_x + direction * 120, center_y + y_offset)
            print(f"[HUMAN_SHIELD_WALL] Ajout Assassin {i+1} à {pos}")
            positions.append((pos, UnitType("ASSASSIN")))

        return positions


@register_formation(FormationType.HUMAN_FORMATION)
class HumanBalancedFormation(FormationStrategy):
    """Formation humaine équilibrée - Disposition tactique polyvalente"""

    def get_name(self) -> str:
        return "Formation Royale"

    def get_description(self) -> str:
        return "Formation équilibrée avec le Paladin au centre pour maximiser l'aura"

    def calculate_positions(
        self,
        composition: Dict[str, int],
        kingdom: Kingdom,
        arena_bounds: Tuple[float, float, float, float]
    ) -> List[Tuple[Vector2, UnitType]]:
        positions: List[Tuple[Vector2, UnitType]] = []
        left, top, right, bottom = arena_bounds
        center_y = (top + bottom) / 2

        if kingdom == Kingdom.LEFT:
            base_x = left + 90
            direction = 1
        else:
            base_x = right - 90
            direction = -1

        paladin_count = composition.get("HUMAN_PALADIN", 0)
        if paladin_count > 0:
            pos = Vector2(base_x + direction * 30, center_y)
            print(f"[HUMAN_FORMATION] Ajout Paladin à {pos}")
            positions.append((pos, UnitType("HUMAN_PALADIN")))

        warrior_count = composition.get("WARRIOR", 0)
        warrior_positions = [(base_x, center_y - 40), (base_x, center_y + 40)]
        for i in range(min(warrior_count, len(warrior_positions))):
            pos = Vector2(warrior_positions[i][0], warrior_positions[i][1])
            print(f"[HUMAN_FORMATION] Ajout Warrior {i+1} à {pos}")
            positions.append((pos, UnitType("WARRIOR")))

        archer_count = composition.get("ARCHER", 0)
        for i in range(archer_count):
            angle = (i - archer_count / 2) * 30
            pos = Vector2(base_x + direction * 60, center_y + angle)
            print(f"[HUMAN_FORMATION] Ajout Archer {i+1} à {pos}")
            positions.append((pos, UnitType("ARCHER")))

        assassin_count = composition.get("ASSASSIN", 0)
        for i in range(assassin_count):
            y_offset = 90 if i % 2 == 0 else -90
            pos = Vector2(base_x + direction * 20, center_y + y_offset)
            print(f"[HUMAN_FORMATION] Ajout Assassin {i+1} à {pos}")
            positions.append((pos, UnitType("ASSASSIN")))

        healer_count = composition.get("HEALER", 0)
        for i in range(healer_count):
            pos = Vector2(base_x + direction * 100, center_y)
            print(f"[HUMAN_FORMATION] Ajout Healer {i+1} à {pos}")
            positions.append((pos, UnitType("HEALER")))

        return positions
