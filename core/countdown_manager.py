import pygame
import math
from typing import Optional, Tuple
from core.enums import Kingdom
from core.race_manager import RaceManager

class CountdownAnimation:
    """Animation du décompte cinématique"""
    
    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # État du décompte
        self.total_duration = 105  # 3 secondes à 60 FPS
        self.current_frame = 0
        self.is_active = True
        
        # Phases du décompte
        self.phase_duration = 28  # 1 seconde par chiffre
        self.current_number = 3
        self.number_age = 0
        
        # Polices
        self.big_font = pygame.font.Font(None, 120)
        self.medium_font = pygame.font.Font(None, 60)
        self.small_font = pygame.font.Font(None, 36)
        
        # Couleurs et effets
        self.countdown_color = (255, 255, 255)
        self.glow_color = (255, 215, 0)  # Or
        self.shadow_color = (0, 0, 0)
        
        # Animation des particules
        self.particles = []
        self._init_particles()
    
    def _init_particles(self):
        """Initialise les particules de fond"""
        import random
        for _ in range(20):
            particle = {
                'x': random.randint(0, self.screen_width),
                'y': random.randint(0, self.screen_height),
                'speed': random.uniform(0.5, 2.0),
                'size': random.randint(1, 3),
                'alpha': random.randint(50, 150),
                'direction': random.uniform(0, 2 * math.pi)
            }
            self.particles.append(particle)
    
    def _ease_out_bounce(self, t):
        """Fonction d'easing pour effet rebond"""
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
    
    def _ease_in_out_cubic(self, t):
        """Fonction d'easing cubic"""
        if t < 0.5:
            return 4 * t * t * t
        else:
            return 1 - pow(-2 * t + 2, 3) / 2
    
    def update(self) -> bool:
        """Met à jour le décompte. Retourne False quand terminé."""
        if not self.is_active:
            return False
        
        self.current_frame += 1
        self.number_age += 1
        
        # Changer de chiffre toutes les 60 frames
        if self.number_age >= self.phase_duration:
            self.current_number -= 1
            self.number_age = 0
            
            if self.current_number < 0:
                self.is_active = False
                return False
        
        # Mettre à jour les particules
        self._update_particles()
        
        # Terminer après la durée totale
        if self.current_frame >= self.total_duration:
            self.is_active = False
            return False
        
        return True
    
    def _update_particles(self):
        """Met à jour les particules de fond"""
        for particle in self.particles:
            particle['x'] += math.cos(particle['direction']) * particle['speed']
            particle['y'] += math.sin(particle['direction']) * particle['speed']
            
            # Rebond sur les bords
            if particle['x'] < 0 or particle['x'] > self.screen_width:
                particle['direction'] = math.pi - particle['direction']
            if particle['y'] < 0 or particle['y'] > self.screen_height:
                particle['direction'] = -particle['direction']
            
            # Garder dans les limites
            particle['x'] = max(0, min(self.screen_width, particle['x']))
            particle['y'] = max(0, min(self.screen_height, particle['y']))
    
    def draw(self, screen: pygame.Surface):
        """Dessine le décompte cinématique"""
        if not self.is_active:
            return
        
        # Fond semi-transparent
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # Particules de fond
        self._draw_particles(screen)
        
        # Titre principal
        self._draw_title(screen)
        
        # Décompte principal
        self._draw_countdown_number(screen)
        
        # Informations des royaumes
        self._draw_kingdom_info(screen)
        
        # Barre de progression
        self._draw_progress_bar(screen)
    
    def _draw_particles(self, screen: pygame.Surface):
        """Dessine les particules de fond"""
        for particle in self.particles:
            alpha = particle['alpha']
            color = (255, 255, 255, alpha)
            
            # Surface temporaire pour l'alpha
            particle_surf = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surf, color, (particle['size'], particle['size']), particle['size'])
            
            screen.blit(particle_surf, (int(particle['x']), int(particle['y'])))
    
    def _draw_title(self, screen: pygame.Surface):
        """Dessine le titre 'COMBAT COMMENCE DANS'"""
        title_text = "FIGHT STARTS IN"
        
        # Texte avec ombre
        shadow = self.medium_font.render(title_text, True, self.shadow_color)
        main_text = self.medium_font.render(title_text, True, self.countdown_color)
        
        # Centrer le texte
        text_rect = main_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 100))
        shadow_rect = shadow.get_rect(center=(self.screen_width // 2 + 3, self.screen_height // 2 - 97))
        
        screen.blit(shadow, shadow_rect)
        screen.blit(main_text, text_rect)
    
    def _draw_countdown_number(self, screen: pygame.Surface):
        """Dessine le chiffre du décompte avec animations"""
        if self.current_number <= 0:
            # "COMBAT !" au lieu de 0
            text = "FIGHT !"
            color = (255, 100, 100)  # Rouge vif
        else:
            text = str(self.current_number)
            color = self.countdown_color
        
        # Animation du chiffre
        progress = self.number_age / self.phase_duration
        
        # Effet d'apparition avec rebond
        if progress < 0.3:
            scale = self._ease_out_bounce(progress / 0.3) * 1.2
        else:
            scale = 1.2 - 0.2 * self._ease_in_out_cubic((progress - 0.3) / 0.7)
        
        # Créer le texte avec la bonne taille
        font_size = int(120 * scale)
        scaled_font = pygame.font.Font(None, font_size)
        
        # Effet de glow
        glow_size = font_size + 10
        glow_font = pygame.font.Font(None, glow_size)
        glow_text = glow_font.render(text, True, self.glow_color)
        
        # Texte principal
        main_text = scaled_font.render(text, True, color)
        
        # Ombre
        shadow_text = scaled_font.render(text, True, self.shadow_color)
        
        # Positions centrées
        center_x, center_y = self.screen_width // 2, self.screen_height // 2
        
        glow_rect = glow_text.get_rect(center=(center_x, center_y))
        main_rect = main_text.get_rect(center=(center_x, center_y))
        shadow_rect = shadow_text.get_rect(center=(center_x + 5, center_y + 5))
        
        # Dessiner dans l'ordre : glow → ombre → texte principal
        glow_alpha = int(100 * (1 - progress) + 50)
        glow_surface = glow_text.copy()
        glow_surface.set_alpha(glow_alpha)
        
        screen.blit(glow_surface, glow_rect)
        screen.blit(shadow_text, shadow_rect)
        screen.blit(main_text, main_rect)
    
    def _draw_kingdom_info(self, screen: pygame.Surface):
        """Dessine les informations des royaumes avec leurs races"""
        # Obtenir les races actuelles des royaumes
        left_race = RaceManager.get_kingdom_race(Kingdom.LEFT)
        right_race = RaceManager.get_kingdom_race(Kingdom.RIGHT)
        
        # Obtenir les infos des races
        if left_race:
            left_info = RaceManager.get_race_info(left_race)
            left_name = left_info.get("name", "Royaume Gauche") if left_info else "Royaume Gauche"
            left_color = tuple(left_info.get("color", [255, 255, 255])) if left_info else (255, 255, 255)
        else:
            left_name = "Royaume Gauche"
            left_color = (255, 255, 255)
        
        if right_race:
            right_info = RaceManager.get_race_info(right_race)
            right_name = right_info.get("name", "Royaume Droit") if right_info else "Royaume Droit"
            right_color = tuple(right_info.get("color", [255, 255, 255])) if right_info else (255, 255, 255)
        else:
            right_name = "Royaume Droit"
            right_color = (255, 255, 255)
        
        # Textes des royaumes avec les bonnes couleurs
        left_text = self.small_font.render(left_name, True, left_color)
        right_text = self.small_font.render(right_name, True, right_color)
        
        vs_text = self.medium_font.render("VS", True, (255, 255, 255))
        
        # Positions
        y_position = self.screen_height // 2 + 120
        
        left_rect = left_text.get_rect(center=(self.screen_width // 4, y_position))
        vs_rect = vs_text.get_rect(center=(self.screen_width // 2, y_position))
        right_rect = right_text.get_rect(center=(3 * self.screen_width // 4, y_position))
        
        # Effet de pulsation
        pulse = math.sin(self.current_frame * 0.1) * 0.1 + 1.0
        
        # Dessiner avec effet de pulsation pour "VS"
        if pulse != 1.0:
            vs_font_size = int(60 * pulse)
            pulse_font = pygame.font.Font(None, vs_font_size)
            vs_text = pulse_font.render("VS", True, (255, 215, 0))
            vs_rect = vs_text.get_rect(center=(self.screen_width // 2, y_position))
        
        screen.blit(left_text, left_rect)
        screen.blit(vs_text, vs_rect)
        screen.blit(right_text, right_rect)
    
    def _draw_progress_bar(self, screen: pygame.Surface):
        """Dessine une barre de progression du décompte"""
        bar_width = 400
        bar_height = 8
        bar_x = (self.screen_width - bar_width) // 2
        bar_y = self.screen_height // 2 + 180
        
        # Progression globale
        progress = self.current_frame / self.total_duration
        
        # Fond de la barre
        pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        
        # Barre de progression
        progress_width = int(bar_width * progress)
        if progress_width > 0:
            # Gradient de couleur
            if progress < 0.33:
                color = (255, 200, 200)  # Rouge clair
            elif progress < 0.66:
                color = (255, 255, 200)  # Jaune clair
            else:
                color = (200, 255, 200)  # Vert clair
            
            pygame.draw.rect(screen, color, (bar_x, bar_y, progress_width, bar_height))
        
        # Contour
        pygame.draw.rect(screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2)

class CountdownManager:
    """Gestionnaire du décompte cinématique"""
    
    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.countdown_animation: Optional[CountdownAnimation] = None
        self.is_countdown_active = False
    
    def start_countdown(self):
        """Démarre un nouveau décompte"""
        self.countdown_animation = CountdownAnimation(self.screen_width, self.screen_height)
        self.is_countdown_active = True
    
    def update(self) -> bool:
        """Met à jour le décompte. Retourne True si encore actif."""
        if not self.is_countdown_active or not self.countdown_animation:
            return False
        
        still_active = self.countdown_animation.update()
        
        if not still_active:
            self.is_countdown_active = False
            self.countdown_animation = None
        
        return still_active
    
    def draw(self, screen: pygame.Surface):
        """Dessine le décompte s'il est actif"""
        if self.is_countdown_active and self.countdown_animation:
            self.countdown_animation.draw(screen)
    
    def is_active(self) -> bool:
        """Retourne True si le décompte est en cours"""
        return self.is_countdown_active
    
    def skip_countdown(self):
        """Permet de passer le décompte (pour tests ou impatience)"""
        self.is_countdown_active = False
        self.countdown_animation = None