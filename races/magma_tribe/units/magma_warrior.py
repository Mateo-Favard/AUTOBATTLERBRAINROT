"""
Guerrier Magma - Frontliner appliquant des brûlures
"""
import pygame
import random
from typing import List, Optional
from core.unit_base import Unit
from core.utils import Vector2
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit
from core.attack_animation import attack_animation_manager


# Système de brûlure (DoT)
class BurnEffect:
    """Effet de brûlure (Damage over Time)"""
    def __init__(self, damage_per_tick: int, tick_interval: int, duration: int, source_unit: Unit):
        self.damage_per_tick = damage_per_tick
        self.tick_interval = tick_interval  # frames entre chaque tick
        self.duration = duration  # durée totale en frames
        self.remaining_duration = duration
        self.time_until_next_tick = tick_interval
        self.source = source_unit
        
    def update(self, target: Unit) -> bool:
        """Met à jour la brûlure. Retourne False si l'effet est terminé"""
        self.remaining_duration -= 1
        self.time_until_next_tick -= 1
        
        # Appliquer les dégâts
        if self.time_until_next_tick <= 0:
            target.take_damage(self.damage_per_tick)
            self.time_until_next_tick = self.tick_interval
            
            # Effet visuel du tick
            target.burn_flash = 5  # Flash orange lors du tick
            
            # Son du tick de brûlure (très discret)
            from core.sound import SoundManager
            if hasattr(SoundManager, 'play_burn_tick'):
                SoundManager.play_burn_tick()
        
        return self.remaining_duration > 0
    
    def refresh(self):
        """Rafraîchit la durée de la brûlure"""
        self.remaining_duration = self.duration


