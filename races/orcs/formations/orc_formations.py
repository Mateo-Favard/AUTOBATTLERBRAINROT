"""
Formations spécifiques à la race Orc
Stratégies brutales et agressives
"""
import random
from typing import Dict, List, Tuple
from core.enums import FormationType, Kingdom, UnitType
from core.utils import Vector2, load_stats
from core.formations.formation_registry import FormationStrategy, register_formation


@register_formation(FormationType.ORC_HORDE)
class OrcHordeFormation(FormationStrategy):
    """Formation Horde Orc - Attaque sauvage en masse"""
    
    def get_name(self) -> str:
        return "Horde Sauvage Orc"
    
    def get_description(self) -> str:
        return "Formation chaotique privilégiant l'attaque frontale massive et la brutalité"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        """Formation en horde désorganisée mais agressive"""
        positions = []
        left, top, right, bottom = arena_bounds
        arena_height = bottom - top
        
        # Collecter toutes les unités
        all_units = []
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                all_units.append(unit_type)
        
        # Zone de déploiement Orc (compacte et agressive)
        if kingdom == Kingdom.LEFT:
            deploy_x_min = left + 50
            deploy_x_max = left + 120
        else:
            deploy_x_min = right - 120
            deploy_x_max = right - 50
        
        deploy_y_min = top + arena_height * 0.2
        deploy_y_max = top + arena_height * 0.8
        
        # Priorité de placement: Warlords devant, puis guerriers, puis supports
        priority_order = [UnitType.ORC_WARLORD, UnitType.ORC_WARRIOR, UnitType.ORC_BERSERKER, UnitType.ARCHER]
        all_units.sort(key=lambda x: priority_order.index(x) if x in priority_order else 999)
        
        # Placement chaotique mais avec tendance agressive
        for i, unit_type in enumerate(all_units):
            # Plus l'unité est prioritaire, plus elle est devant
            front_bias = 1.0 - (i / len(all_units)) * 0.6  # 0.4 à 1.0
            
            if kingdom == Kingdom.LEFT:
                x = deploy_x_min + (deploy_x_max - deploy_x_min) * front_bias * random.uniform(0.7, 1.0)
            else:
                x = deploy_x_max - (deploy_x_max - deploy_x_min) * front_bias * random.uniform(0.7, 1.0)
            
            # Placement vertical chaotique
            y = random.uniform(deploy_y_min, deploy_y_max)
            
            pos = Vector2(x, y)
            positions.append((pos, unit_type))
        
        return positions


@register_formation(FormationType.ORC_WALL)
class OrcWallFormation(FormationStrategy):
    """Formation Mur Orc - Défense impénétrable"""
    
    def get_name(self) -> str:
        return "Mur de Boucliers Orc"
    
    def get_description(self) -> str:
        return "Formation défensive avec Warlords en première ligne formant un mur impénétrable"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        """Formation défensive en mur"""
        positions = []
        left, top, right, bottom = arena_bounds
        arena_height = bottom - top
        center_y = top + arena_height / 2
        
        # Organiser par ligne défensive
        front_line = []  # Warlords et warriors
        back_line = []   # Archers et supports
        
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                if unit_type in [UnitType.ORC_WARLORD, UnitType.ORC_WARRIOR]:
                    front_line.append(unit_type)
                else:
                    back_line.append(unit_type)
        
        # Position X selon le royaume
        if kingdom == Kingdom.LEFT:
            front_x = left + 70
            back_x = left + 40
        else:
            front_x = right - 70
            back_x = right - 40
        
        # Placer la première ligne (mur)
        if front_line:
            spacing = min(45, arena_height * 0.6 / len(front_line))
            start_y = center_y - (len(front_line) - 1) * spacing / 2
            
            for i, unit_type in enumerate(front_line):
                pos = Vector2(front_x, start_y + i * spacing)
                positions.append((pos, unit_type))
        
        # Placer la ligne arrière
        if back_line:
            spacing = min(50, arena_height * 0.8 / len(back_line))
            start_y = center_y - (len(back_line) - 1) * spacing / 2
            
            for i, unit_type in enumerate(back_line):
                pos = Vector2(back_x, start_y + i * spacing)
                positions.append((pos, unit_type))
        
        return positions


@register_formation(FormationType.ORC_WEDGE)
class OrcWedgeFormation(FormationStrategy):
    """Formation Coin Orc - Charge brutale concentrée"""
    
    def get_name(self) -> str:
        return "Coin Brutal Orc"
    
    def get_description(self) -> str:
        return "Formation en coin pour percer les lignes ennemies avec une charge dévastatrice"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        """Formation en coin offensif"""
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
        
        # Formation en coin brutal (plus agressif que le coin générique)
        formation_offsets = [
            (0, 0),                        # Pointe (Warlord le plus fort)
            (-25 * direction, -20),        # Flancs immédiats serrés
            (-25 * direction, 20),
            (-50 * direction, -35),        # Deuxième vague
            (-50 * direction, 0),
            (-50 * direction, 35),
            (-75 * direction, -25),        # Support compact
            (-75 * direction, 25),
            (-100 * direction, 0),         # Arrière-garde centrée
        ]
        
        # Organiser par force brute
        warlords = []
        heavy_units = []
        support_units = []
        
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                if unit_type == UnitType.ORC_WARLORD:
                    warlords.append(unit_type)
                elif unit_type in [UnitType.ORC_WARRIOR, UnitType.ORC_BERSERKER]:
                    heavy_units.append(unit_type)
                else:
                    support_units.append(unit_type)
        
        # Ordre de charge: Warlords → Heavy → Support
        ordered_units = warlords + heavy_units + support_units
        
        # Placer en formation serrée
        for i, unit_type in enumerate(ordered_units):
            if i < len(formation_offsets):
                offset_x, offset_y = formation_offsets[i]
                pos = Vector2(base_x + offset_x, center_y + offset_y)
                positions.append((pos, unit_type))
        
        # Vérification de sécurité pour éviter les spawns hors limites
        safe_positions = []
        left, top, right, bottom = arena_bounds
        for pos, unit_type in positions:
            margin = 30
            safe_x = max(left + margin, min(pos.x, right - margin))
            safe_y = max(top + margin, min(pos.y, bottom - margin))
            safe_positions.append((Vector2(safe_x, safe_y), unit_type))
        
        return safe_positions
