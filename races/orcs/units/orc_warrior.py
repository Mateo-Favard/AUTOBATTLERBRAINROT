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
    
    def get_weapon_size_multiplier(self) -> float:
        """Arme plus grande pour les Orcs, encore plus grande en rage"""
        # Vérifier que rage_threshold existe avant de l'utiliser
        if hasattr(self, 'rage_threshold') and self.is_in_rage():
            return 1.8  # Très grande en rage
        return 1.6  # Grande normalement
    
    def get_weapon_offset(self) -> tuple:
        """Position de l'arme personnalisée pour les Orcs"""
        # Vérifier que rage_threshold existe avant de l'utiliser
        if hasattr(self, 'rage_threshold') and self.is_in_rage():
            return (12, -3)  # Plus loin et plus haute en rage
        return (8, -2)  # Position normale
    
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
        
        # D'abord afficher l'arme (appel à la méthode parent)
        super().draw_specific_elements(screen, pos_int)
        
        # Puis ajouter les effets visuels spécifiques
        # Effet de rage visuel
        if self.is_in_rage():
            # Contour rouge pulsant
            pulse = int(abs(pygame.time.get_ticks() * 0.01) % 4)
            pygame.draw.circle(screen, (255, 50, 50), pos_int, self.radius + 2 + pulse, 2)
            
            # Particules de rage
            import math
            for i in range(3):
                angle = (pygame.time.get_ticks() * 0.02 + i * 120) % 360
                spark_x = pos_int[0] + int(math.cos(math.radians(angle)) * (self.radius + 8))
                spark_y = pos_int[1] + int(math.sin(math.radians(angle)) * (self.radius + 8))
                pygame.draw.circle(screen, (255, 100, 50), (spark_x, spark_y), 2)
        
        # Indicateur de cooldown du cri de guerre
        if self.last_war_cry < self.war_cry_cooldown:
            # Barre de progression
            progress = self.last_war_cry / self.war_cry_cooldown
            bar_width = 20
            bar_height = 3
            bar_x = pos_int[0] - bar_width // 2
            bar_y = pos_int[1] + self.radius + 8
            
            # Fond
            pygame.draw.rect(screen, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height))
            
            # Progression
            fill_width = int(bar_width * progress)
            if fill_width > 0:
                pygame.draw.rect(screen, (200, 150, 0), (bar_x, bar_y, fill_width, bar_height))
        else:
            # Indicateur cri prêt
            symbol_pos = (pos_int[0], pos_int[1] + self.radius + 10)
            pygame.draw.circle(screen, (255, 200, 0), symbol_pos, 3)
            pygame.draw.circle(screen, WHITE, symbol_pos, 3, 1)
