"""
Formations concrètes utilisant le nouveau système de registry
"""
import math
from typing import Dict, List, Tuple
from core.enums import FormationType, Kingdom, UnitType
from core.utils import Vector2, load_stats
from core.formations.formation_registry import FormationStrategy, register_formation


@register_formation(FormationType.LINES)
class LineFormation(FormationStrategy):
    """Formation classique en lignes horizontales"""
    
    def get_name(self) -> str:
        return "Formation en Lignes"
    
    def get_description(self) -> str:
        return "Formation classique avec tanks devant, archers au milieu, supports derrière"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        positions = []
        stats = load_stats()
        left, top, right, bottom = arena_bounds
        arena_height = bottom - top
        
        # Lignes de formation
        line_positions = [
            top + arena_height * 0.25,   # Ligne 1 : Avant-garde
            top + arena_height * 0.50,   # Ligne 2 : Milieu  
            top + arena_height * 0.75    # Ligne 3 : Arrière-garde
        ]
        
        # Position X selon le royaume
        base_x = left + 80 if kingdom == Kingdom.LEFT else right - 80
        
        # Organiser par ligne selon les stats
        units_by_line = {0: [], 1: [], 2: []}
        
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            line_index = stats["base_units"][unit_type_str]["line"]
            
            for _ in range(count):
                units_by_line[line_index].append(unit_type)
        
        # Placer chaque ligne
        for line_index, unit_types in units_by_line.items():
            if not unit_types:
                continue
            
            y_center = line_positions[line_index]
            spacing = 50
            
            # Centrer la ligne
            total_height = (len(unit_types) - 1) * spacing
            start_y = y_center - total_height / 2
            
            for i, unit_type in enumerate(unit_types):
                pos = Vector2(base_x, start_y + i * spacing)
                positions.append((pos, unit_type))
        
        return positions


@register_formation(FormationType.GRID)
class GridFormation(FormationStrategy):
    """Formation en grille militaire organisée"""
    
    def get_name(self) -> str:
        return "Formation en Grille"
    
    def get_description(self) -> str:
        return "Formation militaire en grille avec priorité tactique"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        positions = []
        left, top, right, bottom = arena_bounds
        arena_height = bottom - top
        
        # Collecter toutes les unités
        all_units = []
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                all_units.append(unit_type)
        
        # Calculer dimensions optimales de grille
        total_units = len(all_units)
        cols = math.ceil(math.sqrt(total_units))
        rows = math.ceil(total_units / cols)
        
        # Paramètres de grille
        cell_width = 60
        cell_height = 55
        
        # Position de départ
        if kingdom == Kingdom.LEFT:
            start_x = left + 60
        else:
            start_x = right - 60 - (cols - 1) * cell_width
        
        start_y = top + (arena_height - (rows - 1) * cell_height) / 2
        
        # Trier par priorité tactique (tanks devant)
        priority_order = [UnitType.WARLORD, UnitType.WARRIOR, UnitType.ARCHER, UnitType.HEALER, UnitType.ASSASSIN]
        all_units.sort(key=lambda x: priority_order.index(x) if x in priority_order else 999)
        
        # Placer en grille
        for i, unit_type in enumerate(all_units):
            row = i // cols
            col = i % cols
            
            pos = Vector2(
                start_x + col * cell_width,
                start_y + row * cell_height
            )
            positions.append((pos, unit_type))
        
        return positions


@register_formation(FormationType.TRIANGLE)
class TriangleFormation(FormationStrategy):
    """Formation en triangle/V tactique"""
    
    def get_name(self) -> str:
        return "Formation Triangle"
    
    def get_description(self) -> str:
        return "Formation en V avec tank en pointe et supports protégés"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        positions = []
        left, top, right, bottom = arena_bounds
        arena_height = bottom - top
        center_y = top + arena_height / 2
        
        # Position de base selon le royaume
        if kingdom == Kingdom.LEFT:
            base_x = left + 80
            direction = 1  # Pointe vers la droite
        else:
            base_x = right - 80
            direction = -1  # Pointe vers la gauche
        
        # Positions prédéfinies en V
        formation_offsets = [
            (0, 0),                    # Pointe (tank principal)
            (-50 * direction, -40),    # Aile gauche niveau 1
            (-50 * direction, 40),     # Aile droite niveau 1
            (-90 * direction, -70),    # Aile gauche niveau 2
            (-90 * direction, 0),      # Centre niveau 2
            (-90 * direction, 70),     # Aile droite niveau 2
            (-130 * direction, -45),   # Support gauche
            (-130 * direction, 45),    # Support droite
        ]
        
        # Organiser unités par rôle
        tanks = []
        dps = []
        supports = []
        
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                if unit_type in [UnitType.WARRIOR, UnitType.WARLORD]:
                    tanks.append(unit_type)
                elif unit_type in [UnitType.ARCHER, UnitType.ASSASSIN]:
                    dps.append(unit_type)
                else:
                    supports.append(unit_type)
        
        # Ordre de placement : tanks → dps → supports
        ordered_units = tanks + dps + supports
        
        # Placer selon la formation
        for i, unit_type in enumerate(ordered_units):
            if i < len(formation_offsets):
                offset_x, offset_y = formation_offsets[i]
                pos = Vector2(base_x + offset_x, center_y + offset_y)
                positions.append((pos, unit_type))
        
        return positions


@register_formation(FormationType.WEDGE)
class WedgeFormation(FormationStrategy):
    """Formation en coin d'attaque concentrée"""
    
    def get_name(self) -> str:
        return "Formation Coin"
    
    def get_description(self) -> str:
        return "Formation offensive en coin pour percer les lignes ennemies"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        positions = []
        left, top, right, bottom = arena_bounds
        arena_height = bottom - top
        center_y = top + arena_height / 2
        
        # Position de base selon le royaume
        if kingdom == Kingdom.LEFT:
            base_x = left + 80
            direction = 1
        else:
            base_x = right - 80
            direction = -1
        
        # Formation en coin serré
        formation_offsets = [
            (0, 0),                    # Pointe du coin (tank le plus fort)
            (-30 * direction, -25),    # Flanc gauche immédiat
            (-30 * direction, 25),     # Flanc droit immédiat
            (-60 * direction, -40),    # Deuxième ligne gauche
            (-60 * direction, 0),      # Deuxième ligne centre
            (-60 * direction, 40),     # Deuxième ligne droite
            (-90 * direction, -20),    # Arrière-garde compact
            (-90 * direction, 20),     # Arrière-garde compact
        ]
        
        # Organiser par force d'attaque
        tanks = []
        dps = []
        supports = []
        specials = []
        
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                if unit_type == UnitType.WARLORD:
                    specials.append(unit_type)
                elif unit_type == UnitType.WARRIOR:
                    tanks.append(unit_type)
                elif unit_type in [UnitType.ARCHER, UnitType.ASSASSIN]:
                    dps.append(unit_type)
                else:
                    supports.append(unit_type)
        
        # Ordre prioritaire pour formation offensive
        ordered_units = specials + tanks + dps + supports
        
        # Placer en formation serrée
        for i, unit_type in enumerate(ordered_units):
            if i < len(formation_offsets):
                offset_x, offset_y = formation_offsets[i]
                pos = Vector2(base_x + offset_x, center_y + offset_y)
                positions.append((pos, unit_type))
        
        return positions