@register_unit(UnitType.MAGMA_WARRIOR)
class MagmaWarrior(Unit):
    """Guerrier Magma - Tank avec effet de brûlure sur ses attaques"""
    
    # Couleur de faction : orange magma
    MAGMA_COLOR = (255, 140, 0)
    BURN_HALO_COLOR = (255, 120, 60, 100)  # Orange semi-transparent pour le halo
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        
        # Stats de brûlure du guerrier
        self.burn_damage = 3  # Dégâts par tick
        self.burn_duration = 90  # 1.5 secondes à 60 FPS
        self.burn_tick_interval = 15  # Tick toutes les 0.25 secondes
        
        # Override la couleur pour la faction Magma
        self.base_color = self.MAGMA_COLOR
        self.color = self.MAGMA_COLOR
    
    def get_weapon_size_multiplier(self) -> float:
        """Le Guerrier Magma a une arme enflammée de taille normale"""
        return 1.5
    
    def get_weapon_offset(self) -> tuple:
        """Offset pour l'arme du Guerrier Magma"""
        return (5, 0)
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible l'ennemi le plus proche"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement de frontliner - approche directe"""
        if self.movement_cooldown == 0 and target_distance > self.attack_range * 1.1:
            self.dash_towards(self.target.pos)
            self.movement_cooldown = self.movement_cooldown_max
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer dans un cône standard"""
        to_target = target.pos - self.pos
        if self.velocity.length() < 0.5:
            return True
        
        from core.utils import angle_in_cone
        return angle_in_cone(self.velocity, to_target)
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Attaque de mêlée appliquant une brûlure"""
        # Animation d'attaque avec effet de feu
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "fire_melee"
        )
        
        # Dégâts directs
        damage = self.damage
        target.take_damage(damage)
        
        # Appliquer ou rafraîchir la brûlure
        self._apply_burn(target)
        
        # Son de l'impact brûlant
        from core.sound import SoundManager
        if hasattr(SoundManager, 'play_burn_apply'):
            SoundManager.play_burn_apply()  # Chuintement de braises
        
        self.attack_cooldown = self.attack_cooldown_max
    
    def _apply_burn(self, target: Unit):
        """Applique ou rafraîchit l'effet de brûlure sur la cible"""
        # Créer l'attribut burn_effects s'il n'existe pas
        if not hasattr(target, 'burn_effects'):
            target.burn_effects = []
            target.burn_flash = 0
        
        # Vérifier si une brûlure de ce guerrier existe déjà
        existing_burn = None
        for burn in target.burn_effects:
            if burn.source == self:
                existing_burn = burn
                break
        
        if existing_burn:
            # Rafraîchir la durée
            existing_burn.refresh()
        else:
            # Ajouter une nouvelle brûlure
            new_burn = BurnEffect(
                self.burn_damage,
                self.burn_tick_interval,
                self.burn_duration,
                self
            )
            target.burn_effects.append(new_burn)
    
    def draw_specific_elements(self, screen: pygame.Surface, pos_int: tuple):
        """Dessine les éléments spécifiques du Guerrier Magma"""
        # D'abord dessiner l'arme (appel parent)
        super().draw_specific_elements(screen, pos_int)
        
        # Effet de chaleur autour du guerrier (particules occasionnelles)
        if random.random() < 0.05:  # 5% de chance par frame
            # Petite particule de braise
            particle_offset = random.randint(-self.radius, self.radius)
            particle_surface = pygame.Surface((4, 4), pygame.SRCALPHA)
            pygame.draw.circle(
                particle_surface,
                (*self.MAGMA_COLOR, 150),
                (2, 2),
                2
            )
            screen.blit(
                particle_surface,
                (pos_int[0] + particle_offset, pos_int[1] - self.radius - 5)
            )
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Update avec gestion des effets de brûlure"""
        # Update normal
        result = super().update(all_units, arena_bounds, projectiles)
        
        # Gérer les effets de brûlure si cette unité en a
        if hasattr(self, 'burn_effects') and self.burn_effects:
            # Mettre à jour chaque brûlure
            self.burn_effects = [
                burn for burn in self.burn_effects 
                if burn.update(self)
            ]
            
            # Mettre à jour le flash de brûlure
            if hasattr(self, 'burn_flash') and self.burn_flash > 0:
                self.burn_flash -= 1
        
        return result
    
    def draw(self, screen: pygame.Surface, hp_font: pygame.font.Font):
        """Dessine l'unité avec les effets de brûlure"""
        # Si l'unité brûle, dessiner le halo
        if hasattr(self, 'burn_effects') and self.burn_effects:
            self._draw_burn_halo(screen)
        
        # Dessiner l'unité normalement
        super().draw(screen, hp_font)
        
        # Dessiner l'indicateur de DoT
        if hasattr(self, 'burn_effects') and self.burn_effects:
            self._draw_burn_indicator(screen)
    
    def _draw_burn_halo(self, screen: pygame.Surface):
        """Dessine le halo de brûlure autour de l'unité"""
        if not self.is_alive:
            return
            
        pos_int = (int(self.pos.x), int(self.pos.y))
        
        # Créer une surface pour le halo avec alpha
        halo_radius = self.radius + 8
        halo_surface = pygame.Surface((halo_radius * 2, halo_radius * 2), pygame.SRCALPHA)
        
        # Pulsation du halo
        pulse = abs(pygame.time.get_ticks() % 1000 - 500) / 500  # 0 à 1
        alpha = int(80 + pulse * 40)  # 80 à 120
        
        # Dessiner le halo orange pulsant
        pygame.draw.circle(
            halo_surface,
            (*self.MAGMA_COLOR, alpha),
            (halo_radius, halo_radius),
            halo_radius,
            3
        )
        
        # Flash lors d'un tick de brûlure
        if hasattr(self, 'burn_flash') and self.burn_flash > 0:
            flash_alpha = int(150 * (self.burn_flash / 5))
            pygame.draw.circle(
                halo_surface,
                (255, 200, 100, flash_alpha),
                (halo_radius, halo_radius),
                halo_radius
            )
        
        screen.blit(
            halo_surface,
            (pos_int[0] - halo_radius, pos_int[1] - halo_radius)
        )
    
    def _draw_burn_indicator(self, screen: pygame.Surface):
        """Dessine l'indicateur de DoT sous la barre de vie"""
        if not self.is_alive or not self.burn_effects:
            return
        
        pos_int = (int(self.pos.x), int(self.pos.y))
        
        # Position de la mini-barre sous l'unité
        bar_width = 20
        bar_height = 3
        bar_x = pos_int[0] - bar_width // 2
        bar_y = pos_int[1] + self.radius + 8
        
        # Calculer la durée restante moyenne
        if self.burn_effects:
            max_duration = self.burn_effects[0].duration
            remaining = self.burn_effects[0].remaining_duration
            progress = remaining / max_duration if max_duration > 0 else 0
            
            # Fond de la barre (rouge sombre)
            pygame.draw.rect(screen, (80, 20, 10), (bar_x, bar_y, bar_width, bar_height))
            
            # Barre de durée restante (orange magma)
            if progress > 0:
                fill_width = int(bar_width * progress)
                pygame.draw.rect(screen, self.MAGMA_COLOR, (bar_x, bar_y, fill_width, bar_height))