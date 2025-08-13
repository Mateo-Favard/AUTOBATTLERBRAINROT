"""
Formations spécifiques à la race Elfe
Stratégies agiles et tactiques sophistiquées
"""
import math
from typing import Dict, List, Tuple
from core.enums import FormationType, Kingdom, UnitType
from core.utils import Vector2, load_stats
from core.formations.formation_registry import FormationStrategy, register_formation


@register_formation(FormationType.ELF_CRESCENT)
class ElfCrescentFormation(FormationStrategy):
    """Formation Croissant Elfe - Tactique sophistiquée en arc"""
    
    def get_name(self) -> str:
        return "Croissant Tactique Elfe"
    
    def get_description(self) -> str:
        return "Formation en arc permettant des tirs croisés et protection mutuelle"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        """Formation en croissant tactique"""
        positions = []
        left, top, right, bottom = arena_bounds
        arena_height = bottom - top
        center_y = top + arena_height / 2
        
        # Centre du croissant
        if kingdom == Kingdom.LEFT:
            center_x = left + 100
            arc_direction = 1
        else:
            center_x = right - 100
            arc_direction = -1
        
        center = Vector2(center_x, center_y)
        
        # Organiser par rôle
        archers = []
        frontline = []
        supports = []
        
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                if unit_type == UnitType.ARCHER:
                    archers.append(unit_type)
                elif unit_type in [UnitType.WARRIOR, UnitType.ELF_RANGER]:
                    frontline.append(unit_type)
                else:
                    supports.append(unit_type)
        
        # Rayon du croissant
        base_radius = 60
        
        # Placer les archers sur l'arc extérieur
        if archers:
            arc_span = math.pi * 0.6  # 108 degrés
            start_angle = -arc_span / 2
            
            for i, unit_type in enumerate(archers):
                if len(archers) == 1:
                    angle = 0
                else:
                    angle = start_angle + (i / (len(archers) - 1)) * arc_span
                
                x = center.x + (base_radius + 20) * math.cos(angle) * arc_direction
                y = center.y + (base_radius + 20) * math.sin(angle)
                
                positions.append((Vector2(x, y), unit_type))
        
        # Placer la ligne de front sur l'arc intérieur
        if frontline:
            arc_span = math.pi * 0.4  # 72 degrés
            start_angle = -arc_span / 2
            
            for i, unit_type in enumerate(frontline):
                if len(frontline) == 1:
                    angle = 0
                else:
                    angle = start_angle + (i / (len(frontline) - 1)) * arc_span
                
                x = center.x + base_radius * math.cos(angle) * arc_direction
                y = center.y + base_radius * math.sin(angle)
                
                positions.append((Vector2(x, y), unit_type))
        
        # Placer les supports au centre protégé
        for i, unit_type in enumerate(supports):
            offset_y = (i - len(supports) / 2) * 30
            pos = Vector2(center.x - 30 * arc_direction, center.y + offset_y)
            positions.append((pos, unit_type))
        
        # Vérification de sécurité pour éviter les spawns hors limites
        safe_positions = []
        for pos, unit_type in positions:
            margin = 30
            safe_x = max(left + margin, min(pos.x, right - margin))
            safe_y = max(top + margin, min(pos.y, bottom - margin))
            safe_positions.append((Vector2(safe_x, safe_y), unit_type))
        
        return safe_positions


@register_formation(FormationType.ELF_CIRCLE)
class ElfCircleFormation(FormationStrategy):
    """Formation Cercle Magique Elfe - Défense avec soutien mutuel"""
    
    def get_name(self) -> str:
        return "Cercle Magique Elfe"
    
    def get_description(self) -> str:
        return "Formation défensive circulaire optimisant les soins et la protection mutuelle"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        """Formation circulaire défensive optimisée"""
        positions = []
        left, top, right, bottom = arena_bounds
        arena_height = bottom - top
        
        # Centre du cercle
        if kingdom == Kingdom.LEFT:
            center_x = left + 120
        else:
            center_x = right - 120
        
        center_y = top + arena_height / 2
        center = Vector2(center_x, center_y)
        
        # Organiser par priorité défensive
        healers = []
        archers = []
        frontline = []
        
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                if unit_type == UnitType.ELF_HEALER:
                    healers.append(unit_type)
                elif unit_type == UnitType.ARCHER:
                    archers.append(unit_type)
                else:
                    frontline.append(unit_type)
        
        # Cercles concentriques
        if healers:
            # Healers au centre (protection maximale)
            for i, unit_type in enumerate(healers):
                if len(healers) == 1:
                    positions.append((center, unit_type))
                else:
                    angle = (i / len(healers)) * 2 * math.pi
                    x = center.x + 25 * math.cos(angle)
                    y = center.y + 25 * math.sin(angle)
                    positions.append((Vector2(x, y), unit_type))
        
        # Archers en cercle intermédiaire
        if archers:
            radius = 50
            for i, unit_type in enumerate(archers):
                angle = (i / len(archers)) * 2 * math.pi
                x = center.x + radius * math.cos(angle)
                y = center.y + radius * math.sin(angle)
                positions.append((Vector2(x, y), unit_type))
        
        # Ligne de front en cercle extérieur
        if frontline:
            radius = 75
            for i, unit_type in enumerate(frontline):
                angle = (i / len(frontline)) * 2 * math.pi
                x = center.x + radius * math.cos(angle)
                y = center.y + radius * math.sin(angle)
                positions.append((Vector2(x, y), unit_type))
        
        # Vérification de sécurité pour éviter les spawns hors limites
        safe_positions = []
        for pos, unit_type in positions:
            margin = 30
            safe_x = max(left + margin, min(pos.x, right - margin))
            safe_y = max(top + margin, min(pos.y, bottom - margin))
            safe_positions.append((Vector2(safe_x, safe_y), unit_type))
        
        return safe_positions


