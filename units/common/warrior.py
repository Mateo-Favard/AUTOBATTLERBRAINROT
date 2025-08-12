import random
from typing import List, Optional
from core.unit_base import Unit,attack_animation_manager
from core.utils import Vector2, angle_in_cone
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit


@register_unit(UnitType.WARRIOR)

class Warrior(Unit):
    """
    GUERRIER - Unité de mêlée polyvalente
    
    RÔLE: Tank de première ligne, engage au corps à corps
    FORCES: HP élevés, dégâts constants, robuste
    FAIBLESSES: Pas de portée, vulnérable aux archers
    
    COMPORTEMENT:
    - Fonce vers l'ennemi le plus proche
    - Attaque en mêlée avec bonus backstab
    - Préfère rester au contact
    """
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        def distance_key(enemy):
            return (self.pos - enemy.pos).length() * random.uniform(0.9, 1.1)
        
        return min(enemies, key=distance_key)
    
    def update_behavior(self, target_distance: float):
        if self.movement_cooldown == 0 and target_distance > self.attack_range:
            self.dash_towards(self.target.pos)
            self.movement_cooldown = self.movement_cooldown_max
    
    def can_attack(self, target: Unit) -> bool:
        to_target = target.pos - self.pos
        if self.velocity.length() < 0.1:
            return True
        return angle_in_cone(self.velocity, to_target)
    
    def perform_attack(self, target: Unit, projectiles: List):
        # *** AJOUTER L'ANIMATION D'ATTAQUE ***
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "melee"
        )
        
        damage = self.damage
        
        # Bonus backstab si la cible ne regarde pas
        to_self = self.pos - target.pos
        if angle_in_cone(target.velocity, to_self, 100):
            damage = int(damage * 1.25)
        
        # Critique possible
        if random.random() < 0.15:
            damage = int(damage * 1.5)
        
        target.take_damage(damage)
        self.attack_cooldown = self.attack_cooldown_max
        

    
    def draw_specific_elements(self, screen, pos_int):
        # Guerrier standard sans éléments visuels spéciaux
        pass
