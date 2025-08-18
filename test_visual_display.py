"""
Script de test visuel pour vérifier les changements dynamiques
Lance une mini-fenêtre pour tester les couleurs et noms
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pygame
from core.registry.auto_loader import initialize_registry
from core.race_manager import RaceManager
from core.enums import Kingdom, RaceType
from core.utils import Vector2
from units.common import Warrior, Archer
from config.settings import *

def test_visual_display():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Test Couleurs et Noms Dynamiques")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36)
    small_font = pygame.font.Font(None, 24)
    
    # Initialiser le système
    initialize_registry()
    
    # Races disponibles
    races = [RaceType.ORC, RaceType.ELF, RaceType.DWARF]
    current_left_idx = 0
    current_right_idx = 1
    
    # Définir les races initiales
    RaceManager.set_kingdom_race(Kingdom.LEFT, races[current_left_idx])
    RaceManager.set_kingdom_race(Kingdom.RIGHT, races[current_right_idx])
    
    # Créer des unités de test
    units_left = [
        Warrior(Vector2(200, 200), Kingdom.LEFT, "WARRIOR"),
        Archer(Vector2(200, 300), Kingdom.LEFT, "ARCHER")
    ]
    
    units_right = [
        Warrior(Vector2(600, 200), Kingdom.RIGHT, "WARRIOR"),
        Archer(Vector2(600, 300), Kingdom.RIGHT, "ARCHER")
    ]
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_z:  # Changer race gauche
                    current_left_idx = (current_left_idx + 1) % len(races)
                    RaceManager.set_kingdom_race(Kingdom.LEFT, races[current_left_idx])
                    # Recréer les unités pour appliquer les nouvelles couleurs
                    units_left = [
                        Warrior(Vector2(200, 200), Kingdom.LEFT, "WARRIOR"),
                        Archer(Vector2(200, 300), Kingdom.LEFT, "ARCHER")
                    ]
                elif event.key == pygame.K_c:  # Changer race droite
                    current_right_idx = (current_right_idx + 1) % len(races)
                    RaceManager.set_kingdom_race(Kingdom.RIGHT, races[current_right_idx])
                    # Recréer les unités
                    units_right = [
                        Warrior(Vector2(600, 200), Kingdom.RIGHT, "WARRIOR"),
                        Archer(Vector2(600, 300), Kingdom.RIGHT, "ARCHER")
                    ]
        
        # Effacer l'écran
        screen.fill((30, 30, 30))
        
        # Afficher les noms de races
        left_race = RaceManager.get_kingdom_race(Kingdom.LEFT)
        right_race = RaceManager.get_kingdom_race(Kingdom.RIGHT)
        
        if left_race:
            left_info = RaceManager.get_race_info(left_race)
            left_name = left_info.get("name", "Inconnu")
            left_color = tuple(left_info.get("color", [255, 255, 255]))
            left_text = font.render(left_name, True, left_color)
            screen.blit(left_text, (50, 50))
        
        if right_race:
            right_info = RaceManager.get_race_info(right_race)
            right_name = right_info.get("name", "Inconnu")
            right_color = tuple(right_info.get("color", [255, 255, 255]))
            right_text = font.render(right_name, True, right_color)
            screen.blit(right_text, (550, 50))
        
        # Dessiner les unités
        for unit in units_left + units_right:
            pos_int = (int(unit.pos.x), int(unit.pos.y))
            # Corps
            pygame.draw.circle(screen, unit.color, pos_int, unit.radius)
            # Contour
            pygame.draw.circle(screen, WHITE, pos_int, unit.radius, 2)
            # HP
            hp_text = small_font.render(str(unit.hp), True, WHITE)
            hp_rect = hp_text.get_rect(center=pos_int)
            screen.blit(hp_text, hp_rect)
            # Type d'unité
            type_text = small_font.render(unit.unit_type, True, WHITE)
            screen.blit(type_text, (pos_int[0] - 30, pos_int[1] + 25))
        
        # Instructions
        instructions = [
            "Z: Changer race gauche",
            "C: Changer race droite",
            "ESC: Quitter"
        ]
        y_offset = 450
        for instruction in instructions:
            text = small_font.render(instruction, True, (200, 200, 200))
            screen.blit(text, (300, y_offset))
            y_offset += 30
        
        pygame.display.flip()
        clock.tick(30)
    
    pygame.quit()

if __name__ == "__main__":
    test_visual_display()
