from formations.formation_base import FormationBase
from core.enums import Kingdom, UnitType
from core.utils import Vector2
from typing import List, Tuple, Dict

class WedgeFormation(FormationBase):
    """Formation en coin d'attaque concentrée"""
    
    def get_name(self) -> str:
        return "Formation Coin"
    
    def get_description(self) -> str:
        return "Formation offensive concentrée pour percer les lignes ennemies"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom) -> List[Tuple[Vector2, UnitType]]:
        positions = []
        base_pos = self._get_base_position(kingdom)
        
        # Direction d'attaque
        direction = 1 if kingdom == Kingdom.LEFT else -1
        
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
        roles = self._organize_units_by_role(composition)
        ordered_units = roles['tanks'] + roles['specials'] + roles['dps'] + roles['supports']
        
        # Placer en formation serrée
        for i, unit_type in enumerate(ordered_units):
            if i < len(formation_offsets):
                offset_x, offset_y = formation_offsets[i]
                pos = Vector2(base_pos.x + offset_x, base_pos.y + offset_y)
                positions.append((pos, unit_type))
        
        return positions
