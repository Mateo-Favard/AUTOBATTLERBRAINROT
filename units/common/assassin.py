import random
import pygame
from typing import List, Optional
from core.unit_base import Unit, attack_animation_manager
from core.utils import Vector2, angle_in_cone
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit


@register_unit(UnitType.ASSASSIN)


class Assassin(Unit):
    """
    ASSASSIN - Unité rapide spécialisée anti-support
    
    RÔLE: Élimination ciblée des unités faibles/importantes
    FORCES: Vitesse, dégâts élevés, cible intelligente
    FAIBLESSES: Très fragile, courte portée
    
    COMPORTEMENT:
    - Cible prioritairement les ennemis les plus faibles
    - Ignore les autres assassins (duel inefficace)
    - Mouvement erratique pour éviter les tirs
    - Gros bonus backstab et critiques fréquents
    """
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive 
                  and u.unit_type != UnitType.ASSASSIN]
        if not enemies:
            return None
        
        # Cible la plus faible (HP + distance)
        return min(enemies, key=lambda e: (e.hp, (self.pos - e.pos).length()))
    
    def update_behavior(self, target_distance: float):
        if self.movement_cooldown == 0:
            if target_distance > self.attack_range * 1.2:
                self.dash_towards(self.target.pos)
            else:
                # Mouvement latéral court pour éviter les tirs
                self.dash_away_from(self.target.pos)
            self.movement_cooldown = self.movement_cooldown_max
    
    def can_attack(self, target: Unit) -> bool:
        to_target = target.pos - self.pos
        if self.velocity.length() < 0.1:
            return True
        return angle_in_cone(self.velocity, to_target)
    
    
    def perform_attack(self, target: Unit, projectiles: List):
        # *** ANIMATION D'ATTAQUE RAPIDE ***
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "melee"
        )
        
        damage = self.damage
        
        # Gros bonus backstab
        to_self = self.pos - target.pos
        if angle_in_cone(target.velocity, to_self, 100):
            damage = int(damage * 1.4)
        
        # Critiques plus fréquents
        if random.random() < 0.20:
            damage = int(damage * 1.6)
        
        target.take_damage(damage)
        self.attack_cooldown = self.attack_cooldown_max
        
    
    def draw_specific_elements(self, screen, pos_int):
        from config.settings import WHITE
        # Trait directionnel comme une lame
        end_x = int(self.pos.x + self.facing.x * (self.radius + 4))
        end_y = int(self.pos.y + self.facing.y * (self.radius + 4))
        pygame.draw.line(screen, WHITE, pos_int, (end_x, end_y), 2)