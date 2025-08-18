"""
Baliste Naine - Unité d'artillerie immobile ultra-puissante
"""
import random
import pygame
from typing import List, Optional
from core.unit_base import Unit, attack_animation_manager
from core.utils import Vector2, angle_in_cone, get_unit_stats
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit
from core.projectile import Projectile


@register_unit(UnitType.DWARF_BALLISTA)
class DwarfBallista(Unit):
    """
    BALISTE NAINE - Artillerie lourde immobile
    
    RÔLE: Artillerie de siège, destruction à longue portée
    FORCES: Dégâts ÉNORMES, portée massive, HP de forteresse
    FAIBLESSES: IMMOBILE, cooldown gigantesque, vulnérable au corps-à-corps
    
    SPÉCIALITÉS NAINES:
    - Complètement immobile (dash_speed = 0)
    - Tirs dévastateurs perçant plusieurs ennemis
    - Super longue portée
    - Dégâts d'aire sur impact
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        stats = get_unit_stats("DWARF_BALLISTA", kingdom.value)
        
        # Caractéristiques de siège
        self.is_immobile = True
        self.dash_speed = 0  # Complètement immobile
        self.movement_cooldown_max = 999  # Ne peut jamais bouger
        
        # Système d'artillerie
        self.siege_range = self.attack_range  # Très longue portée
        self.piercing_damage = True  # Traverse plusieurs ennemis
        self.area_damage_radius = 25  # Dégâts d'aire
        
        # Mécanisme de rechargement
        self.loaded = True
        self.reload_progress = 0
        self.max_reload_time = self.attack_cooldown_max
        
        # Ciblage prioritaire
        self.preferred_targets = [UnitType.ELF_HEALER, UnitType.HEALER, UnitType.ORC_WARLORD]
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Ciblage d'artillerie - priorité aux cibles de valeur"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # Priorité 1: Cibles prioritaires à portée
        priority_targets = []
        for enemy in enemies:
            if (enemy.unit_type in self.preferred_targets and 
                (self.pos - enemy.pos).length() <= self.siege_range):
                priority_targets.append(enemy)
        
        if priority_targets:
            return min(priority_targets, key=lambda e: e.hp)  # Le plus faible en priorité
        
        # Priorité 2: Groupes d'ennemis (pour dégâts d'aire)
        best_target = None
        best_group_size = 0
        
        for enemy in enemies:
            if (self.pos - enemy.pos).length() <= self.siege_range:
                # Compter ennemis dans la zone d'impact
                nearby_enemies = [e for e in enemies 
                                if (e.pos - enemy.pos).length() <= self.area_damage_radius]
                
                if len(nearby_enemies) > best_group_size:
                    best_group_size = len(nearby_enemies)
                    best_target = enemy
        
        if best_target:
            return best_target
        
        # Priorité 3: N'importe quel ennemi à portée
        enemies_in_range = [e for e in enemies if (self.pos - e.pos).length() <= self.siege_range]
        if enemies_in_range:
            return min(enemies_in_range, key=lambda e: (self.pos - e.pos).length())
        
        return None  # Aucune cible à portée
    
    def update_behavior(self, target_distance: float):
        """Comportement d'artillerie - rotation mais pas de mouvement"""
        # Les balistes ne bougent JAMAIS
        self.velocity = Vector2(0, 0)
        
        # Rotation vers la cible seulement
        if self.target:
            direction = (self.target.pos - self.pos).normalized()
            self.facing = direction
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer si chargée et dans l'arc de tir"""
        if not self.loaded:
            return False
        
        # Arc de tir large pour artillerie
        to_target = target.pos - self.pos
        if self.velocity.length() < 0.1:  # Stationnaire
            return True
        
        return angle_in_cone(self.facing, to_target, 45)  # Arc de 45°
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Tir d'artillerie dévastateur"""
        if not self.loaded:
            return
        
        # Animation d'artillerie massive
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.siege_range, self.kingdom, "dwarf_artillery"
        )
        
        # Projectile de baliste spécial
        ballista_bolt = BallistaBolt(
            self.pos, target.pos, self.damage,
            (139, 69, 19), self.kingdom, self.area_damage_radius
        )
        projectiles.append(ballista_bolt)
        
        # Décharger et commencer rechargement
        self.loaded = False
        self.reload_progress = 0
        self.attack_cooldown = self.attack_cooldown_max
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Override pour le système de rechargement"""
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Système de rechargement
        if not self.loaded:
            self.reload_progress += 1
            if self.reload_progress >= self.max_reload_time:
                self.loaded = True
                self.reload_progress = 0
        
        return result
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels de la baliste naine (sans armes)"""
        from config.settings import WHITE, GRAY
        
        # D'abord afficher l'arme (appel à la méthode parent)
        super().draw_specific_elements(screen, pos_int)
        
        # Puis ajouter les effets visuels spécifiques
        base_radius = self.radius + 5
        pygame.draw.circle(screen, (80, 60, 40), pos_int, base_radius, 5)
        
        # Indicateur de chargement
        if not self.loaded:
            # Barre de rechargement
            reload_ratio = self.reload_progress / self.max_reload_time
            bar_width = self.radius * 2
            bar_height = 4
            bar_x = pos_int[0] - bar_width // 2
            bar_y = pos_int[1] + self.radius + 25
            
            # Fond barre
            pygame.draw.rect(screen, (60, 40, 20), (bar_x, bar_y, bar_width, bar_height))
            
            # Progression rechargement
            if reload_ratio > 0:
                reload_color = (200, 100, 50) if reload_ratio < 0.8 else (50, 200, 50)
                pygame.draw.rect(screen, reload_color, 
                               (bar_x, bar_y, int(bar_width * reload_ratio), bar_height))
        else:
            # Indicateur "PRÊT"
            ready_text = pygame.font.Font(None, 16).render("READY", True, (50, 200, 50))
            text_x = pos_int[0] - ready_text.get_width() // 2
            text_y = pos_int[1] + self.radius + 25
            screen.blit(ready_text, (text_x, text_y))
        
        # Portée d'artillerie (si ciblage)
        if hasattr(self, 'target') and self.target and self.loaded:
            target_distance = (self.pos - self.target.pos).length()
            if target_distance <= self.siege_range:
                # Ligne de visée
                target_pos = (int(self.target.pos.x), int(self.target.pos.y))
                pygame.draw.line(screen, (200, 100, 50), pos_int, target_pos, 1)