@register_formation(FormationType.ELF_SKIRMISH)
class ElfSkirmishFormation(FormationStrategy):
    """Formation Escarmouche Elfe - Mobilité et harcèlement"""
    
    def get_name(self) -> str:
        return "Escarmouche Mobile Elfe"
    
    def get_description(self) -> str:
        return "Formation mobile privilégiant la vitesse et le harcèlement à distance"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        """Formation d'escarmouche mobile et dispersée"""
        positions = []
        left, top, right, bottom = arena_bounds
        arena_height = bottom - top
        
        # Zone de déploiement étendue pour mobilité
        if kingdom == Kingdom.LEFT:
            deploy_x_min = left + 40
            deploy_x_max = left + 140
        else:
            deploy_x_min = right - 140
            deploy_x_max = right - 40
        
        deploy_y_min = top + arena_height * 0.1
        deploy_y_max = top + arena_height * 0.9
        
        # Organiser par mobilité
        mobile_units = []  # Rangers et archers
        support_units = []  # Healers
        heavy_units = []   # Warriors
        
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                if unit_type in [UnitType.ELF_RANGER, UnitType.ARCHER]:
                    mobile_units.append(unit_type)
                elif unit_type == UnitType.ELF_HEALER:
                    support_units.append(unit_type)
                else:
                    heavy_units.append(unit_type)
        
        # Placer les unités mobiles en formation échelonnée
        total_mobile = len(mobile_units)
        for i, unit_type in enumerate(mobile_units):
            # Formation en échelons pour mobilité optimale
            depth_ratio = (i % 3) / 3.0  # 3 échelons
            lateral_spread = (i // 3) / max(1, total_mobile // 3)
            
            if kingdom == Kingdom.LEFT:
                x = deploy_x_min + (deploy_x_max - deploy_x_min) * (0.3 + depth_ratio * 0.7)
            else:
                x = deploy_x_max - (deploy_x_max - deploy_x_min) * (0.3 + depth_ratio * 0.7)
            
            y = deploy_y_min + (deploy_y_max - deploy_y_min) * lateral_spread
            
            positions.append((Vector2(x, y), unit_type))
        
        # Placer supports en position protégée mais mobile
        for i, unit_type in enumerate(support_units):
            if kingdom == Kingdom.LEFT:
                x = deploy_x_min + 20
            else:
                x = deploy_x_max - 20
            
            y = deploy_y_min + arena_height * 0.5 + (i - len(support_units)/2) * 40
            positions.append((Vector2(x, y), unit_type))
        
        # Placer heavy units en flancs pour protection
        for i, unit_type in enumerate(heavy_units):
            flank_position = i % 2  # Alterner flancs
            
            if kingdom == Kingdom.LEFT:
                x = deploy_x_min + 60
            else:
                x = deploy_x_max - 60
            
            if flank_position == 0:
                y = deploy_y_min + arena_height * 0.25
            else:
                y = deploy_y_min + arena_height * 0.75
            
            positions.append((Vector2(x, y), unit_type))
        
        # Vérification de sécurité pour éviter les spawns hors limites
        safe_positions = []
        for pos, unit_type in positions:
            margin = 30
            safe_x = max(left + margin, min(pos.x, right - margin))
            safe_y = max(top + margin, min(pos.y, bottom - margin))
            safe_positions.append((Vector2(safe_x, safe_y), unit_type))
        
        return safe_positions
