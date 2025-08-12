from formations.formation_base import FormationBase
from core.enums import Kingdom, UnitType
from core.utils import Vector2
from typing import List, Tuple, Dict

class TriangleFormation(FormationBase):
    """Formation en triangle/V tactique"""
    
    def get_name(self) -> str:
        return "Formation Triangle"
    
    def get_description(self) -> str:
        return "Formation en V avec pointe d'attaque et ailes protégées"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom) -> List[Tuple[Vector2, UnitType]]:
        positions = []
        base_pos = self._get_base_position(kingdom)
        
        # Direction de la formation
        direction = 1 if kingdom == Kingdom.LEFT else -1
        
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
        roles = self._organize_units_by_role(composition)
        ordered_units = roles['tanks'] + roles['dps'] + roles['supports'] + roles['specials']
        
        # Placer selon la formation
        for i, unit_type in enumerate(ordered_units):
            if i < len(formation_offsets):
                offset_x, offset_y = formation_offsets[i]
                pos = Vector2(base_pos.x + offset_x, base_pos.y + offset_y)
                positions.append((pos, unit_type))
        
        return positions