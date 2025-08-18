import os
import unicodedata
import pygame
from typing import List, Optional
from core.unit_base import Unit
from core.projectile import Projectile
from core.arena import Arena
from core.utils import load_stats
from config.settings import *
from core.enums import Kingdom, UnitType

def _slugify_name(name: str) -> str:
    # simplifie "Orcs", "Elfes" -> "orc", "elf"
    txt = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    txt = txt.lower().strip()
    # mapping rapide pour variantes
    replacements = {
        "orcs": "orc", "orc": "orc",
        "elfe": "elf", "elfes": "elf", "elves": "elf", "elf": "elf"
    }
    return replacements.get(txt, txt.replace(" ", ""))

def _find_audio(path_without_ext: str) -> Optional[str]:
    for ext in (".wav", ".ogg", ".mp3"):
        p = path_without_ext + ext
        if os.path.exists(p):
            return p
    return None

class Display:
    """Gestionnaire de l'affichage + voix d'intro (ex: assets/speech/orcvself.wav)"""
    
    def __init__(self, screen: pygame.Surface, arena: Arena):
        self.screen = screen
        self.arena = arena
        
        # Polices
        self.hp_font = pygame.font.Font(None, HP_FONT_SIZE)
        self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE)
        self.small_font = pygame.font.Font(None, SMALL_FONT_SIZE)
        
        # Données des royaumes (LEFT/RIGHT)
        self.kingdom_data = load_stats()["kingdoms"]

        # Audio
        self._intro_played = False
        self._intro_sound = None
        self._prepare_intro_audio()

    def _prepare_intro_audio(self):
        """Charge (si dispo) le son d’intro matching LEFT vs RIGHT, p.ex. orcvself."""
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
        except Exception:
            # pas bloquant si l'audio ne peut pas s'initialiser
            return
        
        left_name = _slugify_name(self.kingdom_data["LEFT"]["name"])
        right_name = _slugify_name(self.kingdom_data["RIGHT"]["name"])
        key = f"{left_name}vs{right_name}"  # ex: "orcvself"
        path_no_ext = os.path.join("assets", "speech", key)
        audio_path = _find_audio(path_no_ext)
        if audio_path:
            try:
                self._intro_sound = pygame.mixer.Sound(audio_path)
            except Exception:
                self._intro_sound = None

    def _maybe_play_intro(self):
        if not self._intro_played and self._intro_sound:
            try:
                self._intro_sound.play()
            except Exception:
                pass
            self._intro_played = True

    def draw_frame(self, units: List[Unit], projectiles: List[Projectile], 
                   battle_ended: bool = False, winner: Optional[Kingdom] = None):
        """Dessine une frame complète + joue la voix d’intro au tout début."""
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

        # Joue la voix d'intro une seule fois, quand tout est prêt
        if not battle_ended:
            self._maybe_play_intro()
    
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
        # Obtenir le nom de la race gagnante
        from core.race_manager import RaceManager
        race_type = RaceManager.get_kingdom_race(winner)
        
        if race_type:
            race_info = RaceManager.get_race_info(race_type)
            winner_name = race_info.get("name", "Inconnu") if race_info else "Inconnu"
        else:
            winner_name = "Royaume Sans Race"

        victory_text = self.title_font.render(f"Winner is {winner_name} !", True, WHITE)
        text_rect = victory_text.get_rect(center=(self.screen.get_width() // 2, self.screen.get_height() // 2))
        
        # Fond semi-transparent
        overlay = pygame.Surface((text_rect.width + 40, text_rect.height + 20))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (text_rect.x - 20, text_rect.y - 10))
        
        self.screen.blit(victory_text, text_rect)
    
    def draw_winner_message(self, winner: Kingdom):
        """Alias pour _draw_victory_message pour compatibilité"""
        self._draw_victory_message(winner)

    def _draw_instructions(self):
        """Dessine les instructions (tu peux compléter)."""
        instructions = []
        for i, instruction in enumerate(instructions):
            text = self.small_font.render(instruction, True, WHITE)
            self.screen.blit(text, (10, self.screen.get_height() - 80 + i * 25))
