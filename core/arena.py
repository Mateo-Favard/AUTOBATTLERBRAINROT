import pygame
from typing import Tuple
from config.settings import *

class Arena:
    """Gestionnaire de l'arène de combat"""
    
    def __init__(self, window_width: int, window_height: int, arena_width: int, arena_height: int):
        self.window_width = window_width
        self.window_height = window_height
        self.arena_width = arena_width
        self.arena_height = arena_height
        
        # Position centrée dans la fenêtre
        self.x = (window_width - arena_width) // 2
        self.y = (window_height - arena_height) // 2
        
        # Limites intérieures (zone de jeu sans les murs)
        self.bounds = (
            self.x + ARENA_WALL_THICKNESS,                    # left
            self.y + ARENA_WALL_THICKNESS,                    # top  
            self.x + arena_width - ARENA_WALL_THICKNESS,      # right
            self.y + arena_height - ARENA_WALL_THICKNESS      # bottom
        )
    
    def get_bounds(self) -> Tuple[float, float, float, float]:
        """Retourne les limites de l'arène (left, top, right, bottom)"""
        return self.bounds
    
    def get_center(self) -> Tuple[float, float]:
        """Retourne le centre de l'arène"""
        left, top, right, bottom = self.bounds
        return ((left + right) / 2, (top + bottom) / 2)
    
    def get_spawn_zones(self) -> Tuple[Tuple[float, float], Tuple[float, float]]:
        """Retourne les zones de spawn pour chaque royaume (left, right)"""
        left, top, right, bottom = self.bounds
        
        # Zone de spawn gauche (20% de la largeur)
        left_spawn = (left + 50, (top + bottom) / 2)
        
        # Zone de spawn droite (20% de la largeur)  
        right_spawn = (right - 50, (top + bottom) / 2)
        
        return left_spawn, right_spawn
    
    def is_inside(self, x: float, y: float, radius: float = 0) -> bool:
        """Vérifie si un point (avec rayon optionnel) est dans l'arène"""
        left, top, right, bottom = self.bounds
        return (left + radius <= x <= right - radius and 
                top + radius <= y <= bottom - radius)
    
    def clamp_to_bounds(self, x: float, y: float, radius: float) -> Tuple[float, float]:
        """Force une position à rester dans les limites de l'arène"""
        left, top, right, bottom = self.bounds
        
        clamped_x = max(left + radius, min(x, right - radius))
        clamped_y = max(top + radius, min(y, bottom - radius))
        
        return clamped_x, clamped_y
    
    def draw(self, screen: pygame.Surface):
        """Dessine l'arène avec ses murs"""
        # Fond de l'arène (optionnel - zone de jeu visible)
        inner_rect = pygame.Rect(
            self.x + ARENA_WALL_THICKNESS,
            self.y + ARENA_WALL_THICKNESS, 
            self.arena_width - 2 * ARENA_WALL_THICKNESS,
            self.arena_height - 2 * ARENA_WALL_THICKNESS
        )
        pygame.draw.rect(screen, (10, 15, 25), inner_rect)  # Fond légèrement différent
        
        # Murs blancs épais
        pygame.draw.rect(screen, WHITE, 
                        (self.x, self.y, self.arena_width, self.arena_height), 
                        ARENA_WALL_THICKNESS)
        
        # Ligne centrale (optionnelle pour visualiser la séparation)
        center_x = self.x + self.arena_width // 2
        pygame.draw.line(screen, (40, 40, 40), 
                        (center_x, self.y + ARENA_WALL_THICKNESS),
                        (center_x, self.y + self.arena_height - ARENA_WALL_THICKNESS), 2)
