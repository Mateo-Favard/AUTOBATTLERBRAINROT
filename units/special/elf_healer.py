import random
import pygame
from typing import List, Optional
from core.unit_base import Unit,attack_animation_manager
from core.utils import Vector2, angle_in_cone, get_unit_stats
from core.projectile import HealProjectile
from core.enums import Kingdom, UnitType
class ElfHealer(Unit):
    """
    HEALER ELFE - Support de soin et buff d'équipe
    
    RÔLE: Soutien médical, maintien de l'armée en vie
    FORCES: Soins à distance, aura de régénération, difficile à tuer
    FAIBLESSES: Dégâts faibles, vulnérable si isolé
    
    SPÉCIALITÉS:
    - Soigne les alliés à distance avec projectiles verts
    - Aura de régénération passive pour alliés proches
    - Priorise les alliés les plus blessés
    - Fuit intelligemment vers ses alliés
    - Peut se soigner lui-même en dernier recours
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        stats = get_unit_stats("HEALER", kingdom.value)
        
        # Système de soin
        self.heal_amount = stats.get("heal_amount", 25)
        self.heal_range = stats.get("heal_range", 100)
        self.aura_range = stats.get("aura_range", 60)
        self.aura_heal = stats.get("aura_heal", 1)  # HP/frame
        self.self_heal_threshold = 0.3  # Se soigne si < 30% HP
        
        # Targets de soin
        self.heal_target: Optional[Unit] = None
        self.last_aura_heal = 0
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Trouve un allié à soigner OU un ennemi à attaquer"""
        allies = [u for u in all_units if u.kingdom == self.kingdom and u.is_alive and u != self]
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        
        # 1. Priorité absolue : se soigner si critique
        if self.hp < self.max_hp * self.self_heal_threshold:
            self.heal_target = self
            return None  # Pas d'attaque, focus soin
        
        # 2. Chercher allié blessé à portée de soin
        wounded_allies = [a for a in allies if a.hp < a.max_hp * 0.8]  # < 80% HP
        if wounded_allies:
            # Trier par priorité : HP bas + proximité
            def heal_priority(ally):
                hp_ratio = ally.hp / ally.max_hp
                distance = (self.pos - ally.pos).length()
                # Plus c'est bas et proche, plus c'est prioritaire
                return (hp_ratio, distance)
            
            best_heal_target = min(wounded_allies, key=heal_priority)
            if (self.pos - best_heal_target.pos).length() <= self.heal_range:
                self.heal_target = best_heal_target
                return None  # Mode soin, pas d'attaque
        
        # 3. Pas d'alliés à soigner, mode attaque défensive
        self.heal_target = None
        if enemies:
            # Attaque l'ennemi le plus proche pour se défendre
            def distance_key(enemy):
                return (self.pos - enemy.pos).length()
            return min(enemies, key=distance_key)
        
        return None
    
    def update_behavior(self, target_distance: float):
        """Comportement : soin > fuite vers alliés > attaque défensive"""
        # Si on a une cible de soin, pas besoin de bouger
        if self.heal_target:
            return
        
        # Sinon, comportement de fuite intelligente
        if self.movement_cooldown == 0:
            # Chercher des alliés proches pour protection
            allies = [u for u in self.get_all_units() if u.kingdom == self.kingdom and u.is_alive and u != self]
            
            if allies and self.target:
                # Fuir vers l'allié le plus proche
                closest_ally = min(allies, key=lambda a: (self.pos - a.pos).length())
                ally_distance = (self.pos - closest_ally.pos).length()
                
                if ally_distance > 40:  # Trop loin des alliés
                    self.dash_towards(closest_ally.pos)
                    self.movement_cooldown = self.movement_cooldown_max
                elif target_distance < self.attack_range * 0.7:  # Ennemi trop proche
                    self.dash_away_from(self.target.pos)
                    self.movement_cooldown = self.movement_cooldown_max
            elif self.target and target_distance < self.attack_range * 0.8:
                # Pas d'alliés, juste fuir l'ennemi
                self.dash_away_from(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
    
    def can_attack(self, target: Unit) -> bool:
        # Le healer peut toujours "attaquer" (soigner ou attaquer)
        return True
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Soin OU attaque selon le contexte avec animations"""
        if self.heal_target:
            # MODE SOIN - pas d'animation d'attaque, juste projectile
            from core.projectile import Projectile
            
            heal_amount = self.heal_amount
            if self.heal_target.hp < self.heal_target.max_hp * 0.3:
                heal_amount = int(heal_amount * 1.5)
            
            # Projectile vert de soin
            heal_projectile = HealProjectile(
                self.pos, self.heal_target.pos, heal_amount, 
                (100, 255, 100), self.kingdom, self.heal_target
            )
            projectiles.append(heal_projectile)
            
        else:
            # MODE ATTAQUE DÉFENSIVE
            attack_animation_manager.add_attack_animation(
                self.pos, target.pos, self.attack_range, self.kingdom, "ranged"
            )
            
            damage = self.damage
            if random.random() < 0.08:  # Critiques rares
                damage = int(damage * 1.4)
            
            target.take_damage(damage)
        
        self.attack_cooldown = self.attack_cooldown_max
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Override pour aura de soin"""
        self.all_units = all_units  # Store pour update_behavior
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Aura de régénération passive
        self.last_aura_heal += 1
        if self.last_aura_heal >= 60:  # 1 fois par seconde
            allies_in_aura = [
                u for u in all_units 
                if (u.kingdom == self.kingdom and u.is_alive and 
                    u != self and (self.pos - u.pos).length() <= self.aura_range)
            ]
            
            for ally in allies_in_aura:
                if ally.hp < ally.max_hp:
                    ally.hp = min(ally.max_hp, ally.hp + self.aura_heal)
            
            self.last_aura_heal = 0
        
        return result
    
    def get_all_units(self):
        """Helper pour accéder aux unités dans update_behavior"""
        return getattr(self, 'all_units', [])
    
    def draw_specific_elements(self, screen, pos_int):
        from config.settings import WHITE
        
        # Aura de soin visible
        if self.is_alive:
            # Cercle pulsant vert pour l'aura
            pulse = int(abs(pygame.time.get_ticks() * 0.005) % 10) - 5
            aura_radius = self.aura_range + pulse
            aura_color = (80, 255, 80, 30)  # Vert transparent
            
            # Surface temporaire pour l'alpha
            aura_surface = pygame.Surface((aura_radius * 2, aura_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(aura_surface, aura_color, (aura_radius, aura_radius), aura_radius, 2)
            screen.blit(aura_surface, (pos_int[0] - aura_radius, pos_int[1] - aura_radius))
        
        # Symbole croix de soins
        cross_size = 6
        pygame.draw.line(screen, (150, 255, 150), 
                        (pos_int[0] - cross_size, pos_int[1]), 
                        (pos_int[0] + cross_size, pos_int[1]), 3)
        pygame.draw.line(screen, (150, 255, 150), 
                        (pos_int[0], pos_int[1] - cross_size), 
                        (pos_int[0], pos_int[1] + cross_size), 3)
