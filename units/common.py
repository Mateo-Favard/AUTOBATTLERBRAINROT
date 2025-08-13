"""
Unités communes pour toutes les races
"""
import random
import pygame
from typing import List, Optional
from core.unit_base import Unit, attack_animation_manager
from core.utils import Vector2, angle_in_cone, get_unit_stats
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit


@register_unit(UnitType.WARRIOR)
class Warrior(Unit):
    """Guerrier générique - Tank polyvalent"""
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        stats = get_unit_stats("WARRIOR", kingdom.value)
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible l'ennemi le plus proche"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement équilibré"""
        if self.movement_cooldown == 0 and target_distance > self.attack_range * 1.1:
            self.dash_towards(self.target.pos)
            self.movement_cooldown = self.movement_cooldown_max
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer dans un cône standard"""
        to_target = target.pos - self.pos
        if self.velocity.length() < 0.1:
            return True
        return angle_in_cone(self.velocity, to_target)
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Attaque corps à corps standard"""
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "melee"
        )
        
        # Déclencher l'animation d'arme (standard pour les guerriers génériques)
        from core.weapon_system import weapon_system
        weapon_system.trigger_attack_animation(self, 15)
        
        damage = self.damage
        if random.random() < 0.15:  # 15% critique
            damage = int(damage * 1.5)
        
        target.take_damage(damage)
        self.attack_cooldown = self.attack_cooldown_max
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels du guerrier (sans armes)"""
        pass  # Pas d'armes dessinées


@register_unit(UnitType.ARCHER)
class Archer(Unit):
    """Archer générique - Attaquant à distance"""
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        stats = get_unit_stats("ARCHER", kingdom.value)
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible l'ennemi le plus proche à portée"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # Priorité aux ennemis à portée
        enemies_in_range = [e for e in enemies if (self.pos - e.pos).length() <= self.attack_range]
        if enemies_in_range:
            return min(enemies_in_range, key=lambda e: (self.pos - e.pos).length())
        
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement de tireur - maintenir distance"""
        if self.movement_cooldown == 0:
            if target_distance < self.attack_range * 0.5:
                # Trop proche, reculer
                self.dash_away_from(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
            elif target_distance > self.attack_range * 1.2:
                # Trop loin, se rapprocher
                self.dash_towards(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer avec précision"""
        to_target = target.pos - self.pos
        if self.velocity.length() < 1:
            return True
        return angle_in_cone(self.velocity, to_target, 60)
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Tir à l'arc"""
        from core.projectile import Projectile
        
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "ranged"
        )
        
        # Créer projectile
        if random.random() < 0.85:  # 85% de précision
            arrow = Projectile(self.pos, target.pos, self.damage, 
                             (139, 100, 69), self.kingdom)
            projectiles.append(arrow)
        
        self.attack_cooldown = self.attack_cooldown_max
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels de l'archer (sans armes)"""
        pass  # Pas d'armes dessinées


@register_unit(UnitType.ASSASSIN)
class Assassin(Unit):
    """Assassin générique - DPS rapide"""
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        stats = get_unit_stats("ASSASSIN", kingdom.value)
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible les unités faibles ou supports"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # Priorité aux supports et unités faibles
        priority_targets = [e for e in enemies if 
                           e.hp < e.max_hp * 0.4 or 
                           e.unit_type in [UnitType.ELF_HEALER, UnitType.HEALER, UnitType.ARCHER]]
        
        if priority_targets:
            return min(priority_targets, key=lambda e: (self.pos - e.pos).length())
        
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement furtif et agressif"""
        if self.movement_cooldown == 0:
            if target_distance > self.attack_range * 1.1:
                # Charge rapide
                self.dash_towards(self.target.pos)
                self.movement_cooldown = int(self.movement_cooldown_max * 0.7)
            elif target_distance < self.attack_range * 0.3:
                # Mouvement d'évitement
                if random.random() < 0.4:
                    lateral = Vector2(-self.facing.y, self.facing.x)
                    if random.random() < 0.5:
                        lateral = lateral * -1
                    self.velocity = lateral * self.dash_speed
                    self.movement_cooldown = 15
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer de plusieurs angles"""
        return True  # Assassin flexible
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Attaque rapide avec bonus backstab"""
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "assassin"
        )
        
        # Déclencher l'animation d'arme (rapide pour les assassins)
        from core.weapon_system import weapon_system
        weapon_system.trigger_attack_animation(self, 10)
        
        damage = self.damage
        
        # Bonus backstab
        to_self = self.pos - target.pos
        if angle_in_cone(target.velocity, to_self, 90):
            damage = int(damage * 1.4)
        
        # Critiques fréquents
        if random.random() < 0.25:  # 25% critique
            damage = int(damage * 1.8)
        
        target.take_damage(damage)
        self.attack_cooldown = self.attack_cooldown_max
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels de l'assassin (sans armes)"""
        # Effet furtif
        if self.velocity.length() > 5:
            stealth_color = (100, 100, 150, 50)
            stealth_surface = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
            pygame.draw.circle(stealth_surface, stealth_color, 
                             (self.radius * 2, self.radius * 2), self.radius * 2)
            screen.blit(stealth_surface, (pos_int[0] - self.radius * 2, pos_int[1] - self.radius * 2))
