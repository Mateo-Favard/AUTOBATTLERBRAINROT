import pygame
import math
from typing import List, Tuple
from core.utils import Vector2
from core.enums import Kingdom

class AttackAnimation:
    """Animation d'attaque fluide avec easing et effets visuels"""
    
    def __init__(self, attacker_pos: Vector2, target_pos: Vector2, attack_range: float, 
                 team_color: Tuple[int, int, int], attack_type: str = "melee"):
        self.attacker_pos = attacker_pos
        self.target_pos = target_pos
        self.attack_range = attack_range
        self.team_color = team_color
        self.attack_type = attack_type
        
        # Animation parameters - Plus longue pour plus de fluidité
        self.duration = 30  # frames (0.5 sec à 60 FPS)
        self.age = 0
        self.is_active = True
        
        # Calculer l'angle d'attaque
        direction = target_pos - attacker_pos
        if direction.length() > 0:
            self.attack_angle = math.atan2(direction.y, direction.x)
        else:
            self.attack_angle = 0
        
        # Paramètres du balayage selon le type
        if attack_type == "melee":
            self.arc_span = math.pi/3  # 60° total
            self.line_thickness = 3
            self.alpha_max = 180
            self.particle_count = 8
        elif attack_type == "ranged":
            self.arc_span = math.pi/6  # 30° total
            self.line_thickness = 2
            self.alpha_max = 140
            self.particle_count = 5
        else:  # special
            self.arc_span = math.pi/2  # 90° total
            self.line_thickness = 4
            self.alpha_max = 220
            self.particle_count = 12
        
        # Angles de début et fin
        self.sweep_start_angle = self.attack_angle - self.arc_span/2
        self.sweep_end_angle = self.attack_angle + self.arc_span/2
        
        # Animation en plusieurs phases
        self.phase_1_duration = int(self.duration * 0.2)  # Charge up
        self.phase_2_duration = int(self.duration * 0.4)  # Balayage principal
        self.phase_3_duration = self.duration - self.phase_1_duration - self.phase_2_duration  # Fade out
        
        # Particules pour effet visuel
        self.particles = []
        self._init_particles()
    
    def _init_particles(self):
        """Initialise les particules d'effet"""
        for i in range(self.particle_count):
            angle = self.sweep_start_angle + (self.sweep_end_angle - self.sweep_start_angle) * (i / self.particle_count)
            distance = self.attack_range * 0.7 * (0.8 + 0.4 * (i / self.particle_count))
            
            particle = {
                'angle': angle,
                'distance': distance,
                'base_distance': distance,
                'speed': 0.3 + 0.7 * (i / self.particle_count),
                'alpha': 0,
                'size': 2 + (i % 3)
            }
            self.particles.append(particle)
    
    def _ease_in_out_cubic(self, t):
        """Fonction d'easing pour des mouvements plus naturels"""
        if t < 0.5:
            return 4 * t * t * t
        else:
            return 1 - pow(-2 * t + 2, 3) / 2
    
    def _ease_out_bounce(self, t):
        """Easing avec effet de rebond"""
        if t < 1/2.75:
            return 7.5625 * t * t
        elif t < 2/2.75:
            t -= 1.5/2.75
            return 7.5625 * t * t + 0.75
        elif t < 2.5/2.75:
            t -= 2.25/2.75
            return 7.5625 * t * t + 0.9375
        else:
            t -= 2.625/2.75
            return 7.5625 * t * t + 0.984375
    
    def update(self) -> bool:
        """Met à jour l'animation avec transitions fluides"""
        if not self.is_active:
            return False
        
        self.age += 1
        
        if self.age >= self.duration:
            self.is_active = False
            return False
        
        # Mise à jour des particules
        self._update_particles()
        
        return True
    
    def _update_particles(self):
        """Met à jour les particules pour l'effet visuel"""
        # Déterminer la phase actuelle
        if self.age <= self.phase_1_duration:
            # Phase 1: Charge up
            progress = self.age / self.phase_1_duration
            for particle in self.particles:
                particle['alpha'] = int(150 * self._ease_in_out_cubic(progress))
                particle['distance'] = particle['base_distance'] * (0.5 + 0.5 * progress)
        
        elif self.age <= self.phase_1_duration + self.phase_2_duration:
            # Phase 2: Balayage principal
            phase_age = self.age - self.phase_1_duration
            progress = phase_age / self.phase_2_duration
            
            for i, particle in enumerate(self.particles):
                # Effet de vague dans le balayage
                wave_delay = i / len(self.particles) * 0.3
                adjusted_progress = max(0, min(1, (progress - wave_delay) / (1 - wave_delay)))
                
                particle['alpha'] = int(255 * self._ease_out_bounce(adjusted_progress))
                particle['distance'] = particle['base_distance'] * (1 + 0.2 * math.sin(adjusted_progress * math.pi))
        
        else:
            # Phase 3: Fade out
            phase_age = self.age - self.phase_1_duration - self.phase_2_duration
            progress = phase_age / self.phase_3_duration
            
            for particle in self.particles:
                particle['alpha'] = int(255 * (1 - self._ease_in_out_cubic(progress)))
                particle['distance'] = particle['base_distance'] * (1 + 0.1 * progress)
    
    def draw(self, screen: pygame.Surface):
        """Dessine l'animation fluide avec effets"""
        if not self.is_active:
            return
        
        # Surface temporaire pour les effets avec alpha
        size = int(self.attack_range * 2.2)
        temp_surface = pygame.Surface((size, size), pygame.SRCALPHA)
        center = (size // 2, size // 2)
        
        # Dessiner l'animation selon la phase
        if self.age <= self.phase_1_duration:
            self._draw_charge_up(temp_surface, center)
        elif self.age <= self.phase_1_duration + self.phase_2_duration:
            self._draw_main_sweep(temp_surface, center)
        else:
            self._draw_fade_out(temp_surface, center)
        
        # Blitter sur l'écran
        screen_pos = (
            int(self.attacker_pos.x - size // 2),
            int(self.attacker_pos.y - size // 2)
        )
        screen.blit(temp_surface, screen_pos)
    
    def _draw_charge_up(self, surface: pygame.Surface, center: Tuple[int, int]):
        """Phase de charge - cercles concentriques"""
        progress = self.age / self.phase_1_duration
        eased_progress = self._ease_in_out_cubic(progress)
        
        # Cercles concentriques qui grandissent
        for i in range(3):
            radius = int(self.attack_range * 0.3 * (i + 1) * eased_progress)
            alpha = int(100 * (1 - eased_progress) * (1 - i * 0.2))
            
            if radius > 0 and alpha > 0:
                color = (*self.team_color, alpha)
                
                # Créer surface pour ce cercle
                circle_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(circle_surf, color, (radius, radius), radius, 2)
                
                surface.blit(circle_surf, (center[0] - radius, center[1] - radius))
    
    def _draw_main_sweep(self, surface: pygame.Surface, center: Tuple[int, int]):
        """Phase principale - balayage fluide avec particules"""
        phase_age = self.age - self.phase_1_duration
        progress = phase_age / self.phase_2_duration
        
        # Dessiner les particules
        for particle in self.particles:
            if particle['alpha'] > 0:
                # Position de la particule
                x = center[0] + particle['distance'] * math.cos(particle['angle'])
                y = center[1] + particle['distance'] * math.sin(particle['angle'])
                
                # Couleur avec alpha
                alpha = min(255, particle['alpha'])
                color = (*self.team_color, alpha)
                
                # Dessiner la particule
                size = particle['size']
                if size > 0:
                    part_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                    pygame.draw.circle(part_surf, color, (size, size), size)
                    surface.blit(part_surf, (int(x - size), int(y - size)))
        
        # Lignes de connexion entre particules pour effet de balayage
        self._draw_sweep_connections(surface, center, progress)
    
    def _draw_sweep_connections(self, surface: pygame.Surface, center: Tuple[int, int], progress: float):
        """Dessine les connexions entre particules pour l'effet de balayage"""
        eased_progress = self._ease_out_bounce(progress)
        
        # Calculer l'angle actuel du balayage
        current_angle = self.sweep_start_angle + (self.sweep_end_angle - self.sweep_start_angle) * eased_progress
        
        # Ligne principale de balayage
        end_x = center[0] + self.attack_range * 0.9 * math.cos(current_angle)
        end_y = center[1] + self.attack_range * 0.9 * math.sin(current_angle)
        
        alpha = int(200 * (1 - abs(progress - 0.5) * 2))  # Max au milieu
        color = (*self.team_color, alpha)
        
        # Surface pour la ligne principale
        if alpha > 0:
            line_surf = pygame.Surface((abs(int(end_x - center[0])) + 20, abs(int(end_y - center[1])) + 20), pygame.SRCALPHA)
            line_center = (10, 10)
            line_end = (int(end_x - center[0]) + 10, int(end_y - center[1]) + 10)
            
            pygame.draw.line(line_surf, color[:3], line_center, line_end, self.line_thickness + 1)
            surface.blit(line_surf, (center[0] - 10, center[1] - 10))
        
        # Effet de traînée
        trail_length = 5
        for i in range(trail_length):
            trail_progress = max(0, eased_progress - i * 0.05)
            trail_angle = self.sweep_start_angle + (self.sweep_end_angle - self.sweep_start_angle) * trail_progress
            
            trail_x = center[0] + self.attack_range * 0.8 * math.cos(trail_angle)
            trail_y = center[1] + self.attack_range * 0.8 * math.sin(trail_angle)
            
            trail_alpha = int(alpha * (1 - i / trail_length) * 0.5)
            if trail_alpha > 0:
                trail_color = (*self.team_color, trail_alpha)
                trail_surf = pygame.Surface((6, 6), pygame.SRCALPHA)
                pygame.draw.circle(trail_surf, trail_color, (3, 3), 3 - i)
                surface.blit(trail_surf, (int(trail_x - 3), int(trail_y - 3)))
    
    def _draw_fade_out(self, surface: pygame.Surface, center: Tuple[int, int]):
        """Phase finale - disparition avec effet d'ondulation"""
        phase_age = self.age - self.phase_1_duration - self.phase_2_duration
        progress = phase_age / self.phase_3_duration
        
        # Effet d'ondulation qui s'estompe
        for particle in self.particles:
            if particle['alpha'] > 0:
                x = center[0] + particle['distance'] * math.cos(particle['angle'])
                y = center[1] + particle['distance'] * math.sin(particle['angle'])
                
                # Ondulation
                wave_offset = math.sin(progress * math.pi * 3) * 5 * (1 - progress)
                x += wave_offset * math.cos(particle['angle'] + math.pi/2)
                y += wave_offset * math.sin(particle['angle'] + math.pi/2)
                
                alpha = particle['alpha']
                color = (*self.team_color, alpha)
                
                size = max(1, particle['size'] * (1 - progress))
                if size > 0 and alpha > 0:
                    fade_surf = pygame.Surface((int(size * 2), int(size * 2)), pygame.SRCALPHA)
                    pygame.draw.circle(fade_surf, color, (int(size), int(size)), int(size))
                    surface.blit(fade_surf, (int(x - size), int(y - size)))

class AttackAnimationManager:
    """Gestionnaire global des animations d'attaque fluides"""
    
    def __init__(self):
        self.animations: List[AttackAnimation] = []
        self.max_concurrent_animations = 10  # Limite pour les performances
    
    def add_attack_animation(self, attacker_pos: Vector2, target_pos: Vector2, 
                           attack_range: float, kingdom: Kingdom, attack_type: str = "melee"):
        """Ajoute une nouvelle animation d'attaque fluide"""
        # Limiter le nombre d'animations simultanées
        if len(self.animations) >= self.max_concurrent_animations:
            # Supprimer la plus ancienne
            self.animations.pop(0)
        
        # Couleur selon l'équipe (plus vives pour meilleur contraste)
        if kingdom == Kingdom.LEFT:
            team_color = (255, 80, 80)   # Rouge vif pour orcs
        else:
            team_color = (80, 150, 255)  # Bleu vif pour elfes
        
        animation = AttackAnimation(attacker_pos, target_pos, attack_range, team_color, attack_type)
        self.animations.append(animation)
    
    def update(self):
        """Met à jour toutes les animations"""
        # Supprimer les animations terminées
        self.animations = [anim for anim in self.animations if anim.update()]
    
    def draw(self, screen: pygame.Surface):
        """Dessine toutes les animations actives"""
        # Dessiner dans l'ordre inverse pour que les plus récentes soient au-dessus
        for animation in reversed(self.animations):
            animation.draw(screen)
    
    def clear(self):
        """Supprime toutes les animations"""
        self.animations.clear()

# Instance globale du gestionnaire
attack_animation_manager = AttackAnimationManager()

# =============================================================================
# AMÉLIORATIONS SUPPLÉMENTAIRES OPTIONNELLES
# =============================================================================

class ImpactEffect:
    """Effet d'impact au point de contact"""
    
    def __init__(self, pos: Vector2, color: Tuple[int, int, int]):
        self.pos = pos
        self.color = color
        self.age = 0
        self.duration = 15
        self.is_active = True
    
    def update(self) -> bool:
        self.age += 1
        if self.age >= self.duration:
            self.is_active = False
            return False
        return True
    
    def draw(self, screen: pygame.Surface):
        if not self.is_active:
            return
        
        progress = self.age / self.duration
        
        # Cercle qui grandit et s'estompe
        radius = int(15 * progress)
        alpha = int(200 * (1 - progress))
        
        if radius > 0 and alpha > 0:
            impact_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            color = (*self.color, alpha)
            pygame.draw.circle(impact_surf, color, (radius, radius), radius, 3)
            
            pos = (int(self.pos.x - radius), int(self.pos.y - radius))
            screen.blit(impact_surf, pos)

# Ajouter au manager si vous voulez les effets d'impact
class EnhancedAttackAnimationManager(AttackAnimationManager):
    """Version avec effets d'impact"""
    
    def __init__(self):
        super().__init__()
        self.impact_effects: List[ImpactEffect] = []
    
    def add_impact_effect(self, pos: Vector2, kingdom: Kingdom):
        """Ajoute un effet d'impact"""
        color = (255, 80, 80) if kingdom == Kingdom.LEFT else (80, 150, 255)
        effect = ImpactEffect(pos, color)
        self.impact_effects.append(effect)
    
    def update(self):
        super().update()
        self.impact_effects = [effect for effect in self.impact_effects if effect.update()]
    
    def draw(self, screen: pygame.Surface):
        super().draw(screen)
        for effect in self.impact_effects:
            effect.draw(screen)
    
    def clear(self):
        super().clear()
        self.impact_effects.clear()