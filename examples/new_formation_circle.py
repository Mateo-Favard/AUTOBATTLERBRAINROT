"""
EXEMPLE: Comment ajouter une nouvelle formation au système modulaire
Cet exemple montre comment créer une FORMATION CERCLE sans modifier le code existant
"""
import math
from typing import Dict, List, Tuple
from core.enums import FormationType, Kingdom, UnitType
from core.utils import Vector2, load_stats
from core.formations.formation_registry import FormationStrategy, register_formation

# 1. Ajouter le nouveau type dans enums.py (déjà fait)
# FormationType.CIRCLE = "CIRCLE"

# 2. Créer la classe avec le décorateur d'auto-enregistrement
@register_formation(FormationType.CIRCLE)  # ✨ Auto-enregistrement magique !
class CircleFormation(FormationStrategy):
    """Formation défensive en cercle avec protection mutuelle"""
    
    def get_name(self) -> str:
        return "Formation Cercle Défensif"
    
    def get_description(self) -> str:
        return "Formation défensive en cercle avec tanks à l'extérieur et supports au centre"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        """Calcule les positions en formation circulaire défensive"""
        positions = []
        left, top, right, bottom = arena_bounds
        arena_height = bottom - top
        arena_width = right - left
        
        # Centre du cercle selon le royaume
        if kingdom == Kingdom.LEFT:
            center_x = left + arena_width * 0.25
        else:
            center_x = right - arena_width * 0.25
        
        center_y = top + arena_height * 0.5
        center = Vector2(center_x, center_y)
        
        # Collecter et organiser les unités par rôle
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
                else:  # HEALER, etc.
                    supports.append(unit_type)
        
        total_units = len(tanks) + len(dps) + len(supports)
        
        if total_units == 0:
            return positions
        
        # Configuration des cercles concentriques
        if supports:
            # 3 cercles: centre (supports), milieu (dps), extérieur (tanks)
            self._place_circle_layer(positions, supports, center, 25, 0)  # Centre
            self._place_circle_layer(positions, dps, center, 55, len(supports))  # Milieu
            self._place_circle_layer(positions, tanks, center, 85, len(supports) + len(dps))  # Extérieur
        else:
            # 2 cercles: intérieur (dps), extérieur (tanks)
            self._place_circle_layer(positions, dps, center, 40, 0)  # Intérieur
            self._place_circle_layer(positions, tanks, center, 75, len(dps))  # Extérieur
        
        return positions
    
    def _place_circle_layer(self, positions: List, units: List[UnitType], 
                           center: Vector2, radius: float, angle_offset: int):
        """Place une couche d'unités en cercle"""
        if not units:
            return
        
        unit_count = len(units)
        if unit_count == 1:
            # Une seule unité au centre exact
            positions.append((center, units[0]))
            return
        
        # Calculer l'angle entre chaque unité
        angle_step = 2 * math.pi / unit_count
        
        for i, unit_type in enumerate(units):
            # Angle avec offset pour éviter l'alignement parfait
            angle = i * angle_step + (angle_offset * 0.3)
            
            # Position sur le cercle
            x = center.x + radius * math.cos(angle)
            y = center.y + radius * math.sin(angle)
            
            pos = Vector2(x, y)
            positions.append((pos, unit_type))


# ✨ MAGIE ! La formation est automatiquement enregistrée grâce au décorateur
# Plus besoin de modifier FormationRegistry ou aucun autre fichier !

if __name__ == "__main__":
    print("🔄 Exemple de nouvelle formation: CERCLE DÉFENSIF")
    print("Cette formation sera automatiquement disponible dans le jeu")
    print("grâce au système de Registry Pattern !")
    
    # Test de la formation
    from core.enums import Kingdom
    formation = CircleFormation()
    
    test_composition = {
        "WARRIOR": 2,
        "ARCHER": 2,
        "HEALER": 1
    }
    
    test_bounds = (0, 0, 500, 500)
    positions = formation.calculate_positions(test_composition, Kingdom.LEFT, test_bounds)
    
    print(f"\nTest formation avec {len(positions)} unités placées")
    for i, (pos, unit_type) in enumerate(positions):
        print(f"  {i+1}. {unit_type.value} à position ({pos.x:.1f}, {pos.y:.1f})")
