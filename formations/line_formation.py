from formations.formation_base import FormationBase
from core.enums import Kingdom, UnitType
from core.utils import Vector2, load_stats
from typing import List, Tuple, Dict

class LineFormation(FormationBase):
    """Formation classique en lignes horizontales"""
    
    def get_name(self) -> str:
        return "Formation en Lignes"
    
    def get_description(self) -> str:
        return "Formation militaire classique avec avant-garde, milieu et arrière-garde"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom) -> List[Tuple[Vector2, UnitType]]:
        positions = []
        stats = load_stats()
        
        # Lignes de formation
        line_positions = [
            self.top + self.arena_height * 0.25,   # Ligne 1 : Avant-garde
            self.top + self.arena_height * 0.50,   # Ligne 2 : Milieu  
            self.top + self.arena_height * 0.75    # Ligne 3 : Arrière-garde
        ]
        
        # Position X selon le royaume
        base_x = self.left + 80 if kingdom == Kingdom.LEFT else self.right - 80
        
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
