"""
Arbalétrier Nain - Tireur d'élite avec tir perçant
"""
import random
import pygame
from typing import List, Optional
from core.unit_base import Unit, attack_animation_manager
from core.utils import Vector2, angle_in_cone, get_unit_stats
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit
from core.projectile import Projectile


@register_unit(UnitType.DWARF_CROSSBOWMAN)
class DwarfCrossbowman(Unit):
    """
    ARBALÉTRIER NAIN - Tireur d'élite avec tir perçant
    
    RÔLE: Support à distance, tir de précision
    FORCES: Tirs perçants, bonne portée, dégâts constants
    FAIBLESSES: Lent, vulnérable au corps-à-corps, cooldowns longs
    
    SPÉCIALITÉS NAINES:
    - Tirs perçants (traversent plusieurs ennemis)
    - Précision élevée malgré la lenteur
    - Bonus contre armures légères
    - Formation de tir préférée
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        stats = get_unit_stats("DWARF_CROSSBOWMAN", kingdom.value)
        
        # Caractéristiques naines
        self.piercing_shot = True
        self.armor_piercing = True
        
        # Système de précision
        self.accuracy = 0.9  # 90% de précision de base
        self.preferred_range = self.attack_range * 0.8  # Portée optimale
        
        # Formation de tir
        self.formation_bonus = 0  # Bonus si près d'autres arbalétriers
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Ciblage de tireur d'élite"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # Priorité 1: Cibles à portée optimale
        optimal_targets = []
        for enemy in enemies:
            distance = (self.pos - enemy.pos).length()
            if distance <= self.preferred_range:
                optimal_targets.append(enemy)
        
        if optimal_targets:
            # Priorité aux cibles fragiles (archers, healers)
            priority_types = [UnitType.ELF_RANGER, UnitType.ELF_HEALER, UnitType.ARCHER]
            priority_targets = [e for e in optimal_targets if e.unit_type in priority_types]
            
            if priority_targets:
                return min(priority_targets, key=lambda e: e.hp)
            
            # Sinon, cible la plus faible
            return min(optimal_targets, key=lambda e: e.hp)
        
        # Priorité 2: N'importe quel ennemi à portée
        enemies_in_range = [e for e in enemies if (self.pos - e.pos).length() <= self.attack_range]
        if enemies_in_range:
            return min(enemies_in_range, key=lambda e: (self.pos - e.pos).length())
        
        return None
    
    def update_behavior(self, target_distance: float):
        """Comportement de tireur - maintenir distance optimale"""
        if self.movement_cooldown == 0:
            # Calculer bonus formation (autres arbalétriers proches)
            allies = [u for u in getattr(self, 'all_units', []) 
                     if (u.kingdom == self.kingdom and u.is_alive and u != self and
                         u.unit_type == UnitType.DWARF_CROSSBOWMAN and
                         (self.pos - u.pos).length() < 70)]
            
            self.formation_bonus = min(2, len(allies))
            
            # Maintenir distance optimale
            if target_distance < self.preferred_range * 0.6:
                # Trop proche, reculer
                self._tactical_retreat()
            elif target_distance > self.preferred_range * 1.2:
                # Trop loin, avancer prudemment
                self._careful_advance()
            else:
                # Distance correcte, ajustement latéral
                self._lateral_adjustment()
    
    def _tactical_retreat(self):
        """Retraite tactique pour maintenir distance"""
        direction = (self.pos - self.target.pos).normalized()
        
        # Chercher position sûre
        retreat_pos = self.pos + direction * 40
        
        self.velocity = direction * (self.dash_speed * 0.8)
        self.movement_cooldown = int(self.movement_cooldown_max * 0.8)
    
    def _careful_advance(self):
        """Avance prudente vers position optimale"""
        direction = (self.target.pos - self.pos).normalized()
        
        self.velocity = direction * (self.dash_speed * 0.6)  # Plus lent
        self.movement_cooldown = int(self.movement_cooldown_max * 1.2)
    
    def _lateral_adjustment(self):
        """Ajustement latéral pour éviter obstacles"""
        if random.random() < 0.3:  # 30% chance
            lateral = Vector2(-self.facing.y, self.facing.x)
            if random.random() < 0.5:
                lateral = lateral * -1
            
            self.velocity = lateral * (self.dash_speed * 0.4)
            self.movement_cooldown = 15
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer avec grande précision"""
        to_target = target.pos - self.pos
        
        # Stationnaire = précision maximale
        if self.velocity.length() < 1:
            return True
        
        # En mouvement = précision réduite
        return angle_in_cone(self.velocity, to_target, 60)
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Tir d'arbalète avec perçage"""
        # Animation de tir précis
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "dwarf_precision"
        )
        
        damage = self.damage
        
        # Bonus formation
        if self.formation_bonus > 0:
            damage = int(damage * (1.0 + self.formation_bonus * 0.1))
        
        # Bonus contre armures légères
        if target.unit_type in [UnitType.ELF_RANGER, UnitType.ASSASSIN, UnitType.ELF_HEALER]:
            damage = int(damage * 1.3)
        
        # Test de précision
        accuracy_modifier = self.accuracy
        if self.velocity.length() > 1:
            accuracy_modifier *= 0.8  # Pénalité mouvement
        
        if random.random() <= accuracy_modifier:
            # Tir réussi - créer carreau perçant
            crossbow_bolt = CrossbowBolt(
                self.pos, target.pos, damage,
                (139, 100, 69), self.kingdom, piercing=True
            )
            projectiles.append(crossbow_bolt)
        
        self.attack_cooldown = self.attack_cooldown_max
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Override pour le bonus formation"""
        self.all_units = all_units
        return super().update(all_units, arena_bounds, projectiles)
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels de l'arbalétrier nain (sans armes)"""
        from config.settings import WHITE
        
        # D'abord afficher l'arme (appel à la méthode parent)
        super().draw_specific_elements(screen, pos_int)
        
        # Puis ajouter les effets visuels spécifiques
        if self.formation_bonus > 0:
            formation_color = (180, 140, 100)
            for i in range(self.formation_bonus):
                arrow_x = pos_int[0] - 8 + (i * 6)
                arrow_y = pos_int[1] - self.radius - 8
                # Petites flèches pour indiquer formation
                pygame.draw.circle(screen, formation_color, (arrow_x, arrow_y), 2)
        
        # Indicateur précision
        if hasattr(self, 'target') and self.target:
            target_distance = (self.pos - self.target.pos).length()
            if target_distance <= self.attack_range:
                # Couleur selon distance optimale
                if target_distance <= self.preferred_range:
                    precision_color = (50, 200, 50)  # Vert = optimal
                else:
                    precision_color = (200, 200, 50)  # Jaune = acceptable
                
                # Point de visée
                pygame.draw.circle(screen, precision_color, pos_int, self.radius + 3, 1)


