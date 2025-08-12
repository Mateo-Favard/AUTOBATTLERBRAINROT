from formations.formation_base import FormationBase
from core.enums import Kingdom, UnitType
from core.utils import Vector2
from typing import List, Tuple, Dict
import math

class GridFormation(FormationBase):
    """Formation en grille militaire organisée"""
    
    def get_name(self) -> str:
        return "Formation en Grille"
    
    def get_description(self) -> str:
        return "Formation en carré militaire avec tanks devant et supports derrière"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom) -> List[Tuple[Vector2, UnitType]]:
        positions = []
        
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
            start_x = self.left + 60
        else:
            start_x = self.right - 60 - (cols - 1) * cell_width
        
        start_y = self.top + (self.arena_height - (rows - 1) * cell_height) / 2
        
        # Trier par priorité tactique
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
