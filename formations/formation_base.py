from abc import ABC, abstractmethod
from typing import List, Tuple, Dict
from core.enums import Kingdom, UnitType
from core.utils import Vector2

class FormationBase(ABC):
    """Classe abstraite pour toutes les formations"""
    
    def __init__(self, arena_bounds: Tuple[float, float, float, float]):
        self.arena_bounds = arena_bounds
        self.left, self.top, self.right, self.bottom = arena_bounds
        self.arena_width = self.right - self.left
        self.arena_height = self.bottom - self.top
    
    @abstractmethod
    def get_name(self) -> str:
        """Retourne le nom de la formation"""
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        """Retourne la description de la formation"""
        pass
    
    @abstractmethod
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom) -> List[Tuple[Vector2, UnitType]]:
        """
        Calcule les positions pour chaque unité selon la formation
        
        Args:
            composition: Dict avec type d'unité -> nombre d'unités
            kingdom: Royaume (LEFT ou RIGHT)
            
        Returns:
            Liste de (position, type_unité) pour chaque unité à créer
        """
        pass
    
    def _get_base_position(self, kingdom: Kingdom) -> Vector2:
        """Position de base selon le royaume"""
        if kingdom == Kingdom.LEFT:
            return Vector2(self.left + 80, self.top + self.arena_height / 2)
        else:
            return Vector2(self.right - 80, self.top + self.arena_height / 2)
    
    def _organize_units_by_role(self, composition: Dict[str, int]) -> Dict[str, List[UnitType]]:
        """Organise les unités par rôle tactique"""
        roles = {
            'tanks': [],
            'dps': [],
            'supports': [],
            'specials': []
        }
        
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                if unit_type in [UnitType.WARRIOR, UnitType.WARLORD]:
                    roles['tanks'].append(unit_type)
                elif unit_type in [UnitType.ARCHER, UnitType.ASSASSIN]:
                    roles['dps'].append(unit_type)
                elif unit_type == UnitType.HEALER:
                    roles['supports'].append(unit_type)
                else:
                    roles['specials'].append(unit_type)
        
        return roles