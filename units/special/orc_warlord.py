import random
import pygame
from typing import List, Optional
from core.unit_base import Unit ,attack_animation_manager
from core.utils import Vector2, angle_in_cone, get_unit_stats
from core.enums import Kingdom, UnitType

class OrcWarlord(Unit):
    """
    WARLORD ORC - Tank ultime avec système de bouclier
    
    RÔLE: Tank suprême, protecteur de l'armée
    FORCES: HP massifs, bouclier régénérant, gros dégâts
    FAIBLESSES: Lent, cooldowns longs, cible prioritaire
    
    SPÉCIALITÉS:
    - Bouclier qui absorbe les dégâts avant les HP
    - Régénération automatique du bouclier après 5 secondes
    - Priorité tactique aux archers (menace à distance)
    - Bonus dégâts contre unités fragiles
    - Visuels spéciaux (contour bouclier, barre séparée)
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        stats = get_unit_stats("WARLORD", kingdom.value)
        
        # Système de bouclier
        self.shield_hp = stats.get("shield_hp", 80)
        self.max_shield_hp = self.shield_hp
        self.shield_regen_delay = stats.get("shield_regen_delay", 300)  # 5 sec
        self.shield_regen_rate = stats.get("shield_regen_rate", 1)
        self.last_damage_time = 0
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        def distance_key(enemy):
            return (self.pos - enemy.pos).length() * random.uniform(0.9, 1.1)
        
        # Puis healers elfes si présents
        healers = [e for e in enemies if e.unit_type == UnitType.HEALER]
        if healers:
            def distance_key(enemy):
                return (self.pos - enemy.pos).length() * random.uniform(0.7, 1.1)
            return min(healers, key=distance_key)
        
        # Sinon plus proche
        def distance_key(enemy):
            return (self.pos - enemy.pos).length() * random.uniform(0.9, 1.1)
        return min(enemies, key=distance_key)
    
    def update_behavior(self, target_distance: float):
        # Comportement agressif mais calculé
        if self.movement_cooldown == 0:
            if target_distance > self.attack_range * 1.3:
                self.dash_towards(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
            elif target_distance < self.attack_range * 0.3:
                # Léger recul pour optimiser la zone d'attaque
                self.dash_towards(self.target.pos)
                self.movement_cooldown = int(self.movement_cooldown_max * 0.6)
    
    def can_attack(self, target: Unit) -> bool:
        to_target = target.pos - self.pos
        if self.velocity.length() < 0.1:
            return True
        return angle_in_cone(self.velocity, to_target)
    
    def perform_attack(self, target: Unit, projectiles: List):
        # *** ANIMATION D'ATTAQUE MASSIVE ***
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "special"
        )
        
        damage = self.damage
        
        # Bonus massifs contre unités fragiles
        if target.unit_type == UnitType.ARCHER:
            damage = int(damage * 1.4)
        elif target.unit_type == UnitType.ASSASSIN:
            damage = int(damage * 1.3)
        elif target.unit_type == UnitType.HEALER:
            damage = int(damage * 1.5)  # Priorité absolue
        
        # Critiques devastateurs
        if random.random() < 0.15:
            damage = int(damage * 1.8)
        
        target.take_damage(damage)
        self.attack_cooldown = self.attack_cooldown_max
    
    def take_damage(self, damage: int):
        """Système de bouclier avancé"""
        self.last_damage_time = 0  # Reset timer régén
        
        if self.shield_hp > 0:
            # Bouclier absorbe en priorité
            shield_absorbed = min(damage, self.shield_hp)
            self.shield_hp -= shield_absorbed
            remaining_damage = damage - shield_absorbed
            
            # Flash bleu si bouclier actif
            self.hit_flash = 8
            
            # Dégâts restants sur HP
            if remaining_damage > 0:
                self.hp -= remaining_damage
                self.hit_flash = 15  # Flash rouge si HP touchés
        else:
            # Pas de bouclier, dégâts directs
            self.hp -= damage
            self.hit_flash = 15
        
        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Override pour la régénération du bouclier"""
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Régénération bouclier
        self.last_damage_time += 1
        
        if (self.shield_hp < self.max_shield_hp and 
            self.last_damage_time >= self.shield_regen_delay):
            self.shield_hp = min(self.max_shield_hp, 
                               self.shield_hp + self.shield_regen_rate)
        
        return result
    
    def draw_specific_elements(self, screen, pos_int):
        from config.settings import WHITE, GRAY
        
        # Effet bouclier visuel
        if self.shield_hp > 0:
            shield_ratio = self.shield_hp / self.max_shield_hp
            # Couleur selon état du bouclier
            if shield_ratio > 0.6:
                shield_color = (120, 180, 255)  # Bleu fort
            elif shield_ratio > 0.3:
                shield_color = (180, 150, 255)  # Violet
            else:
                shield_color = (255, 120, 120)  # Rouge (critique)
            
            # Contour bouclier pulsant
            pulse = int(abs(pygame.time.get_ticks() * 0.01) % 3)
            pygame.draw.circle(screen, shield_color, pos_int, self.radius + 4 + pulse, 3)
        
        # Barre de bouclier séparée
        if self.is_alive and self.max_shield_hp > 0:
            shield_ratio = self.shield_hp / self.max_shield_hp
            bar_width = self.radius * 2 + 4
            bar_height = 4
            bar_x = pos_int[0] - bar_width // 2
            bar_y = pos_int[1] + self.radius + 12
            
            # Fond barre bouclier
            pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
            
            # Barre bouclier avec dégradé
            if shield_ratio > 0:
                if shield_ratio > 0.6:
                    shield_color = (100, 150, 255)
                elif shield_ratio > 0.3:
                    shield_color = (150, 100, 255)
                else:
                    shield_color = (255, 100, 100)
                
                pygame.draw.rect(screen, shield_color, 
                               (bar_x, bar_y, int(bar_width * shield_ratio), bar_height))
