"""
Moteur de jeu racial avec contrôles étendus pour les races et stances
"""
import pygame
from typing import List, Optional
from core.enums import Kingdom, RaceType, RacialFormationType
from core.projectile import Projectile, FireProjectile
from core.arena import Arena
from core.builder_racial import RacialUnitBuilder
from core.race_manager import RaceManager
from core.display import Display
from core.enums import BattleState
from core.countdown_manager import CountdownManager
from config.settings import *

class RacialGameEngine:
    """Moteur principal du jeu avec système racial complet"""
    
    def __init__(self):
        pygame.init()
        
        # Configuration de base
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Auto Battler Racial - Combat Épique")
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
        
        # Timer de bataille pour mesurer la durée
        self.battle_timer = 0
        self.battle_start_time = 0
        self.battle_duration = 0
        
        # Afficher l'état du système au démarrage
        RacialUnitBuilder.get_system_status()
        
        # Initialiser la première bataille
        self.setup_battle()
    
    def setup_battle(self):
        """Initialise une nouvelle bataille avec décompte"""
        self.units.clear()
        self.projectiles.clear()
        
        # Nettoyer les animations
        from core.attack_animation import attack_animation_manager
        attack_animation_manager.clear()
        
        # Créer les armées avec le système racial
        left_army = RacialUnitBuilder.create_army(Kingdom.LEFT, self.arena.get_bounds())
        right_army = RacialUnitBuilder.create_army(Kingdom.RIGHT, self.arena.get_bounds())
        
        self.units.extend(left_army)
        self.units.extend(right_army)
        
        # Réinitialiser l'état
        self.battle_ended = False
        self.winner = None
        self.end_timer = 0
        self.battle_timer = 0  # Reset du timer
        
        # Démarrer le décompte
        self.battle_state = BattleState.COUNTDOWN
        self.countdown_manager.start_countdown()
    
    def _draw_kingdom_titles(self, surface: pygame.Surface):
        """Dessine les noms des royaumes avec leurs races"""
        for kingdom in Kingdom:
            race_type = RaceManager.get_kingdom_race(kingdom)
            
            if race_type:
                race_info = RaceManager.get_race_info(race_type)
                if race_info:
                    race_name = race_info.get("name", f"Race {race_type.value}")
                    race_color_data = race_info.get("color", [255, 255, 255])
                    # Convertir en tuple si c'est une liste
                    race_color = tuple(race_color_data) if isinstance(race_color_data, list) else race_color_data
                else:
                    # Si race_info est None, utiliser les valeurs par défaut du type
                    race_name = f"Race {race_type.value}"
                    race_color = WHITE
            else:
                race_name = "Royaume Sans Race"
                race_color = WHITE
            
            # S'assurer que la couleur est bien un tuple RGB valide
            if not isinstance(race_color, tuple) or len(race_color) != 3:
                race_color = WHITE
            
            title_text = self.display.title_font.render(race_name, True, race_color)
            
            if kingdom == Kingdom.LEFT:
                surface.blit(title_text, (self.arena.x, self.arena.y - 60))
            else:
                surface.blit(title_text, (self.arena.x + self.arena.arena_width - title_text.get_width(), self.arena.y - 60))
    
    def _draw_battle_info(self, surface: pygame.Surface):
        """Dessine les informations de bataille complètes"""
        left_alive = sum(1 for u in self.units if u.is_alive and u.kingdom == Kingdom.LEFT)
        right_alive = sum(1 for u in self.units if u.is_alive and u.kingdom == Kingdom.RIGHT)
        
        # Score
        score_text = self.display.small_font.render(f"{left_alive} vs {right_alive}", True, WHITE)
        score_x = self.arena.x + self.arena.arena_width // 2 - score_text.get_width() // 2
        surface.blit(score_text, (score_x, self.arena.y - 40))
        
        # Stances des royaumes
        left_stance = RacialUnitBuilder.get_kingdom_stance(Kingdom.LEFT)
        right_stance = RacialUnitBuilder.get_kingdom_stance(Kingdom.RIGHT)
        
        stance_text = pygame.font.Font(None, 18).render(
            f"{left_stance.value} vs {right_stance.value}", True, (180, 180, 180)
        )
        stance_x = self.arena.x + self.arena.arena_width // 2 - stance_text.get_width() // 2
        surface.blit(stance_text, (stance_x, self.arena.y - 20))
        
        # Formations utilisées
        left_race = RaceManager.get_kingdom_race(Kingdom.LEFT)
        right_race = RaceManager.get_kingdom_race(Kingdom.RIGHT)
        
        if left_race and right_race:
            left_info = RaceManager.get_stance_info(left_race, left_stance)
            right_info = RaceManager.get_stance_info(right_race, right_stance)
            
            formations_text = pygame.font.Font(None, 16).render(
                f"{left_info['formation']} vs {right_info['formation']}", True, (150, 150, 150)
            )
            formations_x = self.arena.x + self.arena.arena_width // 2 - formations_text.get_width() // 2
            surface.blit(formations_text, (formations_x, self.arena.y - 5))
    
    def handle_events(self) -> bool:
        """Gère les événements avec contrôles raciaux étendus"""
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
                
                # *** CONTRÔLES STANCES ***
                elif event.key == pygame.K_q:  # Stance gauche
                    RacialUnitBuilder.cycle_kingdom_stance(Kingdom.LEFT)
                    self.setup_battle()
                elif event.key == pygame.K_e:  # Stance droite
                    RacialUnitBuilder.cycle_kingdom_stance(Kingdom.RIGHT)
                    self.setup_battle()
                
                # *** CONTRÔLES RACES ***
                elif event.key == pygame.K_z:  # Race gauche
                    RaceManager.cycle_kingdom_race(Kingdom.LEFT)
                    self.setup_battle()
                elif event.key == pygame.K_c:  # Race droite
                    RaceManager.cycle_kingdom_race(Kingdom.RIGHT)
                    self.setup_battle()
                
                # *** CONTRÔLES STANCES SPÉCIFIQUES ***
                elif event.key == pygame.K_1:  # Tous en Agressif
                    for kingdom in Kingdom:
                        RacialUnitBuilder.set_kingdom_stance(kingdom, RacialFormationType.AGGRESSIVE)
                    self.setup_battle()
                elif event.key == pygame.K_2:  # Tous en Défensif
                    for kingdom in Kingdom:
                        RacialUnitBuilder.set_kingdom_stance(kingdom, RacialFormationType.DEFENSIVE)
                    self.setup_battle()
                elif event.key == pygame.K_3:  # Tous en Équilibré
                    for kingdom in Kingdom:
                        RacialUnitBuilder.set_kingdom_stance(kingdom, RacialFormationType.BALANCED)
                    self.setup_battle()
                
                # *** CONTRÔLES DEBUG ***
                elif event.key == pygame.K_s:
                    # Afficher status du système
                    RacialUnitBuilder.get_system_status()
                elif event.key == pygame.K_p:
                    # Aperçu de bataille
                    RacialUnitBuilder.get_battle_preview()
                
        return True
    
    def update(self):
        """Met à jour la logique selon l'état de la bataille"""
        # Gestion selon l'état
        if self.battle_state == BattleState.COUNTDOWN:
            # *** PENDANT LE DÉCOMPTE : RIEN NE BOUGE ***
            if not self.countdown_manager.update():
                # Décompte terminé, commencer le combat
                self.battle_state = BattleState.FIGHTING
            # Pas de mise à jour des unités/projectiles pendant le décompte
            return
        
        elif self.battle_state == BattleState.FIGHTING:
            # Logique de combat normale
            self._update_combat()
            
            # Mise à jour du timer de bataille
            self.battle_timer += 1
        
        elif self.battle_state == BattleState.ENDED:
            # Gestion de fin de combat
            self.end_timer += 1
            if self.end_timer > 180:  # 3 secondes d'attente
                self.setup_battle()  # Nouveau combat avec décompte
    
    def _update_combat(self):
        """Logique de combat (identique au système précédent)"""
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
                    
                    # Vérifier si c'est un projectile perçant
                    is_piercing = hasattr(projectile, 'piercing') and projectile.piercing
                    is_ballista = hasattr(projectile, 'area_radius')
                    
                    if is_piercing and hasattr(projectile, 'targets_hit'):
                        # Projectile perçant (arbalète) - peut toucher plusieurs unités
                        if unit not in projectile.targets_hit:
                            unit.take_damage(projectile.damage)
                            projectile.targets_hit.append(unit)
                            
                            # Supprimer si trop de cibles touchées
                            if len(projectile.targets_hit) >= 3:
                                self.projectiles.remove(projectile)
                                break
                    
                    elif is_ballista:
                        # Projectile de baliste - dégâts d'aire
                        self._handle_ballista_impact(projectile, unit)
                        self.projectiles.remove(projectile)
                        break
                    
                    else:
                        # Projectile normal
                        unit.take_damage(projectile.damage)
                        self.projectiles.remove(projectile)
                        break
                

                if isinstance(projectile, FireProjectile):
                    if (unit.kingdom != projectile.team and
                        (unit.pos - projectile.pos).length() < (unit.radius + 4)):
                        
                        # Appliquer les dégâts
                        unit.take_damage(projectile.damage)
                        
                        # Appliquer la brûlure
                        if hasattr(projectile, 'burn_effect'):
                            self._apply_projectile_burn(unit, projectile.burn_effect, projectile)
                        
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
            
            # Calculer et afficher la durée de la bataille
            self.battle_duration = self.battle_timer / 60.0  # Convertir en secondes
            print(f"🏆 Bataille terminée ! Durée: {self.battle_duration:.1f}s")
            
            # Suppression immédiate des survivants
            survivors = right_alive if self.winner == Kingdom.RIGHT else left_alive
            for unit in survivors:
                unit.is_alive = False
    
    def _handle_ballista_impact(self, projectile, impact_unit):
        """Gère l'impact d'un projectile de baliste avec dégâts d'aire"""
        # Dégâts directs sur la cible principale
        impact_unit.take_damage(projectile.damage)
        
        # Dégâts d'aire sur les unités proches
        area_radius = getattr(projectile, 'area_radius', 25)
        area_damage = int(projectile.damage * 0.6)  # 60% des dégâts principaux
        
        for unit in self.units:
            if (unit.is_alive and unit != impact_unit and
                unit.kingdom != projectile.team and
                (unit.pos - projectile.pos).length() <= area_radius):
                unit.take_damage(area_damage)
    
    def draw(self):
        """Dessine le jeu selon l'état SANS clignotement"""
        
        if self.battle_state == BattleState.COUNTDOWN:
            # *** PENDANT LE DÉCOMPTE : AFFICHAGE DYNAMIQUE AUSSI ***
            # Fond
            self.screen.fill(BLACK)
            
            # Arène
            self.arena.draw(self.screen)
            
            # Afficher les titres avec les bonnes races
            self._draw_kingdom_titles(self.screen)
            
            # Score et informations tactiques
            self._draw_battle_info(self.screen)
            
            # Unités (immobiles pendant le décompte)
            for unit in self.units:
                unit.draw(self.screen, self.display.hp_font)
            
            # Décompte cinématique par-dessus
            self.countdown_manager.draw(self.screen)
        
        else:
            # *** PENDANT LE COMBAT : AFFICHAGE NORMAL DYNAMIQUE ***
            # Fond
            self.screen.fill(BLACK)
            
            # Arène
            self.arena.draw(self.screen)
            from races.magma_tribe.units.magma_chaman import MagmaShaman
            MagmaShaman.draw_lava_zones(self.screen)
            
            # Toujours afficher les titres des royaumes avec les bonnes races
            self._draw_kingdom_titles(self.screen)
            
            # Score et informations tactiques
            self._draw_battle_info(self.screen)
            
            # Unités et projectiles
            for unit in self.units:
                unit.draw(self.screen, self.display.hp_font)
            
            for projectile in self.projectiles:
                projectile.draw(self.screen)
            
            # Dessiner les animations d'attaque
            if self.battle_state == BattleState.FIGHTING:
                from core.attack_animation import attack_animation_manager
                attack_animation_manager.draw(self.screen)
            
            # Message de fin si nécessaire
            if self.battle_state == BattleState.ENDED and self.winner:
                self.display.draw_winner_message(self.winner)
        
        # Afficher les contrôles disponibles
        self._draw_controls()
        
        pygame.display.flip()
    
    def _draw_controls(self):
        """Affiche les contrôles raciaux disponibles"""
        controls = [
            "R: Restart | SPACE: Skip | Q/E: Change Stance L/R | Z/C: Change Race L/R",
            "1: All Aggressive | 2: All Defensive | 3: All Balanced | S: Status | P: Preview"
        ]
        
        font = pygame.font.Font(None, 16)
        y_offset = 5
        
        for control_text in controls:
            text_surface = font.render(control_text, True, (130, 130, 130))
            self.screen.blit(text_surface, (5, y_offset))
            y_offset += 18
    
    def run(self):
        """Boucle principale du jeu"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()

    def _apply_projectile_burn(self, target, burn_config, source_projectile):
        """Applique une brûlure depuis un projectile"""
        from races.magma_tribe.units.magma_warrior import BurnEffect
        
        if not hasattr(target, 'burn_effects'):
            target.burn_effects = []
            target.burn_flash = 0
        
        # Créer un objet factice pour la source
        class ProjectileSource:
            def __init__(self):
                self.kingdom = source_projectile.team
        
        new_burn = BurnEffect(
            burn_config['damage'],
            burn_config['interval'],
            burn_config['duration'],
            ProjectileSource()
        )
        target.burn_effects.append(new_burn)