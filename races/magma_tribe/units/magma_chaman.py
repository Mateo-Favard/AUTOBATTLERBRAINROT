import pygame
import random
import math
from typing import List, Optional
from core.unit_base import Unit
from core.utils import Vector2
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit
from core.attack_animation import attack_animation_manager
from core.projectile import Projectile, FireProjectile
from races.magma_tribe.units.magma_warrior import BurnEffect


class LavaZone:
    """Zone de lave au sol qui inflige des dégâts périodiques"""
    MAGMA_COLOR = (255, 140, 0)
    
    def __init__(self, center: Vector2, radius: float, damage_per_tick: int, 
                 tick_interval: int, duration: int, kingdom: Kingdom):
        self.center = center
        self.radius = radius
        self.damage_per_tick = damage_per_tick
        self.tick_interval = tick_interval
        self.duration = duration
        self.remaining_duration = duration
        self.time_until_next_tick = tick_interval
        self.kingdom = kingdom
        
        # Animation
        self.animation_phase = 0
        self.pulse_value = 0
        
        # Track des unités déjà touchées ce tick
        self.units_hit_this_tick = set()
    
    def update(self, all_units: List[Unit]) -> bool:
        """Met à jour la zone. Retourne False si expirée"""
        self.remaining_duration -= 1
        self.time_until_next_tick -= 1
        self.animation_phase += 0.1
        self.pulse_value = abs(math.sin(self.animation_phase))
        
        # Appliquer les dégâts
        if self.time_until_next_tick <= 0:
            self.units_hit_this_tick.clear()
            
            for unit in all_units:
                if (unit.is_alive and 
                    unit.kingdom != self.kingdom and
                    (unit.pos - self.center).length() <= self.radius):
                    
                    if unit not in self.units_hit_this_tick:
                        unit.take_damage(self.damage_per_tick)
                        self.units_hit_this_tick.add(unit)
                        
                        # Effet visuel sur l'unité touchée
                        if hasattr(unit, 'lava_flash'):
                            unit.lava_flash = 5
            
            self.time_until_next_tick = self.tick_interval
            
            # Son du tick de zone (très discret)
            from core.sound import SoundManager
            if hasattr(SoundManager, 'play_lava_tick'):
                SoundManager.play_lava_tick()
        
        return self.remaining_duration > 0
    
    def draw(self, screen: pygame.Surface):
        """Dessine la zone de lave au sol"""
        center_int = (int(self.center.x), int(self.center.y))
        
        # Calcul de l'alpha selon la durée restante
        if self.remaining_duration < 30:  # Dernière demi-seconde
            alpha_factor = self.remaining_duration / 30
        else:
            alpha_factor = 1.0
        
        # Surface pour la zone avec alpha
        zone_surface = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        
        # Anneau extérieur (ondulation)
        outer_radius = int(self.radius + self.pulse_value * 3)
        inner_radius = int(self.radius - 5)
        
        # Couleur avec alpha variable
        base_alpha = int(120 * alpha_factor)
        glow_alpha = int(80 * alpha_factor * (0.5 + self.pulse_value * 0.5))
        
        # Dessiner l'anneau principal
        pygame.draw.circle(
            zone_surface,
            (*self.MAGMA_COLOR, glow_alpha),
            (self.radius, self.radius),
            outer_radius,
            3
        )
        
        # Zone intérieure avec texture ondulante
        for i in range(3):
            wave_offset = math.sin(self.animation_phase + i * 2) * 2
            wave_radius = int(inner_radius - i * 10 + wave_offset)
            if wave_radius > 0:
                wave_alpha = int(base_alpha * (1 - i * 0.3))
                pygame.draw.circle(
                    zone_surface,
                    (*self.MAGMA_COLOR, wave_alpha),
                    (self.radius, self.radius),
                    wave_radius,
                    2
                )
        
        # Effet de chaleur au centre
        center_glow = int(30 * alpha_factor * self.pulse_value)
        if center_glow > 0:
            pygame.draw.circle(
                zone_surface,
                (255, 150, 100, center_glow),
                (self.radius, self.radius),
                int(self.radius * 0.3)
            )
        
        # Dessiner la zone
        screen.blit(
            zone_surface,
            (center_int[0] - self.radius, center_int[1] - self.radius)
        )

