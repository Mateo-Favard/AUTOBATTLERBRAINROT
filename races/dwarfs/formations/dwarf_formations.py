"""
Formations spécialisées des Nains - FORMAT CORRIGÉ
Formations défensives et d'artillerie compatibles avec le système
"""
from typing import List, Tuple, Dict
from core.utils import Vector2
from core.enums import FormationType, Kingdom, UnitType
from core.formations.formation_registry import FormationStrategy, register_formation


@register_formation(FormationType.DWARF_FORTRESS)
class DwarfFortress(FormationStrategy):
    """Formation Forteresse Naine - Défense ultime avec artillerie"""
    
    def get_name(self) -> str:
        return "Forteresse Naine"
    
    def get_description(self) -> str:
        return "Formation défensive avec balistes protégées par des gardiens"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        arena_x, arena_y, arena_width, arena_height = arena_bounds
        positions = []
        
        # Collecter toutes les unités par type
        all_units = []
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                all_units.append(unit_type)
        
        if not all_units:
            return positions
        
        # Déterminer le côté (LEFT = gauche, RIGHT = droite)
        is_left_side = kingdom == Kingdom.LEFT
        
        if is_left_side:
            center_x = arena_x + arena_width * 0.20  # Plus proche du bord
        else:
            center_x = arena_x + arena_width * 0.80  # Plus proche du bord
        
        center_y = arena_y + arena_height * 0.5
        
        # Séparer les unités par type
        guardians = [u for u in all_units if u.value == "DWARF_GUARDIAN"]
        ballistas = [u for u in all_units if u.value == "DWARF_BALLISTA"] 
        crossbowmen = [u for u in all_units if u.value == "DWARF_CROSSBOWMAN"]
        others = [u for u in all_units if u not in guardians + ballistas + crossbowmen]
        
        # 1. Balistes au centre arrière (protégées)
        ballista_offset_x = -50 if is_left_side else 50  # Réduit
        for i, ballista in enumerate(ballistas):
            offset_y = (i - len(ballistas) * 0.5 + 0.5) * 60  # Réduit
            pos = Vector2(center_x + ballista_offset_x, center_y + offset_y)
            positions.append((pos, ballista))
        
        # 2. Gardiens en première ligne (protection)
        guardian_offset_x = -15 if is_left_side else 15  # Réduit
        for i, guardian in enumerate(guardians):
            offset_y = (i - len(guardians) * 0.5 + 0.5) * 50  # Réduit
            pos = Vector2(center_x + guardian_offset_x, center_y + offset_y)
            positions.append((pos, guardian))
        
        # 3. Arbalétriers sur les flancs
        crossbow_offset_x = -30 if is_left_side else 30  # Réduit
        for i, crossbow in enumerate(crossbowmen):
            side_multiplier = 1 if i % 2 == 0 else -1
            offset_y = (i // 2) * 40 * side_multiplier  # Réduit
            pos = Vector2(center_x + crossbow_offset_x, center_y + offset_y)
            positions.append((pos, crossbow))
        
        # 4. Autres unités en soutien
        for i, unit in enumerate(others):
            offset_y = (i - len(others) * 0.5 + 0.5) * 40  # Réduit
            pos = Vector2(center_x, center_y + offset_y)
            positions.append((pos, unit))
        
        # Vérification de sécurité - garder toutes les unités dans les bounds
        safe_positions = []
        for pos, unit_type in positions:
            # S'assurer que la position est dans les limites + marge de sécurité
            margin = 30  # Marge de sécurité
            safe_x = max(arena_x + margin, min(pos.x, arena_x + arena_width - margin))
            safe_y = max(arena_y + margin, min(pos.y, arena_y + arena_height - margin))
            safe_positions.append((Vector2(safe_x, safe_y), unit_type))
        
        return safe_positions


@register_formation(FormationType.DWARF_PHALANX)
class DwarfPhalanx(FormationStrategy):
    """Formation Phalange Naine - Mur défensif compact"""
    
    def get_name(self) -> str:
        return "Phalange Blindée"
    
    def get_description(self) -> str:
        return "Formation défensive ultra-compacte avec boucliers imbriqués"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        arena_x, arena_y, arena_width, arena_height = arena_bounds
        positions = []
        
        # Collecter toutes les unités
        all_units = []
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                all_units.append(unit_type)
        
        if not all_units:
            return positions
        
        is_left_side = kingdom == Kingdom.LEFT
        
        if is_left_side:
            center_x = arena_x + arena_width * 0.25  # Plus centré
        else:
            center_x = arena_x + arena_width * 0.75  # Plus centré
        
        center_y = arena_y + arena_height * 0.5
        
        # Séparer par type
        guardians = [u for u in all_units if u.value == "DWARF_GUARDIAN"]
        ballistas = [u for u in all_units if u.value == "DWARF_BALLISTA"]
        crossbowmen = [u for u in all_units if u.value == "DWARF_CROSSBOWMAN"]
        others = [u for u in all_units if u not in guardians + ballistas + crossbowmen]
        
        # Formation très serrée pour défense maximale
        unit_spacing = 35
        
        # 1. Première ligne : Gardiens (mur de boucliers)
        line1_offset_x = -10 if is_left_side else 10
        for i, guardian in enumerate(guardians):
            offset_y = (i - len(guardians) * 0.5 + 0.5) * unit_spacing
            pos = Vector2(center_x + line1_offset_x, center_y + offset_y)
            positions.append((pos, guardian))
        
        # 2. Deuxième ligne : Arbalétriers (tir par-dessus)
        line2_offset_x = -50 if is_left_side else 50
        for i, crossbow in enumerate(crossbowmen):
            offset_y = (i - len(crossbowmen) * 0.5 + 0.5) * unit_spacing
            pos = Vector2(center_x + line2_offset_x, center_y + offset_y)
            positions.append((pos, crossbow))
        
        # 3. Troisième ligne : Balistes (artillerie lourde)
        line3_offset_x = -90 if is_left_side else 90
        for i, ballista in enumerate(ballistas):
            offset_y = (i - len(ballistas) * 0.5 + 0.5) * unit_spacing * 1.2
            pos = Vector2(center_x + line3_offset_x, center_y + offset_y)
            positions.append((pos, ballista))
        
        # 4. Support
        for i, unit in enumerate(others):
            offset_y = (i - len(others) * 0.5 + 0.5) * unit_spacing
            support_x = -30 if is_left_side else 30
            pos = Vector2(center_x + support_x, center_y + offset_y)
            positions.append((pos, unit))
        
        # Vérification de sécurité - garder toutes les unités dans les bounds
        safe_positions = []
        for pos, unit_type in positions:
            # S'assurer que la position est dans les limites + marge de sécurité
            margin = 35  # Marge de sécurité augmentée
            safe_x = max(arena_x + margin, min(pos.x, arena_x + arena_width - margin))
            safe_y = max(arena_y + margin, min(pos.y, arena_y + arena_height - margin))
            safe_positions.append((Vector2(safe_x, safe_y), unit_type))
        
        return safe_positions


@register_formation(FormationType.DWARF_BASTION)
class DwarfBastion(FormationStrategy):
    """Formation Bastion Nain - Équilibre défense/attaque"""
    
    def get_name(self) -> str:
        return "Bastion Équilibré"
    
    def get_description(self) -> str:
        return "Formation équilibrée alliant défense solide et puissance de feu"
    
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        arena_x, arena_y, arena_width, arena_height = arena_bounds
        positions = []
        
        # Collecter toutes les unités
        all_units = []
        for unit_type_str, count in composition.items():
            unit_type = UnitType(unit_type_str)
            for _ in range(count):
                all_units.append(unit_type)
        
        if not all_units:
            return positions
        
        is_left_side = kingdom == Kingdom.LEFT
        
        if is_left_side:
            center_x = arena_x + arena_width * 0.25  # Centré
        else:
            center_x = arena_x + arena_width * 0.75  # Centré
        
        center_y = arena_y + arena_height * 0.5
        
        # Séparer par type
        guardians = [u for u in all_units if u.value == "DWARF_GUARDIAN"]
        ballistas = [u for u in all_units if u.value == "DWARF_BALLISTA"]
        crossbowmen = [u for u in all_units if u.value == "DWARF_CROSSBOWMAN"]
        others = [u for u in all_units if u not in guardians + ballistas + crossbowmen]
        
        # Formation en "V" pour équilibrer défense et offensive
        
        # 1. Gardiens en formation V avant
        for i, guardian in enumerate(guardians):
            angle_offset = (i - len(guardians) * 0.5 + 0.5) * 0.6
            v_distance = 40
            
            if is_left_side:
                pos_x = center_x + v_distance * abs(angle_offset) * 0.5
            else:
                pos_x = center_x - v_distance * abs(angle_offset) * 0.5
            
            pos_y = center_y + angle_offset * 50
            pos = Vector2(pos_x, pos_y)
            positions.append((pos, guardian))
        
        # 2. Arbalétriers disposés pour couverture optimale
        for i, crossbow in enumerate(crossbowmen):
            echelon_x = -30 - (i % 2) * 20 if is_left_side else 30 + (i % 2) * 20
            echelon_y = (i - len(crossbowmen) * 0.5 + 0.5) * 45
            pos = Vector2(center_x + echelon_x, center_y + echelon_y)
            positions.append((pos, crossbow))
        
        # 3. Balistes positionnées pour couverture maximale
        for i, ballista in enumerate(ballistas):
            ballista_x = -70 if is_left_side else 70
            ballista_y = (i - len(ballistas) * 0.5 + 0.5) * 70
            pos = Vector2(center_x + ballista_x, center_y + ballista_y)
            positions.append((pos, ballista))
        
        # 4. Unités de soutien
        for i, unit in enumerate(others):
            support_x = -15 if is_left_side else 15
            support_y = (i - len(others) * 0.5 + 0.5) * 40
            pos = Vector2(center_x + support_x, center_y + support_y)
            positions.append((pos, unit))
        
        # Vérification de sécurité - garder toutes les unités dans les bounds
        safe_positions = []
        for pos, unit_type in positions:
            # S'assurer que la position est dans les limites + marge de sécurité
            margin = 35  # Marge de sécurité augmentée
            safe_x = max(arena_x + margin, min(pos.x, arena_x + arena_width - margin))
            safe_y = max(arena_y + margin, min(pos.y, arena_y + arena_height - margin))
            safe_positions.append((Vector2(safe_x, safe_y), unit_type))
        
        return safe_positions
