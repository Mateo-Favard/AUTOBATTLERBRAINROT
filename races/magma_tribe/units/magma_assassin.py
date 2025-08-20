"""
Assassin Cendré - DPS rapide avec brûlure forte mais courte
"""
import pygame
import random
from typing import List, Optional
from core.unit_base import Unit
from core.utils import Vector2
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit
from core.attack_animation import attack_animation_manager
from races.magma_tribe.units.magma_warrior import BurnEffect


@register_unit(UnitType.MAGMA_ASSASSIN)
class MagmaAssassin(Unit):
    """Assassin Cendré - DPS rapide avec brûlure intense"""
    
    # Couleur de faction : orange magma plus sombre pour l'assassin
    MAGMA_COLOR = (255, 140, 0)
    CINDER_COLOR = (180, 60, 30)  # Plus sombre, cendré
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        
        # Stats de brûlure de l'assassin (plus forte mais plus courte)
        self.burn_damage = 6  # Dégâts par tick (double du guerrier)
        self.burn_duration = 45  # 0.75 secondes (moitié du guerrier)
        self.burn_tick_interval = 10  # Tick plus rapide
        
        # Override la couleur pour la faction Magma
        self.base_color = self.CINDER_COLOR
        self.color = self.CINDER_COLOR
        
        # Particules de dash
        self.dash_particles = []
    
    def get_weapon_size_multiplier(self) -> float:
        """L'Assassin Cendré a des dagues enflammées"""
        return 1.2
    
    def get_weapon_offset(self) -> tuple:
        """Offset pour les dagues"""
        return (3, 0)
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible les unités fragiles (healers, archers, unités blessées)"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # Priorité aux cibles fragiles
        priority_targets = []
        for enemy in enemies:
            # Healers et archers
            if enemy.unit_type in [UnitType.HEALER, UnitType.ARCHER, UnitType.ELF_HEALER]:
                priority_targets.append((enemy, 3))  # Haute priorité
            # Unités blessées (moins de 40% HP)
            elif enemy.hp < enemy.max_hp * 0.4:
                priority_targets.append((enemy, 2))
            # Autres unités
            else:
                priority_targets.append((enemy, 1))
        
        # Trier par priorité puis par distance
        if priority_targets:
            priority_targets.sort(key=lambda x: (-x[1], (self.pos - x[0].pos).length()))
            return priority_targets[0][0]
        
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement d'assassin - dash rapide et repositionnement"""
        if self.movement_cooldown == 0:
            if target_distance > self.attack_range * 1.1:
                # Dash vers la cible avec particules
                self.dash_towards(self.target.pos)
                self.movement_cooldown = int(self.movement_cooldown_max * 0.7)  # Cooldown réduit
                
                # Créer des particules de dash
                self._create_dash_particles()
            elif target_distance < self.attack_range * 0.3:
                # Trop proche, esquive latérale
                if random.random() < 0.4:
                    lateral = Vector2(-self.facing.y, self.facing.x)
                    if random.random() < 0.5:
                        lateral = lateral * -1
                    self.velocity = lateral * self.dash_speed * 1.2
                    self.movement_cooldown = 15
                    self._create_dash_particles()
    
    def can_attack(self, target: Unit) -> bool:
        """L'assassin peut attaquer sous plusieurs angles"""
        return True  # Très flexible
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Attaque rapide avec brûlure intense"""
        # Animation d'attaque avec étincelles
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "cinder_strike"
        )
        
        # Dégâts directs
        damage = self.damage
        
        # Bonus de critique pour l'assassin
        if random.random() < 0.3:  # 30% de chance de critique
            damage = int(damage * 1.8)
            # Effet visuel supplémentaire pour le critique
            self._create_crit_sparks(target.pos)
        
        target.take_damage(damage)
        
        # Appliquer la brûlure intense
        self._apply_intense_burn(target)
        
        # Son de l'impact (étincelles)
        from core.sound import SoundManager
        if hasattr(SoundManager, 'play_cinder_strike'):
            SoundManager.play_cinder_strike()
        
        self.attack_cooldown = self.attack_cooldown_max
    
    def _apply_intense_burn(self, target: Unit):
        """Applique une brûlure intense mais courte"""
        # Créer l'attribut burn_effects s'il n'existe pas
        if not hasattr(target, 'burn_effects'):
            target.burn_effects = []
            target.burn_flash = 0
        
        # Vérifier si une brûlure de cet assassin existe déjà
        existing_burn = None
        for burn in target.burn_effects:
            if burn.source == self:
                existing_burn = burn
                break
        
        if existing_burn:
            # Rafraîchir la durée
            existing_burn.refresh()
        else:
            # Ajouter une nouvelle brûlure intense
            new_burn = BurnEffect(
                self.burn_damage,
                self.burn_tick_interval,
                self.burn_duration,
                self
            )
            target.burn_effects.append(new_burn)
    
    def _create_dash_particles(self):
        """Crée des particules d'étincelles lors du dash"""
        for _ in range(5):
            particle = {
                'pos': Vector2(self.pos.x, self.pos.y),
                'velocity': Vector2(
                    random.uniform(-2, 2),
                    random.uniform(-2, 2)
                ),
                'lifetime': 20,
                'size': random.randint(2, 4)
            }
            self.dash_particles.append(particle)
    
    def _create_crit_sparks(self, target_pos: Vector2):
        """Crée des étincelles lors d'un coup critique"""
        # Utiliser l'animation manager pour un effet spécial
        attack_animation_manager.add_attack_animation(
            self.pos, target_pos, self.attack_range * 0.5, self.kingdom, "crit_sparks"
        )
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Update avec gestion des particules"""
        # Update normal
        result = super().update(all_units, arena_bounds, projectiles)
        
        # Mettre à jour les particules de dash
        self.dash_particles = [
            p for p in self.dash_particles
            if self._update_particle(p)
        ]
        
        # Gérer les effets de brûlure si cette unité en a
        if hasattr(self, 'burn_effects') and self.burn_effects:
            self.burn_effects = [
                burn for burn in self.burn_effects 
                if burn.update(self)
            ]
            
            if hasattr(self, 'burn_flash') and self.burn_flash > 0:
                self.burn_flash -= 1
        
        return result
    
    def _update_particle(self, particle) -> bool:
        """Met à jour une particule. Retourne False si elle doit être supprimée"""
        particle['pos'] = particle['pos'] + particle['velocity']
        particle['velocity'] = particle['velocity'] * 0.9  # Friction
        particle['lifetime'] -= 1
        return particle['lifetime'] > 0
    
    def draw_specific_elements(self, screen: pygame.Surface, pos_int: tuple):
        """Dessine les éléments spécifiques de l'Assassin Cendré"""
        # D'abord dessiner l'arme (appel parent)
        super().draw_specific_elements(screen, pos_int)
        
        # Dessiner les particules de dash
        for particle in self.dash_particles:
            alpha = int(255 * (particle['lifetime'] / 20))
            particle_surface = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
            
            # Couleur rouge-orange pour les étincelles
            color = (255, 100 + random.randint(0, 50), 50, alpha)
            pygame.draw.circle(
                particle_surface,
                color,
                (particle['size'], particle['size']),
                particle['size']
            )
            
            screen.blit(
                particle_surface,
                (int(particle['pos'].x) - particle['size'], 
                 int(particle['pos'].y) - particle['size'])
            )
        
        # Effet de traînée de chaleur lors du mouvement
        if self.velocity.length() > 5:
            # Traînée semi-transparente
            trail_surface = pygame.Surface((self.radius * 3, self.radius * 3), pygame.SRCALPHA)
            trail_color = (*self.MAGMA_COLOR, 50)
            pygame.draw.circle(
                trail_surface,
                trail_color,
                (self.radius * 1.5, self.radius * 1.5),
                self.radius
            )
            
            # Position décalée dans la direction opposée au mouvement
            direction = self.velocity.normalized() if self.velocity.length() > 0 else Vector2(0, 0)
            trail_pos = (
                pos_int[0] - direction.x * 10 - self.radius * 1.5,
                pos_int[1] - direction.y * 10 - self.radius * 1.5
            )
            screen.blit(trail_surface, trail_pos)
    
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
        """Dessine le halo de brûlure (version assassin)"""
        if not self.is_alive:
            return
            
        pos_int = (int(self.pos.x), int(self.pos.y))
        
        # Halo plus intense pour l'assassin
        halo_radius = self.radius + 6
        halo_surface = pygame.Surface((halo_radius * 2, halo_radius * 2), pygame.SRCALPHA)
        
        # Pulsation plus rapide
        pulse = abs(pygame.time.get_ticks() % 500 - 250) / 250
        alpha = int(100 + pulse * 50)
        
        pygame.draw.circle(
            halo_surface,
            (*self.MAGMA_COLOR, alpha),
            (halo_radius, halo_radius),
            halo_radius,
            2
        )
        
        screen.blit(
            halo_surface,
            (pos_int[0] - halo_radius, pos_int[1] - halo_radius)
        )
    
    def _draw_burn_indicator(self, screen: pygame.Surface):
        """Dessine l'indicateur de DoT (version assassin)"""
        if not self.is_alive or not self.burn_effects:
            return
        
        pos_int = (int(self.pos.x), int(self.pos.y))
        
        # Barre plus petite pour l'assassin
        bar_width = 16
        bar_height = 2
        bar_x = pos_int[0] - bar_width // 2
        bar_y = pos_int[1] + self.radius + 6
        
        if self.burn_effects:
            max_duration = self.burn_effects[0].duration
            remaining = self.burn_effects[0].remaining_duration
            progress = remaining / max_duration if max_duration > 0 else 0
            
            # Fond rouge sombre
            pygame.draw.rect(screen, (60, 15, 10), (bar_x, bar_y, bar_width, bar_height))
            
            # Barre orange vif (brûlure intense)
            if progress > 0:
                fill_width = int(bar_width * progress)
                pygame.draw.rect(screen, (255, 100, 40), (bar_x, bar_y, fill_width, bar_height))