@register_unit(UnitType.MAGMA_SHAMAN)
class MagmaShaman(Unit):
    """Chaman Pyro - Contrôle de zone avec projectiles et zones de lave"""
    
    MAGMA_COLOR = (255, 140, 0)
    
    # Liste statique des zones de lave actives (partagée entre tous les chamans)
    active_lava_zones = []
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        
        # Stats de zone de lave
        self.lava_zone_radius = 120
        self.lava_zone_damage = 6
        self.lava_zone_duration = 100  # 3 secondes
        self.lava_zone_tick_interval = 20  # Tick toutes les 0.33 secondes
        self.lava_zone_cooldown_max = 120  # 5 secondes entre chaque zone
        self.lava_zone_cooldown = 0
        
        # Stats de brûlure des projectiles
        self.projectile_burn_damage = 2
        self.projectile_burn_duration = 60
        self.projectile_burn_interval = 20
        
        # Override la couleur
        self.base_color = self.MAGMA_COLOR
        self.color = self.MAGMA_COLOR
        
        # Animation du bâton
        self.staff_glow = 0
    
    def get_weapon_size_multiplier(self) -> float:
        """Le Chaman a un bâton de feu"""
        return 1.7
    
    def get_weapon_offset(self) -> tuple:
        """Offset pour le bâton"""
        return (8, -3)
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible les groupes d'ennemis pour maximiser l'effet de zone"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # Chercher le meilleur groupe d'ennemis
        best_target = None
        best_score = 0
        
        for enemy in enemies:
            # Compter les ennemis proches de cette cible
            nearby_count = sum(1 for e in enemies 
                             if (e.pos - enemy.pos).length() <= self.lava_zone_radius)
            
            # Distance au chaman
            distance = (self.pos - enemy.pos).length()
            
            # Score : plus d'ennemis proches = mieux, mais pénalité si trop loin
            score = nearby_count * 100 - distance * 0.5
            
            if score > best_score:
                best_score = score
                best_target = enemy
        
        return best_target or min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement de mage - maintenir distance moyenne"""
        if self.movement_cooldown == 0:
            # Distance idéale : portée moyenne
            ideal_distance = self.attack_range * 0.7
            
            if target_distance < ideal_distance * 0.5:
                # Trop proche, reculer
                self.dash_away_from(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
            elif target_distance > self.attack_range * 1.2:
                # Trop loin, se rapprocher un peu
                self.dash_towards(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer si orienté vers la cible"""
        to_target = target.pos - self.pos
        if self.velocity.length() < 1:
            return True
        
        from core.utils import angle_in_cone
        return angle_in_cone(self.velocity, to_target, 60)
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Lance un projectile de feu"""
        # Animation d'attaque
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "fire_cast"
        )
        
        # Créer le projectile de feu
        fire_projectile = FireProjectile(
            self.pos,
            target.pos,
            self.damage,
            {
                'damage': self.projectile_burn_damage,
                'duration': self.projectile_burn_duration,
                'interval': self.projectile_burn_interval
            },
            self.kingdom
        )
        projectiles.append(fire_projectile)
        
        # Animation du bâton
        self.staff_glow = 15
        
        # Son du tir
        from core.sound import SoundManager
        if hasattr(SoundManager, 'play_fire_whoosh'):
            SoundManager.play_fire_whoosh()
        
        self.attack_cooldown = self.attack_cooldown_max
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Update avec gestion des zones de lave"""
        # Update normal
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Gestion du cooldown de zone
        if self.lava_zone_cooldown > 0:
            self.lava_zone_cooldown -= 1
        
        # Animation du bâton
        if self.staff_glow > 0:
            self.staff_glow -= 1
        
        # Poser une zone de lave si possible
        if (self.lava_zone_cooldown == 0 and 
            self.target and 
            (self.pos - self.target.pos).length() <= self.attack_range * 1.5):
            
            self._create_lava_zone(self.target.pos)
            self.lava_zone_cooldown = self.lava_zone_cooldown_max
        
        # Update des zones de lave (méthode de classe)
        MagmaShaman.update_lava_zones(all_units)
        
        # Gérer les effets de brûlure si cette unité en a
        if hasattr(self, 'burn_effects') and self.burn_effects:
            self.burn_effects = [
                burn for burn in self.burn_effects 
                if burn.update(self)
            ]
            
            if hasattr(self, 'burn_flash') and self.burn_flash > 0:
                self.burn_flash -= 1
        
        return result
    
    def _create_lava_zone(self, target_pos: Vector2):
        """Crée une zone de lave à la position cible"""
        new_zone = LavaZone(
            Vector2(target_pos.x, target_pos.y),
            self.lava_zone_radius,
            self.lava_zone_damage,
            self.lava_zone_tick_interval,
            self.lava_zone_duration,
            self.kingdom
        )
        
        MagmaShaman.active_lava_zones.append(new_zone)
        
        # Animation de pose
        attack_animation_manager.add_attack_animation(
            self.pos, target_pos, self.lava_zone_radius, self.kingdom, "lava_zone_create"
        )
        
        # Son de la pose de zone
        from core.sound import SoundManager
        if hasattr(SoundManager, 'play_lava_zone_create'):
            SoundManager.play_lava_zone_create()  # Grondement sourd
    
    @classmethod
    def update_lava_zones(cls, all_units: List[Unit]):
        """Met à jour toutes les zones de lave actives"""
        cls.active_lava_zones = [
            zone for zone in cls.active_lava_zones
            if zone.update(all_units)
        ]
    
    @classmethod
    def draw_lava_zones(cls, screen: pygame.Surface):
        """Dessine toutes les zones de lave (appelé depuis le moteur de jeu)"""
        for zone in cls.active_lava_zones:
            zone.draw(screen)
    
    def draw_specific_elements(self, screen: pygame.Surface, pos_int: tuple):
        """Dessine les éléments spécifiques du Chaman"""
        # D'abord dessiner l'arme (appel parent)
        super().draw_specific_elements(screen, pos_int)
        
        # Effet de lueur sur le bâton si actif
        if self.staff_glow > 0:
            glow_radius = 10 + self.staff_glow
            glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            alpha = int(100 * (self.staff_glow / 15))
            pygame.draw.circle(
                glow_surface,
                (*self.MAGMA_COLOR, alpha),
                (glow_radius, glow_radius),
                glow_radius
            )
            
            weapon_offset = self.get_weapon_offset()
            screen.blit(
                glow_surface,
                (pos_int[0] + self.radius + weapon_offset[0] - glow_radius,
                 pos_int[1] + weapon_offset[1] - glow_radius)
            )
        
        # Indicateur de cooldown de zone
        if self.lava_zone_cooldown > 0:
            self._draw_zone_cooldown_indicator(screen, pos_int)
    
    def _draw_zone_cooldown_indicator(self, screen: pygame.Surface, pos_int: tuple):
        """Dessine un indicateur de cooldown pour la zone de lave"""
        # Petit anneau autour du chaman
        cooldown_ratio = 1 - (self.lava_zone_cooldown / self.lava_zone_cooldown_max)
        if cooldown_ratio < 1:
            arc_end = 2 * math.pi * cooldown_ratio
            
            # Dessiner l'arc de cooldown
            if cooldown_ratio > 0:
                pygame.draw.arc(
                    screen,
                    self.MAGMA_COLOR,
                    (pos_int[0] - self.radius - 3, pos_int[1] - self.radius - 3,
                     (self.radius + 3) * 2, (self.radius + 3) * 2),
                    0, arc_end, 2
                )

