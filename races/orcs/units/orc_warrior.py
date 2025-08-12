"""
Guerrier Orc spécialisé - Plus robuste et brutal que le guerrier générique
"""
import random
import pygame
from typing import List, Optional
from core.unit_base import Unit, attack_animation_manager
from core.utils import Vector2, angle_in_cone
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit


@register_unit(UnitType.ORC_WARRIOR)
class OrcWarrior(Unit):
    """
    GUERRIER ORC - Tank brutal spécialisé
    
    RÔLE: Tank de première ligne avec rage au combat
    FORCES: HP massifs, dégâts élevés, résistance
    FAIBLESSES: Lent, prévisible
    
    SPÉCIALITÉS ORCS:
    - Rage au combat (dégâts augmentent quand HP bas)
    - Résistance aux dégâts critiques
    - Bonus contre unités fragiles
    - Cri de guerre qui effraie les ennemis
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        
        # Système de rage Orc
        self.rage_threshold = 0.5  # Rage quand < 50% HP
        self.rage_damage_bonus = 1.4
        self.last_war_cry = 0
        self.war_cry_cooldown = 300  # 5 secondes
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible prioritairement les unités fragiles"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # Priorité aux unités fragiles (archers, healers)
        fragile_enemies = [e for e in enemies if e.unit_type in [UnitType.ARCHER, UnitType.ELF_HEALER, UnitType.HEALER]]
        if fragile_enemies:
            return min(fragile_enemies, key=lambda e: (self.pos - e.pos).length())
        
        # Sinon le plus proche
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement agressif avec cri de guerre"""
        if self.movement_cooldown == 0:
            # Plus agressif quand en rage
            rage_multiplier = 1.3 if self.is_in_rage() else 1.0
            
            if target_distance > self.attack_range * rage_multiplier:
                self.dash_towards(self.target.pos)
                self.movement_cooldown = int(self.movement_cooldown_max / rage_multiplier)
    
    def is_in_rage(self) -> bool:
        """Vérifie si le guerrier est en rage"""
        return self.hp < self.max_hp * self.rage_threshold
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer avec bonus de rage"""
        to_target = target.pos - self.pos
        if self.velocity.length() < 0.1:
            return True
        return angle_in_cone(self.velocity, to_target)
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Attaque brutale avec rage et cri de guerre"""
        # Animation d'attaque plus violente
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "brutal"
        )
        
        damage = self.damage
        
        # Bonus de rage
        if self.is_in_rage():
            damage = int(damage * self.rage_damage_bonus)
        
        # Bonus contre unités fragiles
        if target.unit_type in [UnitType.ARCHER, UnitType.ELF_HEALER, UnitType.HEALER]:
            damage = int(damage * 1.3)
        
        # Cri de guerre (effet de zone)
        if self.last_war_cry >= self.war_cry_cooldown:
            self._war_cry(target, projectiles)
            self.last_war_cry = 0
        
        # Critiques brutaux
        if random.random() < 0.18:
            damage = int(damage * 1.6)
        
        target.take_damage(damage)
        self.attack_cooldown = self.attack_cooldown_max
    
    def _war_cry(self, target: Unit, projectiles: List):
        """Cri de guerre qui effraie les ennemis proches"""
        # Effet sur tous les ennemis dans un rayon
        war_cry_range = 80
        
        # Animation spéciale pour le cri
        attack_animation_manager.add_attack_animation(
            self.pos, self.pos + Vector2(war_cry_range, 0), war_cry_range, 
            self.kingdom, "war_cry"
        )
        
        # Note: L'effet de peur pourrait être implémenté en modifiant
        # temporairement les stats des ennemis proches
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Override pour le système de rage"""
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Cooldown cri de guerre
        self.last_war_cry += 1
        
        return result
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels spécifiques au guerrier Orc"""
        from config.settings import WHITE
        
        # Hache de guerre
        axe_end_x = int(self.pos.x + self.facing.x * (self.radius + 6))
        axe_end_y = int(self.pos.y + self.facing.y * (self.radius + 6))
        pygame.draw.line(screen, (150, 75, 0), pos_int, (axe_end_x, axe_end_y), 4)  # Manche brun
        
        # Lame de hache
        blade_size = 8
        pygame.draw.polygon(screen, (180, 180, 180), [
            (axe_end_x - blade_size, axe_end_y - blade_size//2),
            (axe_end_x + blade_size, axe_end_y),
            (axe_end_x - blade_size, axe_end_y + blade_size//2)
        ])
        
        # Effet de rage visuel
        if self.is_in_rage():
            # Contour rouge pulsant
            pulse = int(abs(pygame.time.get_ticks() * 0.01) % 4)
            pygame.draw.circle(screen, (255, 50, 50), pos_int, self.radius + 2 + pulse, 2)