class BallistaBolt(Projectile):
    """Projectile spécial de baliste avec dégâts d'aire"""
    
    def __init__(self, start_pos: Vector2, target_pos: Vector2, damage: int, 
                 color: tuple, shooter_team: Kingdom, area_radius: int):
        super().__init__(start_pos, target_pos, damage, color, shooter_team)
        self.velocity = (target_pos - start_pos).normalized() * 8  # Plus lent mais lourd
        self.area_radius = area_radius
        self.piercing = True  # Traverse les ennemis
        self.lifetime = 120  # Plus longue durée
    
    def draw(self, screen):
        """Dessine le carreau de baliste"""
        from config.settings import WHITE
        
        head = (int(self.pos.x), int(self.pos.y))
        tail = (int(self.pos.x - self.velocity.x * 1.5), int(self.pos.y - self.velocity.y * 1.5))
        
        # Carreau massif
        thickness = max(2, 6 - self.age // 15)
        pygame.draw.line(screen, self.color, tail, head, thickness)
        pygame.draw.circle(screen, WHITE, head, 4)
        
        # Effet de zone au bout
        if self.age % 8 == 0:
            area_color = (255, 200, 100, 100)
            area_surface = pygame.Surface((self.area_radius * 2, self.area_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(area_surface, area_color, 
                             (self.area_radius, self.area_radius), self.area_radius // 2)
            screen.blit(area_surface, (head[0] - self.area_radius, head[1] - self.area_radius))
