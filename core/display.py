import pygame
from typing import List, Optional
from core.unit_base import Unit
from core.projectile import Projectile
from core.arena import Arena
from core.utils import load_stats
from config.settings import *
from core.enums import Kingdom, UnitType

class Display:
    """Gestionnaire de l'affichage"""
    
    def __init__(self, screen: pygame.Surface, arena: Arena):
        self.screen = screen
        self.arena = arena
        
        # Polices
        self.hp_font = pygame.font.Font(None, HP_FONT_SIZE)
        self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE)
        self.small_font = pygame.font.Font(None, SMALL_FONT_SIZE)
        
        # Données des royaumes
        self.kingdom_data = load_stats()["kingdoms"]
    
    def draw_frame(self, units: List[Unit], projectiles: List[Projectile], 
                   battle_ended: bool = False, winner: Optional[Kingdom] = None):
        """Dessine une frame complète"""
        # Fond
        self.screen.fill(BLACK)
        
        # Arène
        self.arena.draw(self.screen)
        
        # Titres des royaumes
        self._draw_kingdom_titles()
        
        # Score
        self._draw_score(units)
        
        # Projectiles (sous les unités)
        for projectile in projectiles:
            projectile.draw(self.screen)
        
        # Unités
        for unit in units:
            unit.draw(self.screen, self.hp_font)
        
        # Message de fin
        if battle_ended and winner:
            self._draw_victory_message(winner)
        
        # Instructions
        self._draw_instructions()
        
        pygame.display.flip()
    
    def _draw_kingdom_titles(self):
        """Dessine les noms des royaumes"""
        left_data = self.kingdom_data["LEFT"]
        right_data = self.kingdom_data["RIGHT"]
        
        left_text = self.title_font.render(left_data["name"], True, tuple(left_data["color"]))
        right_text = self.title_font.render(right_data["name"], True, tuple(right_data["color"]))
        
        self.screen.blit(left_text, (self.arena.x, self.arena.y - 40))
        self.screen.blit(right_text, (self.arena.x + self.arena.arena_width - right_text.get_width(), self.arena.y - 40))
    
    def _draw_score(self, units: List[Unit]):
        """Dessine le score actuel"""
        left_alive = sum(1 for u in units if u.is_alive and u.kingdom == Kingdom.LEFT)
        right_alive = sum(1 for u in units if u.is_alive and u.kingdom == Kingdom.RIGHT)
        
        score_text = self.small_font.render(f"{left_alive} vs {right_alive}", True, WHITE)
        score_x = self.arena.x + self.arena.arena_width // 2 - score_text.get_width() // 2
        self.screen.blit(score_text, (score_x, self.arena.y - 30))
    
    def _draw_victory_message(self, winner: Kingdom):
        """Dessine le message de victoire"""
        winner_name = self.kingdom_data[winner.value]["name"]
        victory_text = self.title_font.render(f"Victoire : {winner_name} !", True, WHITE)
        
        text_rect = victory_text.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2))
        
        # Fond semi-transparent
        overlay = pygame.Surface((text_rect.width + 40, text_rect.height + 20))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (text_rect.x - 20, text_rect.y - 10))
        
        self.screen.blit(victory_text, text_rect)

    def _draw_instructions(self):
        """Dessine les instructions avec unités spéciales"""
        instructions = [
            " ORCS vs ELFES - Bataille Épique ! ",
            "Orcs: Warlords blindés  | Elfes: Healers magiques ",
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.small_font.render(instruction, True, WHITE)
            self.screen.blit(text, (10, self.screen.get_height() - 80 + i * 25))