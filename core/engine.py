import pygame
from typing import List, Optional
from core.enums import Kingdom
from core.projectile import Projectile
from core.arena import Arena
from core.builder import UnitBuilder
from core.display import Display
from core.enums import BattleState
from core.countdown_manager import CountdownManager
from config.settings import *

class GameEngine:
    """Moteur principal du jeu avec décompte sans clignotement"""
    
    def __init__(self):
        pygame.init()
        
        # Configuration de base
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Auto Battler - Combat de Royaumes")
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
        
        # Initialiser la première bataille
        self.setup_battle()
    
    def setup_battle(self):
        """Initialise une nouvelle bataille avec décompte"""
        self.units.clear()
        self.projectiles.clear()
        
        # Nettoyer les animations
        from core.attack_animation import attack_animation_manager
        attack_animation_manager.clear()
        
        # Créer les armées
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
        
        # Score initial
        self._draw_score(surface)
        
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
    
    def _draw_score(self, surface: pygame.Surface):
        """Dessine le score actuel"""
        left_alive = sum(1 for u in self.units if u.is_alive and u.kingdom == Kingdom.LEFT)
        right_alive = sum(1 for u in self.units if u.is_alive and u.kingdom == Kingdom.RIGHT)
        
        score_text = self.display.small_font.render(f"{left_alive} vs {right_alive}", True, WHITE)
        score_x = self.arena.x + self.arena.arena_width // 2 - score_text.get_width() // 2
        surface.blit(score_text, (score_x, self.arena.y - 30))
    
    def handle_events(self) -> bool:
        """Gère les événements avec possibilité de skip le décompte"""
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
        """Logique de combat (ancien contenu de update)"""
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
        
        pygame.display.flip()
    
    def run(self):
        """Boucle principale du jeu"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()