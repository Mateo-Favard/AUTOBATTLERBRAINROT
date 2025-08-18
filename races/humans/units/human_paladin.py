"""
Paladin Humain - Guerrier saint avec aura de protection
"""
import pygame
import random
from typing import List, Optional
from core.unit_base import Unit
from core.utils import Vector2
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit
from core.attack_animation import attack_animation_manager


@register_unit(UnitType.HUMAN_PALADIN)
class HumanPaladin(Unit):
    """Paladin - Tank avec aura de bouclier pour les alliés"""
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        
        # Stats spécifiques du Paladin
        self.shield_aura_range = 80  # Portée de l'aura
        self.shield_aura_amount = 30  # Quantité de bouclier donnée
        self.shield_aura_cooldown = 120  # Cooldown de l'aura
        self.current_aura_cooldown = 0
        
        # Dictionnaire pour suivre les boucliers donnés aux alliés
        self.shielded_allies = {}
        
        # Effet visuel pour l'aura
        self.aura_active = False
        self.aura_animation_timer = 0
    
    def get_weapon_size_multiplier(self) -> float:
        """Le Paladin a une grande épée sainte"""
        return 1.8
    
    def get_weapon_offset(self) -> tuple:
        """Offset pour l'épée du Paladin"""
        return (7, -2)
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible l'ennemi le plus proche qui menace les alliés"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # Prioriser les ennemis qui attaquent des alliés
        threatening_enemies = []
        for enemy in enemies:
            if enemy.target and enemy.target.kingdom == self.kingdom:
                distance_to_ally = (enemy.pos - enemy.target.pos).length()
                if distance_to_ally < 100:  # Ennemi proche d'un allié
                    threatening_enemies.append(enemy)
        
        if threatening_enemies:
            return min(threatening_enemies, key=lambda e: (self.pos - e.pos).length())
        
        # Sinon, ennemi le plus proche
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement de protection et d'engagement"""
        if self.movement_cooldown == 0:
            if target_distance > self.attack_range * 1.2:
                self.dash_towards(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
    
    def can_attack(self, target: Unit) -> bool:
        """Le Paladin peut attaquer dans un large arc"""
        to_target = target.pos - self.pos
        if self.velocity.length() < 0.5:
            return True
        
        from core.utils import angle_in_cone
        return angle_in_cone(self.velocity, to_target, 45)
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Attaque sainte avec dégâts supplémentaires"""
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "holy"
        )
        
        damage = self.damage
        
        # Dégâts sacrés bonus contre les unités démoniaques/morts-vivants
        # (pour l'instant, bonus aléatoire)
        if random.random() < 0.2:  # 20% de chance de coup béni
            damage = int(damage * 1.5)
            # Effet visuel spécial pour le coup béni
            self._create_holy_effect(target.pos)
        
        target.take_damage(damage)
        self.attack_cooldown = self.attack_cooldown_max
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Update avec gestion de l'aura de bouclier"""
        # Update normal
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Gestion du cooldown de l'aura
        if self.current_aura_cooldown > 0:
            self.current_aura_cooldown -= 1
        
        # Activer l'aura de bouclier si disponible
        if self.current_aura_cooldown == 0:
            self._activate_shield_aura(all_units)
            self.current_aura_cooldown = self.shield_aura_cooldown
            self.aura_active = True
            self.aura_animation_timer = 30  # Animation pendant 30 frames
        
        # Animation de l'aura
        if self.aura_animation_timer > 0:
            self.aura_animation_timer -= 1
            if self.aura_animation_timer == 0:
                self.aura_active = False
        
        # Nettoyer les boucliers expirés
        self._cleanup_expired_shields(all_units)
        
        return result
    
    def _activate_shield_aura(self, all_units: List[Unit]):
        """Active l'aura de bouclier pour les alliés proches"""
        allies_in_range = [
            u for u in all_units 
            if u.kingdom == self.kingdom 
            and u != self 
            and u.is_alive 
            and (u.pos - self.pos).length() <= self.shield_aura_range
        ]
        
        for ally in allies_in_range:
            # Ajouter un bouclier temporaire à l'allié
            if not hasattr(ally, 'temp_shield'):
                ally.temp_shield = 0
                ally.max_temp_shield = 0
            
            ally.temp_shield = self.shield_aura_amount
            ally.max_temp_shield = self.shield_aura_amount
            self.shielded_allies[ally] = 180
        
        self.temp_shield=60  # Le bouclier dure 3 secondes
    
    def _cleanup_expired_shields(self, all_units: List[Unit]):
        """Nettoie les boucliers expirés"""
        to_remove = []
        for ally, timer in self.shielded_allies.items():
            if timer <= 1 or not ally.is_alive:
                if hasattr(ally, 'temp_shield'):
                    ally.temp_shield = 0
                    ally.max_temp_shield = 0
                to_remove.append(ally)
            else:
                self.shielded_allies[ally] = timer - 1
        
        for ally in to_remove:
            del self.shielded_allies[ally]
    
    def _create_holy_effect(self, target_pos: Vector2):
        """Crée un effet visuel saint (peut être étendu)"""
        # Pour l'instant, juste utiliser l'animation d'attaque
        attack_animation_manager.add_attack_animation(
            self.pos, target_pos, self.attack_range * 1.5, self.kingdom, "holy"
        )
    
    def draw_specific_elements(self, screen: pygame.Surface, pos_int: tuple):
        """Dessine les éléments spécifiques du Paladin"""
        # D'abord dessiner l'arme (appel parent)
        super().draw_specific_elements(screen, pos_int)
        
        # Dessiner l'aura si active
        if self.aura_active and self.aura_animation_timer > 0:
            # Calculer l'alpha pour l'effet de fade
            alpha = int(150 * (self.aura_animation_timer / 30))
            
            # Créer une surface pour l'aura
            aura_surface = pygame.Surface((self.shield_aura_range * 2, self.shield_aura_range * 2), pygame.SRCALPHA)
            
            # Couleur dorée pour l'aura sainte
            aura_color = (255, 215, 0, alpha)
            pygame.draw.circle(
                aura_surface, 
                aura_color,
                (self.shield_aura_range, self.shield_aura_range),
                self.shield_aura_range,
                3
            )
            
            # Dessiner l'aura centrée sur le Paladin
            screen.blit(
                aura_surface,
                (pos_int[0] - self.shield_aura_range, pos_int[1] - self.shield_aura_range)
            )
        
        # Indicateur de cooldown de l'aura
        if self.current_aura_cooldown > 0:
            cooldown_ratio = 1 - (self.current_aura_cooldown / self.shield_aura_cooldown)
            if cooldown_ratio > 0:
                # Petite barre sous le Paladin
                bar_width = 30
                bar_height = 4
                bar_x = pos_int[0] - bar_width // 2
                bar_y = pos_int[1] + self.radius + 5
                
                # Fond de la barre
                pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
                
                # Barre de progression
                progress_width = int(bar_width * cooldown_ratio)
                if progress_width > 0:
                    pygame.draw.rect(screen, (255, 215, 0), (bar_x, bar_y, progress_width, bar_height))
