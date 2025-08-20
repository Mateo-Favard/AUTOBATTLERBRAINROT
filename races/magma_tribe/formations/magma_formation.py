from typing import List, Tuple, Dict
from core.utils import Vector2
from core.enums import Kingdom, FormationType, UnitType
from core.formations.formation_registry import register_formation, FormationStrategy
import math


@register_formation(FormationType.MAGMA_EMBER_LINE)
class MagmaEmberLineFormation(FormationStrategy):
    def get_name(self) -> str: return "Ligne de Braises"
    def get_description(self) -> str: return "Guerriers en première ligne, Shamans derrière, Archers au fond, Assassins sur les flancs"

    def calculate_positions(
        self, composition: Dict[str, int], kingdom: Kingdom,
        arena_bounds: Tuple[float, float, float, float]
    ) -> List[Tuple[Vector2, UnitType]]:
        positions: List[Tuple[Vector2, UnitType]] = []
        left, top, right, bottom = arena_bounds
        center_y = (top + bottom) / 2
        base_x = (left + 80) if kingdom == Kingdom.LEFT else (right - 80)
        direction = 1 if kingdom == Kingdom.LEFT else -1

        # Guerriers devant
        magma_w = composition.get("MAGMA_WARRIOR", 0)
        base_w  = composition.get("WARRIOR", 0)
        warrior_count = magma_w + base_w
        for i in range(warrior_count):
            y_off = (i - warrior_count / 2) * 35 + 17.5
            ut = UnitType("MAGMA_WARRIOR") if i < magma_w else UnitType("WARRIOR")
            positions.append((Vector2(base_x + direction * 100, center_y + y_off), ut))

        # Shamans (mi-distance derrière guerriers)
        sc = composition.get("MAGMA_SHAMAN", 0)
        for i in range(sc):
            y_off = (i - sc / 2) * 45 + 22.5
            positions.append((Vector2(base_x + direction * 2, center_y + y_off), UnitType("MAGMA_SHAMAN")))

        # Archers (tout au fond derrière shamans)
        ac = composition.get("ARCHER", 0)
        for i in range(ac):
            y_off = (i - ac / 2) * 40 + 20
            positions.append((Vector2(base_x + direction * 160, center_y + y_off), UnitType("ARCHER")))

        # Assassins (flancs)
        magma_a = composition.get("MAGMA_ASSASSIN", 0)
        base_a  = composition.get("ASSASSIN", 0)
        assassin_count = magma_a + base_a
        for i in range(assassin_count):
            y_off = 80 if i % 2 == 0 else -80
            x_off = 40 + (i // 2) * 30
            ut = UnitType("MAGMA_ASSASSIN") if i < magma_a else UnitType("ASSASSIN")
            positions.append((Vector2(base_x + direction * x_off, center_y + y_off), ut))

        return positions


@register_formation(FormationType.MAGMA_LAVA_RUSH)
class MagmaLavaRushFormation(FormationStrategy):
    def get_name(self) -> str: return "Ruée de Lave"
    def get_description(self) -> str: return "Bloc avancé compact, Shamans juste derrière, Archers en retrait, Assassins très larges sur ailes"

    def calculate_positions(
        self, composition: Dict[str, int], kingdom: Kingdom,
        arena_bounds: Tuple[float, float, float, float]
    ) -> List[Tuple[Vector2, UnitType]]:
        positions: List[Tuple[Vector2, UnitType]] = []
        left, top, right, bottom = arena_bounds
        center_y = (top + bottom) / 2
        base_x = (left + 60) if kingdom == Kingdom.LEFT else (right - 60)
        direction = 1 if kingdom == Kingdom.LEFT else -1

        # Guerriers en bloc compact
        magma_w = composition.get("MAGMA_WARRIOR", 0)
        base_w  = composition.get("WARRIOR", 0)
        warrior_count = magma_w + base_w
        rows = 2
        cols = (warrior_count + rows - 1) // rows
        idx = 0
        for row in range(rows):
            for col in range(cols):
                if idx >= warrior_count: break
                x = base_x + direction * row * 100
                y = center_y + (col - cols / 2) * 30 + 15
                ut = UnitType("MAGMA_WARRIOR") if idx < magma_w else UnitType("WARRIOR")
                positions.append((Vector2(x, y), ut))
                idx += 1

        # Shamans juste derrière
        sc = composition.get("MAGMA_SHAMAN", 0)
        for i in range(sc):
            y_off = (i - sc / 2) * 35 + 17.5
            positions.append((Vector2(base_x + direction * 25, center_y + y_off), UnitType("MAGMA_SHAMAN")))

        # Archers encore plus loin
        ac = composition.get("ARCHER", 0)
        for i in range(ac):
            positions.append((Vector2(base_x + direction * 160, center_y + (i - ac / 2) * 40), UnitType("ARCHER")))

        # Assassins très larges
        magma_a = composition.get("MAGMA_ASSASSIN", 0)
        base_a  = composition.get("ASSASSIN", 0)
        assassin_count = magma_a + base_a
        for i in range(assassin_count):
            y_off = 100 if i % 2 == 0 else -100
            x_off = 20 + (i // 2) * 25
            ut = UnitType("MAGMA_ASSASSIN") if i < magma_a else UnitType("ASSASSIN")
            positions.append((Vector2(base_x + direction * x_off, center_y + y_off), ut))

        return positions


@register_formation(FormationType.MAGMA_INCANDESCENT)
class MagmaIncandescentFormation(FormationStrategy):
    def get_name(self) -> str: return "Cercle Incandescent"
    def get_description(self) -> str: return "Demi-cercle défensif de guerriers, Shamans protégés derrière, Archers en retrait, Assassins prêts à contre-attaquer"

    def calculate_positions(
        self, composition: Dict[str, int], kingdom: Kingdom,
        arena_bounds: Tuple[float, float, float, float]
    ) -> List[Tuple[Vector2, UnitType]]:
        positions: List[Tuple[Vector2, UnitType]] = []
        left, top, right, bottom = arena_bounds
        center_y = (top + bottom) / 2
        if kingdom == Kingdom.LEFT:
            base_x, direction, angle_offset = left + 100, 1, 0.0
        else:
            base_x, direction, angle_offset = right - 100, -1, math.pi

        # Guerriers en demi-cercle
        magma_w = composition.get("MAGMA_WARRIOR", 0)
        base_w  = composition.get("WARRIOR", 0)
        warrior_count = magma_w + base_w
        radius = 60
        for i in range(warrior_count):
            angle = angle_offset + direction * (math.pi * i / max(warrior_count - 1, 1) - math.pi / 2)
            x = base_x + math.cos(angle) * radius
            y = center_y + math.sin(angle) * radius
            ut = UnitType("MAGMA_WARRIOR") if i < magma_w else UnitType("WARRIOR")
            positions.append((Vector2(x, y), ut))

        # Shamans protégés derrière
        sc = composition.get("MAGMA_SHAMAN", 0)
        for i in range(sc):
            y_off = (i - sc / 2) * 30 + 15
            positions.append((Vector2(base_x + direction * 100, center_y + y_off), UnitType("MAGMA_SHAMAN")))

        # Archers encore plus loin
        ac = composition.get("ARCHER", 0)
        for i in range(ac):
            positions.append((Vector2(base_x + direction * 160, center_y + (i - ac / 2) * 35), UnitType("ARCHER")))

        # Assassins en réserve
        magma_a = composition.get("MAGMA_ASSASSIN", 0)
        base_a  = composition.get("ASSASSIN", 0)
        assassin_count = magma_a + base_a
        for i in range(assassin_count):
            x = base_x + direction * 40
            y = center_y + (i - assassin_count / 2) * 50 + 25
            ut = UnitType("MAGMA_ASSASSIN") if i < magma_a else UnitType("ASSASSIN")
            positions.append((Vector2(x, y), ut))

        return positions
