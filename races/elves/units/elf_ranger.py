"""
Ranger Elfe - Assassin agile spécialisé dans les tactiques de guérilla
"""
import random
import pygame
from typing import List, Optional
from core.unit_base import Unit, attack_animation_manager
from core.utils import Vector2, angle_in_cone
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit


@register_unit(UnitType.ELF_RANGER)
class ElfRanger(Unit):
    """
    RANGER ELFE - Assassin tactique et agile
    
    RÔLE: Assassin mobile, reconnaissance et élimination précise
    FORCES: Vitesse extrême, furtivité, critiques dévastateurs
    FAIBLESSES: Fragile, dépendant du positionnement
    
    SPÉCIALITÉS ELFES:
    - Camouflage temporaire (invisibilité partielle)
    - Tir en mouvement sans pénalité
    - Esquive améliorée selon la vitesse
    - Marquage de cibles pour l'équipe
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        
        # Système de furtivité elfe
        self.camouflage_duration = 0
        self.camouflage_cooldown = 0
        self.camouflage_cooldown_max = 480  # 8 secondes
        
        # Système de marquage
        self.marked_targets = []
        self.mark_duration = 300  # 5 secondes
        
        # Esquive basée sur vitesse
        self.dodge_chance_base = 0.15
        self.last_dodge = 0
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible tactiquement selon la situation"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # Priorité 1: Cibles marquées
        marked_enemies = [e for e in enemies if e in self.marked_targets]
        if marked_enemies:
            return min(marked_enemies, key=lambda e: (self.pos - e.pos).length())
        
        # Priorité 2: Supports isolés
        isolated_supports = []
        for enemy in enemies:
            if enemy.unit_type in [UnitType.ELF_HEALER, UnitType.HEALER, UnitType.ARCHER]:
                # Vérifier si isolé (pas d'alliés proches)
                allies_nearby = [u for u in all_units 
                               if (u.kingdom == enemy.kingdom and u.is_alive and u != enemy and
                                   (u.pos - enemy.pos).length() < 80)]
                if len(allies_nearby) <= 1:
                    isolated_supports.append(enemy)
        
        if isolated_supports:
            return min(isolated_supports, key=lambda e: e.hp)
        
        # Priorité 3: Unité la plus faible accessible
        accessible_enemies = [e for e in enemies if (self.pos - e.pos).length() < 150]
        if accessible_enemies:
            return min(accessible_enemies, key=lambda e: (e.hp, (self.pos - e.pos).length()))
        
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement tactique mobile"""
        if self.movement_cooldown == 0:
            # Camouflage si en danger
            if (self.camouflage_duration == 0 and self.camouflage_cooldown == 0 and
                self.hp < self.max_hp * 0.6):
                self._activate_camouflage()
            
            # Mouvement tactique
            if target_distance > self.attack_range * 1.2:
                # Approche furtive
                self._stealth_approach()
            elif target_distance < self.attack_range * 0.4:
                # Retraite tactique
                self._tactical_retreat()
            else:
                # Repositionnement latéral
                self._lateral_movement()
    
    def _activate_camouflage(self):
        """Active le camouflage temporaire"""
        self.camouflage_duration = 90  # 1.5 secondes
        self.camouflage_cooldown = self.camouflage_cooldown_max
    
    def _stealth_approach(self):
        """Approche furtive vers la cible"""
        # Approche indirecte pour éviter la détection
        direction = (self.target.pos - self.pos).normalized()
        
        # Ajout d'angle d'approche
        stealth_angle = random.uniform(-0.5, 0.5)
        approach_dir = Vector2(
            direction.x + stealth_angle * direction.y,
            direction.y - stealth_angle * direction.x
        ).normalized()
        
        speed_modifier = 1.3 if self.camouflage_duration > 0 else 1.0
        self.velocity = approach_dir * (self.dash_speed * speed_modifier)
        self.facing = direction
        
        self.movement_cooldown = max(8, int(self.movement_cooldown_max * 0.4))
    
    def _tactical_retreat(self):
        """Retraite tactique intelligente"""
        # Chercher cover vers des alliés
        allies = [u for u in getattr(self, 'all_units', []) 
                 if u.kingdom == self.kingdom and u.is_alive and u != self]
        
        if allies:
            nearest_ally = min(allies, key=lambda a: (self.pos - a.pos).length())
            retreat_direction = (nearest_ally.pos - self.pos).normalized()
        else:
            retreat_direction = (self.pos - self.target.pos).normalized()
        
        # Ajout de mouvement latéral
        lateral = Vector2(-retreat_direction.y, retreat_direction.x) * random.uniform(-0.3, 0.3)
        final_direction = (retreat_direction + lateral).normalized()
        
        self.velocity = final_direction * (self.dash_speed * 1.2)
        self.movement_cooldown = int(self.movement_cooldown_max * 0.6)
    
    def _lateral_movement(self):
        """Mouvement latéral pour positionnement optimal"""
        if random.random() < 0.4:  # 40% chance
            lateral_direction = Vector2(-self.facing.y, self.facing.x)
            if random.random() < 0.5:
                lateral_direction = lateral_direction * -1
            
            self.velocity = lateral_direction * (self.dash_speed * 0.8)
            self.movement_cooldown = 20
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer en mouvement sans pénalité"""
        # Rangers elfes peuvent tirer en mouvement
        to_target = target.pos - self.pos
        if self.velocity.length() < 3:  # Stationnaire ou mouvement lent
            return True
        
        # En mouvement: angle plus restrictif mais possible
        return angle_in_cone(self.velocity, to_target, 100)
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Attaque précise avec marquage et critiques"""
        # Animation d'attaque ranger
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "precise"
        )
        
        damage = self.damage
        
        # Bonus contre cibles marquées
        if target in self.marked_targets:
            damage = int(damage * 1.4)
        
        # Bonus furtivité
        if self.camouflage_duration > 0:
            damage = int(damage * 1.5)
        
        # Critiques très fréquents (précision elfique)
        crit_chance = 0.30
        if self.velocity.length() < 1:  # Bonus si stationnaire
            crit_chance = 0.45
        
        if random.random() < crit_chance:
            damage = int(damage * 2.2)
        
        # Marquer la cible
        if target not in self.marked_targets:
            self.marked_targets.append(target)
        
        target.take_damage(damage)
        self.attack_cooldown = self.attack_cooldown_max
    
    def take_damage(self, damage: int):
        """Esquive basée sur la vitesse"""
        # Calcul esquive
        speed_factor = min(1.0, self.velocity.length() / self.dash_speed)
        dodge_chance = self.dodge_chance_base + (speed_factor * 0.25)  # 15% à 40%
        
        if random.random() < dodge_chance:
            # Esquive réussie
            damage = int(damage * 0.3)  # Dégâts réduits
            self.last_dodge = 30  # Flash d'esquive
        
        super().take_damage(damage)
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Override pour les systèmes elfiques"""
        self.all_units = all_units  # Pour tactical_retreat
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Gestion camouflage
        if self.camouflage_duration > 0:
            self.camouflage_duration -= 1
        
        if self.camouflage_cooldown > 0:
            self.camouflage_cooldown -= 1
        
        # Nettoyage marquages expirés
        self.marked_targets = [t for t in self.marked_targets if t.is_alive]
        
        # Flash d'esquive
        if self.last_dodge > 0:
            self.last_dodge -= 1
        
        return result
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels du ranger avec effets"""
        from config.settings import WHITE
        
        # Arc elfique
        bow_end_x = int(self.pos.x + self.facing.x * (self.radius + 8))
        bow_end_y = int(self.pos.y + self.facing.y * (self.radius + 8))
        
        # Arc courbé
        bow_side_x = int(self.pos.x + self.facing.y * 4)
        bow_side_y = int(self.pos.y - self.facing.x * 4)
        bow_side2_x = int(self.pos.x - self.facing.y * 4)
        bow_side2_y = int(self.pos.y + self.facing.x * 4)
        
        pygame.draw.line(screen, (139, 69, 19), (bow_side_x, bow_side_y), (bow_end_x, bow_end_y), 2)
        pygame.draw.line(screen, (139, 69, 19), (bow_side2_x, bow_side2_y), (bow_end_x, bow_end_y), 2)
        pygame.draw.line(screen, (200, 200, 200), (bow_side_x, bow_side_y), (bow_side2_x, bow_side2_y), 1)
        
        # Effet de camouflage
        if self.camouflage_duration > 0:
            # Silhouette translucide
            alpha = max(50, 255 - self.camouflage_duration * 2)
            stealth_surface = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(stealth_surface, (100, 150, 255, alpha), 
                             (self.radius, self.radius), self.radius, 3)
            screen.blit(stealth_surface, (pos_int[0] - self.radius, pos_int[1] - self.radius))
        
        # Flash d'esquive
        if self.last_dodge > 0:
            dodge_color = (255, 255, 150, 150)
            dodge_surface = pygame.Surface((self.radius * 3, self.radius * 3), pygame.SRCALPHA)
            pygame.draw.circle(dodge_surface, dodge_color, 
                             (self.radius * 1.5, self.radius * 1.5), self.radius + 5)
            screen.blit(dodge_surface, (pos_int[0] - self.radius * 1.5, pos_int[1] - self.radius * 1.5))
        
        # Indicateur cibles marquées
        if (self.marked_targets and hasattr(self, 'target') and self.target and 
            self.target in self.marked_targets):
            # Ligne vers la cible marquée
            target_pos = (int(self.target.pos.x), int(self.target.pos.y))
            pygame.draw.line(screen, (255, 200, 0), pos_int, target_pos, 1)