class CrossbowBolt(Projectile):
    """Projectile d'arbalète avec capacité perçante"""
    
    def __init__(self, start_pos: Vector2, target_pos: Vector2, damage: int, 
                 color: tuple, shooter_team: Kingdom, piercing: bool = False):
        super().__init__(start_pos, target_pos, damage, color, shooter_team)
        self.velocity = (target_pos - start_pos).normalized() * 10  # Vitesse modérée
        self.piercing = piercing
        self.targets_hit = []  # Liste des cibles déjà touchées
        self.lifetime = 90
    
    def draw(self, screen):
        """Dessine le carreau d'arbalète"""
        from config.settings import WHITE
        
        head = (int(self.pos.x), int(self.pos.y))
        tail = (int(self.pos.x - self.velocity.x * 1.2), int(self.pos.y - self.velocity.y * 1.2))
        
        # Carreau d'arbalète
        thickness = max(1, 4 - self.age // 20)
        pygame.draw.line(screen, self.color, tail, head, thickness)
        pygame.draw.circle(screen, WHITE, head, 3)
        
        # Effet perçant si applicable
        if self.piercing and self.age % 6 == 0:
            pierce_color = (255, 255, 100, 150)
            pierce_surface = pygame.Surface((10, 10), pygame.SRCALPHA)
            pygame.draw.circle(pierce_surface, pierce_color, (5, 5), 3)
            screen.blit(pierce_surface, (head[0] - 5, head[1] - 5))
