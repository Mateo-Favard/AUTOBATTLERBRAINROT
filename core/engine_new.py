"""
Moteur de jeu refactorisé utilisant le système modulaire
"""
import pygame
from typing import List, Optional
from core.enums import Kingdom
from core.projectile import Projectile
from core.arena import Arena
from core.builder_new import UnitBuilder  # Nouveau builder modulaire
from core.display import Display
from core.enums import BattleState, FormationType
from core.countdown_manager import CountdownManager
from config.settings import *

class GameEngine:
    """Moteur principal du jeu avec système modulaire"""
    
    def __init__(self):
        pygame.init()
        
        # Configuration de base
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Auto Battler Modulaire - Combat de Royaumes")
        self.clock = pygame.time.Clock()
        
        # Gestionnaire de décompte
        self.countdown_manager = CountdownManager(WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # État de la bataille
        self.battle_state = BattleState.COUNTDOWN
        
        # Composants
        self.arena = Arena(WINDOW_WIDTH, WINDOW_HEIGHT, ARENA_WIDTH, ARENA_HEIGHT)
        self.display = Display(self.screen, self.arena)
        
        # État du jeu
        self.units: List = []
        self.projectiles: List[Projectile] = []
        self.battle_ended = False
        self.winner: Optional[Kingdom] = None
        self.end_timer = 0
        
        # *** SURFACE FIGÉE POUR LE DÉCOMPTE ***
        self.frozen_background = None
        
        # Afficher l'état du système au démarrage
        UnitBuilder.get_system_status()
        
        # Initialiser la première bataille
        self.setup_battle()
    
    def setup_battle(self):
        """Initialise une nouvelle bataille avec décompte"""
        self.units.clear()
        self.projectiles.clear()
        
        # Nettoyer les animations
        from core.attack_animation import attack_animation_manager
        attack_animation_manager.clear()
        
        # Créer les armées avec le nouveau système modulaire
        left_army = UnitBuilder.create_army(Kingdom.LEFT, self.arena.get_bounds())
        right_army = UnitBuilder.create_army(Kingdom.RIGHT, self.arena.get_bounds())
        
        self.units.extend(left_army)
        self.units.extend(right_army)
        
        # Réinitialiser l'état
        self.battle_ended = False
        self.winner = None
        self.end_timer = 0
        
        # *** CRÉER UNE CAPTURE DE L'ÉTAT INITIAL ***
        self._create_frozen_background()
        
        # Démarrer le décompte
        self.battle_state = BattleState.COUNTDOWN
        self.countdown_manager.start_countdown()
    
    def _create_frozen_background(self):
        """Crée une capture figée de l'état initial pour le décompte"""
        # Créer une surface de la taille de l'écran
        self.frozen_background = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        
        # Dessiner l'état initial du jeu sur cette surface
        self._draw_game_state(self.frozen_background)
    
    def _draw_game_state(self, surface: pygame.Surface):
        """Dessine l'état du jeu sur une surface donnée"""
        # Fond
        surface.fill(BLACK)
        
        # Arène
        self.arena.draw(surface)
        
        # Titres des royaumes
        self._draw_kingdom_titles(surface)
        
        # Score initial + formation
        self._draw_score_and_formation(surface)
        
        # Unités (sans animations)
        for unit in self.units:
            unit.draw(surface, self.display.hp_font)
    
    def _draw_kingdom_titles(self, surface: pygame.Surface):
        """Dessine les noms des royaumes"""
        from core.utils import load_stats
        kingdom_data = load_stats()["kingdoms"]
        
        left_data = kingdom_data["LEFT"]
        right_data = kingdom_data["RIGHT"]
        
        left_text = self.display.title_font.render(left_data["name"], True, tuple(left_data["color"]))
        right_text = self.display.title_font.render(right_data["name"], True, tuple(right_data["color"]))
        
        surface.blit(left_text, (self.arena.x, self.arena.y - 40))
        surface.blit(right_text, (self.arena.x + self.arena.arena_width - right_text.get_width(), self.arena.y - 40))
    
    def _draw_score_and_formation(self, surface: pygame.Surface):
        """Dessine le score actuel et la formation utilisée"""
        left_alive = sum(1 for u in self.units if u.is_alive and u.kingdom == Kingdom.LEFT)
        right_alive = sum(1 for u in self.units if u.is_alive and u.kingdom == Kingdom.RIGHT)
        
        # Score
        score_text = self.display.small_font.render(f"{left_alive} vs {right_alive}", True, WHITE)
        score_x = self.arena.x + self.arena.arena_width // 2 - score_text.get_width() // 2
        surface.blit(score_text, (score_x, self.arena.y - 30))
        
        # Formation actuelle
        formation_name = UnitBuilder.get_current_formation_name()
        formation_text = pygame.font.Font(None, 20).render(f"Formation: {formation_name}", True, (200, 200, 200))
        formation_x = self.arena.x + self.arena.arena_width // 2 - formation_text.get_width() // 2
        surface.blit(formation_text, (formation_x, self.arena.y - 10))
    
    def handle_events(self) -> bool:
        """Gère les événements avec contrôles étendus"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_r:
                    self.setup_battle()
                elif event.key == pygame.K_SPACE:  # Skip décompte
                    if self.battle_state == BattleState.COUNTDOWN:
                        self.countdown_manager.skip_countdown()
                        self.battle_state = BattleState.FIGHTING
                
                # *** NOUVEAUX CONTRÔLES FORMATIONS ***
                elif event.key == pygame.K_1:
                    UnitBuilder.set_formation(FormationType.LINES)
                    self.setup_battle()
                elif event.key == pygame.K_2:
                    UnitBuilder.set_formation(FormationType.GRID)
                    self.setup_battle()
                elif event.key == pygame.K_3:
                    UnitBuilder.set_formation(FormationType.TRIANGLE)
                    self.setup_battle()
                elif event.key == pygame.K_4:
                    UnitBuilder.set_formation(FormationType.WEDGE)
                    self.setup_battle()
                elif event.key == pygame.K_TAB:
                    # Cycle à travers les formations
                    formations = UnitBuilder.get_available_formations()
                    if formations:
                        current_idx = formations.index(UnitBuilder._current_formation)
                        next_formation = formations[(current_idx + 1) % len(formations)]
                        UnitBuilder.set_formation(next_formation)
                        self.setup_battle()
                elif event.key == pygame.K_s:
                    # Afficher status du système
                    UnitBuilder.get_system_status()
        return True
    
    def update(self):
        """Met à jour la logique selon l'état de la bataille"""
        # Gestion selon l'état
        if self.battle_state == BattleState.COUNTDOWN:
            # *** PENDANT LE DÉCOMPTE : RIEN NE BOUGE ***
            if not self.countdown_manager.update():
                # Décompte terminé, commencer le combat
                self.battle_state = BattleState.FIGHTING
                # Libérer la surface figée
                self.frozen_background = None
            # Pas de mise à jour des unités/projectiles pendant le décompte
            return
        
        elif self.battle_state == BattleState.FIGHTING:
            # Logique de combat normale
            self._update_combat()
        
        elif self.battle_state == BattleState.ENDED:
            # Gestion de fin de combat
            self.end_timer += 1
            if self.end_timer > 180:  # 3 secondes d'attente
                self.setup_battle()  # Nouveau combat avec décompte
    
    def _update_combat(self):
        """Logique de combat (identique à l'original)"""
        # Mise à jour des unités
        for unit in self.units[:]:
            if not unit.update(self.units, self.arena.get_bounds(), self.projectiles):
                self.units.remove(unit)
        
        # Mise à jour des animations d'attaque
        from core.attack_animation import attack_animation_manager
        attack_animation_manager.update()
        
        # Mise à jour des projectiles
        for projectile in self.projectiles[:]:
            if not projectile.update():
                self.projectiles.remove(projectile)
                continue
            
            # Vérifier collisions avec ennemis
            for unit in self.units:
                if not unit.is_alive:
                    continue
                
                # Projectiles de soin
                if hasattr(projectile, 'target_unit') and hasattr(projectile, 'heal_amount'):
                    if (projectile.target_unit.is_alive and 
                        unit == projectile.target_unit and
                        (unit.pos - projectile.pos).length() < (unit.radius + 6)):
                        
                        unit.hp = min(unit.max_hp, unit.hp + projectile.heal_amount)
                        unit.hit_flash = 8
                        self.projectiles.remove(projectile)
                        break
                
                # Projectiles d'attaque
                elif (hasattr(projectile, 'damage') and 
                      unit.kingdom != projectile.team and
                      (unit.pos - projectile.pos).length() < (unit.radius + 4)):
                    
                    unit.take_damage(projectile.damage)
                    self.projectiles.remove(projectile)
                    break
        
        # Résolution des collisions entre unités
        for i in range(len(self.units)):
            unit1 = self.units[i]
            if not unit1.is_alive:
                continue
            
            for j in range(i + 1, len(self.units)):
                unit2 = self.units[j]
                if not unit2.is_alive:
                    continue
                
                unit1.resolve_collision(unit2)
        
        # Vérification de fin de bataille
        left_alive = [u for u in self.units if u.is_alive and u.kingdom == Kingdom.LEFT]
        right_alive = [u for u in self.units if u.is_alive and u.kingdom == Kingdom.RIGHT]
        
        if not left_alive or not right_alive:
            self.winner = Kingdom.RIGHT if not left_alive else Kingdom.LEFT
            self.battle_state = BattleState.ENDED
            self.end_timer = 0
            
            # Suppression immédiate des survivants
            survivors = right_alive if self.winner == Kingdom.RIGHT else left_alive
            for unit in survivors:
                unit.is_alive = False
    
    def draw(self):
        """Dessine le jeu selon l'état SANS clignotement"""
        
        if self.battle_state == BattleState.COUNTDOWN:
            # *** PENDANT LE DÉCOMPTE : AFFICHER LA SURFACE FIGÉE ***
            if self.frozen_background:
                self.screen.blit(self.frozen_background, (0, 0))
            
            # Décompte cinématique par-dessus
            self.countdown_manager.draw(self.screen)
        
        else:
            # *** PENDANT LE COMBAT : AFFICHAGE NORMAL DYNAMIQUE ***
            # Dessiner le jeu normal
            self.display.draw_frame(
                self.units,
                self.projectiles,
                self.battle_state == BattleState.ENDED,
                self.winner
            )
            
            # Dessiner les animations d'attaque
            if self.battle_state == BattleState.FIGHTING:
                from core.attack_animation import attack_animation_manager
                attack_animation_manager.draw(self.screen)
        
        # Afficher les contrôles disponibles
        self._draw_controls()
        
        pygame.display.flip()
    
    def _draw_controls(self):
        """Affiche les contrôles disponibles"""
        controls = [
            "R: Restart | SPACE: Skip Countdown | TAB: Next Formation",
            "1-4: Select Formation | S: System Status | ESC: Quit"
        ]
        
        font = pygame.font.Font(None, 18)
        y_offset = 10
        
        for control_text in controls:
            text_surface = font.render(control_text, True, (150, 150, 150))
            self.screen.blit(text_surface, (10, y_offset))
            y_offset += 20
    
    def run(self):
        """Boucle principale du jeu"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
