"""
Berserker Orc - Assassin brutal spécialisé dans les charges sauvages
"""
import random
import pygame
from typing import List, Optional
from core.unit_base import Unit, attack_animation_manager
from core.utils import Vector2, angle_in_cone
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit


@register_unit(UnitType.ORC_BERSERKER)
class OrcBerserker(Unit):
    """
    BERSERKER ORC - Assassin brutal et chaotique
    
    RÔLE: DPS explosif, élimination ciblée avec rage
    FORCES: Dégâts massifs, vitesse en rage, critiques fréquents
    FAIBLESSES: Très fragile, incontrôlable en rage
    
    SPÉCIALITÉS ORCS:
    - Rage berserker (plus de dégâts = plus de vitesse)
    - Charge sauvage avec dégâts de zone
    - Frenzy: attaques multiples si tue un ennemi
    - Résistance à la douleur quand HP bas
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        
        # Système de rage berserker
        self.rage_level = 0  # 0 à 3 niveaux de rage
        self.kills_this_battle = 0
        self.frenzy_attacks_remaining = 0
        self.last_damage_dealt = 0
        
        # Modificateurs de rage
        self.rage_speed_bonus = [1.0, 1.3, 1.6, 2.0]  # Par niveau de rage
        self.rage_damage_bonus = [1.0, 1.2, 1.5, 1.8]
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible l'ennemi le plus faible, ignore sa propre survie"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # En rage élevée, attaque n'importe qui
        if self.rage_level >= 2:
            return min(enemies, key=lambda e: (self.pos - e.pos).length())
        
        # Sinon priorité aux faibles et supports
        priority_targets = [e for e in enemies if e.hp < e.max_hp * 0.4 or 
                           e.unit_type in [UnitType.ELF_HEALER, UnitType.HEALER]]
        if priority_targets:
            return min(priority_targets, key=lambda e: e.hp)
        
        return min(enemies, key=lambda e: (e.hp, (self.pos - e.pos).length()))
    
    def update_behavior(self, target_distance: float):
        """Comportement chaotique et imprévisible"""
        if self.movement_cooldown == 0:
            # Plus agressif avec la rage
            rage_multiplier = self.rage_speed_bonus[self.rage_level]
            
            if target_distance > self.attack_range * 1.5:
                # Charge sauvage si loin
                self._savage_charge()
            elif target_distance < self.attack_range * 0.3 and self.rage_level < 2:
                # Recul tactique seulement si pas trop enragé
                self.dash_away_from(self.target.pos)
                self.movement_cooldown = int(self.movement_cooldown_max / rage_multiplier)
            else:
                # Mouvement erratique
                self._erratic_movement()
    
    def _savage_charge(self):
        """Charge sauvage vers l'ennemi"""
        direction = (self.target.pos - self.pos).normalized()
        
        # Ajout d'imprévisibilité
        chaos_angle = random.uniform(-0.3, 0.3)
        direction = Vector2(
            direction.x * random.uniform(0.8, 1.2) + chaos_angle,
            direction.y * random.uniform(0.8, 1.2) + chaos_angle
        ).normalized()
        
        charge_speed = self.dash_speed * self.rage_speed_bonus[self.rage_level]
        self.velocity = direction * charge_speed
        self.facing = direction
        
        self.movement_cooldown = max(10, int(self.movement_cooldown_max * 0.6))
    
    def _erratic_movement(self):
        """Mouvement erratique et chaotique"""
        if random.random() < 0.4:  # 40% de chance de mouvement chaotique
            random_direction = Vector2(
                random.uniform(-1, 1),
                random.uniform(-1, 1)
            ).normalized()
            
            self.velocity = random_direction * (self.dash_speed * 0.7)
            self.movement_cooldown = 15
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer plus facilement en rage"""
        if self.rage_level >= 2:
            return True  # Attaque dans toutes les directions en rage élevée
        
        to_target = target.pos - self.pos
        if self.velocity.length() < 0.1:
            return True
        return angle_in_cone(self.velocity, to_target, 150)  # Cône plus large
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Attaque berserker avec possibilité de frenzy"""
        # Animation d'attaque sauvage
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "berserker"
        )
        
        damage = int(self.damage * self.rage_damage_bonus[self.rage_level])
        
        # Bonus backstab massif
        to_self = self.pos - target.pos
        if angle_in_cone(target.velocity, to_self, 100):
            damage = int(damage * 1.6)
        
        # Critiques très fréquents
        crit_chance = 0.25 + (self.rage_level * 0.1)  # 25% à 55%
        if random.random() < crit_chance:
            damage = int(damage * 2.0)
        
        # Appliquer dégâts
        target_hp_before = target.hp
        target.take_damage(damage)
        self.last_damage_dealt = damage
        
        # Vérifier si cible tuée pour frenzy
        if target.hp <= 0 and target_hp_before > 0:
            self._trigger_frenzy()
        
        # Augmenter rage basée sur dégâts
        self._increase_rage(damage)
        
        self.attack_cooldown = max(30, int(self.attack_cooldown_max * (1.0 - self.rage_level * 0.15)))
    
    def _trigger_frenzy(self):
        """Déclenche le frenzy après un kill"""
        self.kills_this_battle += 1
        self.frenzy_attacks_remaining = 2  # 2 attaques bonus
        self.rage_level = min(3, self.rage_level + 1)
        
        # Cooldown d'attaque réduit temporairement
        self.attack_cooldown = 5
    
    def _increase_rage(self, damage_dealt: int):
        """Augmente la rage basée sur les dégâts infligés"""
        rage_threshold = [0, 40, 80, 120]  # Dégâts requis par niveau
        
        total_damage = damage_dealt
        for level in range(3, 0, -1):
            if total_damage >= rage_threshold[level] and self.rage_level < level:
                self.rage_level = level
                break
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Override pour la gestion de rage et frenzy"""
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Frenzy attacks
        if self.frenzy_attacks_remaining > 0 and self.attack_cooldown == 0:
            # Attaque bonus gratuite
            if self.target and (self.pos - self.target.pos).length() <= self.attack_range:
                self.perform_attack(self.target, projectiles)
                self.frenzy_attacks_remaining -= 1
        
        # Diminution graduelle de la rage
        if random.random() < 0.002:  # Très lente diminution
            self.rage_level = max(0, self.rage_level - 1)
        
        return result
    
    def take_damage(self, damage: int):
        """Résistance à la douleur quand HP bas"""
        # Résistance en fonction de la rage et HP bas
        resistance = 0
        if self.hp < self.max_hp * 0.3:  # < 30% HP
            resistance = 0.2 + (self.rage_level * 0.1)  # 20% à 50% résistance
        
        reduced_damage = int(damage * (1.0 - resistance))
        super().take_damage(reduced_damage)
        
        # Augmenter rage quand on prend des dégâts
        if reduced_damage > 15:
            self.rage_level = min(3, self.rage_level + 1)
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels du berserker avec rage"""
        from config.settings import WHITE
        
        # Armes doubles (haches ou épées)
        weapon_offset = 8
        
        # Arme principale
        main_x = int(self.pos.x + self.facing.x * (self.radius + weapon_offset))
        main_y = int(self.pos.y + self.facing.y * (self.radius + weapon_offset))
        pygame.draw.line(screen, (120, 60, 0), pos_int, (main_x, main_y), 3)
        
        # Arme secondaire (angle légèrement différent)
        side_facing = Vector2(-self.facing.y * 0.3 + self.facing.x, self.facing.x * 0.3 + self.facing.y)
        side_x = int(self.pos.x + side_facing.x * (self.radius + weapon_offset - 2))
        side_y = int(self.pos.y + side_facing.y * (self.radius + weapon_offset - 2))
        pygame.draw.line(screen, (120, 60, 0), pos_int, (side_x, side_y), 3)
        
        # Effet de rage visuel
        if self.rage_level > 0:
            rage_colors = [(255, 200, 0), (255, 150, 0), (255, 100, 0), (255, 0, 0)]
            rage_color = rage_colors[self.rage_level]
            
            # Aura de rage pulsante
            pulse = int(abs(pygame.time.get_ticks() * 0.02) % 6)
            rage_radius = self.radius + 3 + pulse + self.rage_level * 2
            pygame.draw.circle(screen, rage_color, pos_int, rage_radius, 2)
            
            # Particules de rage
            if random.random() < 0.3:
                particle_x = pos_int[0] + random.randint(-self.radius, self.radius)
                particle_y = pos_int[1] + random.randint(-self.radius, self.radius)
                pygame.draw.circle(screen, rage_color, (particle_x, particle_y), 2)
