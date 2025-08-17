"""
Warlord Orc spécialisé - Version raciale du Warlord avec améliorations
"""
import random
import pygame
from typing import List, Optional
from core.unit_base import Unit, attack_animation_manager
from core.utils import Vector2, angle_in_cone, get_unit_stats
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit


@register_unit(UnitType.ORC_WARLORD)
class OrcWarlordRacial(Unit):
    """
    WARLORD ORC RACIAL - Tank ultime avec bouclier amélioré
    
    RÔLE: Tank suprême, protecteur de l'armée
    FORCES: HP massifs, bouclier racial amélioré, dégâts dévastateurs
    FAIBLESSES: Lent, cooldowns longs, cible prioritaire
    
    AMÉLIORATIONS RACIALES:
    - Bouclier plus puissant que la version générique
    - Régénération plus rapide
    - Bonus dégâts raciaux
    - Résistance aux critiques
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        stats = get_unit_stats("ORC_WARLORD", kingdom.value)
        
        # Système de bouclier amélioré
        self.shield_hp = stats.get("shield_hp", 120)
        self.max_shield_hp = self.shield_hp
        self.shield_regen_delay = stats.get("shield_regen_delay", 200)  # Plus rapide
        self.shield_regen_rate = stats.get("shield_regen_rate", 2)      # Plus puissant
        self.last_damage_time = 0
        
        # Bonus raciaux Orc
        self.racial_rage = 0  # 0 à 3
        self.kills_this_battle = 0
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible avec priorité raciale"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # Priorité 1: Healers elfes
        elf_healers = [e for e in enemies if e.unit_type in [UnitType.ELF_HEALER, UnitType.HEALER]]
        if elf_healers:
            return min(elf_healers, key=lambda e: (self.pos - e.pos).length())
        
        # Priorité 2: Rangers elfes (assassins)
        elf_rangers = [e for e in enemies if e.unit_type == UnitType.ELF_RANGER]
        if elf_rangers:
            return min(elf_rangers, key=lambda e: (self.pos - e.pos).length())
        
        # Priorité 3: Plus proche
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement agressif mais calculé"""
        if self.movement_cooldown == 0:
            rage_modifier = 1.0 + (self.racial_rage * 0.2)  # Plus agressif avec rage
            
            if target_distance > self.attack_range * 1.2:
                self.dash_towards(self.target.pos)
                self.movement_cooldown = int(self.movement_cooldown_max / rage_modifier)
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer avec bonus de rage"""
        to_target = target.pos - self.pos
        if self.velocity.length() < 0.1:
            return True
        
        # Rage améliore la précision
        cone_angle = 120 + (self.racial_rage * 20)
        return angle_in_cone(self.velocity, to_target, cone_angle)
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Attaque raciale avec bonus Orc"""
        # Animation d'attaque massive
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "orc_warlord"
        )
        
        damage = self.damage
        
        # Bonus raciaux contre Elfes
        if target.unit_type in [UnitType.ELF_HEALER, UnitType.ELF_RANGER]:
            damage = int(damage * 1.6)  # Haine raciale
        elif "ELF" in target.unit_type.value:
            damage = int(damage * 1.3)
        
        # Bonus rage
        if self.racial_rage > 0:
            damage = int(damage * (1.0 + self.racial_rage * 0.15))
        
        # Critiques dévastateurs
        if random.random() < 0.20:
            damage = int(damage * 2.0)
        
        # Appliquer dégâts
        target_hp_before = target.hp
        target.take_damage(damage)
        
        # Augmenter rage si kill
        if target.hp <= 0 and target_hp_before > 0:
            self.racial_rage = min(3, self.racial_rage + 1)
            self.kills_this_battle += 1
        
        self.attack_cooldown = self.attack_cooldown_max
    
    def take_damage(self, damage: int):
        """Système de bouclier racial amélioré"""
        self.last_damage_time = 0  # Reset timer régén
        
        # Résistance aux critiques (Orcs sont résistants)
        if damage > self.max_hp * 0.4:  # Probable critique
            damage = int(damage * 0.8)  # Réduction 20%
        
        if self.shield_hp > 0:
            # Bouclier absorbe en priorité
            shield_absorbed = min(damage, self.shield_hp)
            self.shield_hp -= shield_absorbed
            remaining_damage = damage - shield_absorbed
            
            # Flash bouclier
            self.hit_flash = 6
            
            # Dégâts restants sur HP
            if remaining_damage > 0:
                self.hp -= remaining_damage
                self.hit_flash = 12
                # Rage quand HP touchés
                if remaining_damage > 15:
                    self.racial_rage = min(3, self.racial_rage + 1)
        else:
            # Pas de bouclier, dégâts directs
            self.hp -= damage
            self.hit_flash = 12
            # Plus de rage sans bouclier
            self.racial_rage = min(3, self.racial_rage + 1)
        
        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False
        from core.sound import SoundManager
        now = pygame.time.get_ticks()
        SoundManager.play_hit()
        self._last_hit_snd = now
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Override pour la régénération du bouclier améliorée"""
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Régénération bouclier plus rapide
        self.last_damage_time += 1
        
        if (self.shield_hp < self.max_shield_hp and 
            self.last_damage_time >= self.shield_regen_delay):
            regen_bonus = 1.0 + (self.racial_rage * 0.3)  # Rage accélère régén
            self.shield_hp = min(self.max_shield_hp, 
                               self.shield_hp + int(self.shield_regen_rate * regen_bonus))
        
        # Diminution graduelle de rage
        if random.random() < 0.001:  # Très lente
            self.racial_rage = max(0, self.racial_rage - 1)
        
        return result
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels du Warlord Orc racial"""
        from config.settings import WHITE, GRAY
        
        # D'abord afficher l'arme (appel à la méthode parent)
        super().draw_specific_elements(screen, pos_int)
        
        # Puis ajouter les effets visuels spécifiques
        if self.shield_hp > 0:
            shield_ratio = self.shield_hp / self.max_shield_hp
            
            # Couleurs raciales Orc
            if shield_ratio > 0.6:
                shield_color = (120, 200, 120)  # Vert Orc
            elif shield_ratio > 0.3:
                shield_color = (200, 200, 120)  # Jaune-vert
            else:
                shield_color = (200, 120, 120)  # Rouge critique
            
            # Contour bouclier pulsant avec rage
            pulse = int(abs(pygame.time.get_ticks() * 0.01) % 4)
            rage_bonus = self.racial_rage * 2
            pygame.draw.circle(screen, shield_color, pos_int, 
                             self.radius + 5 + pulse + rage_bonus, 3)
        
        # Effet de rage raciale
        if self.racial_rage > 0:
            rage_colors = [(180, 220, 120), (200, 200, 100), (220, 180, 100), (240, 160, 100)]
            rage_color = rage_colors[self.racial_rage - 1]
            
            # Aura de rage
            rage_pulse = int(abs(pygame.time.get_ticks() * 0.02) % 5)
            rage_radius = self.radius + 8 + rage_pulse + self.racial_rage * 3
            pygame.draw.circle(screen, rage_color, pos_int, rage_radius, 2)
        
        # Barre de bouclier racial
        if self.is_alive and self.max_shield_hp > 0:
            shield_ratio = self.shield_hp / self.max_shield_hp
            bar_width = self.radius * 2 + 6
            bar_height = 5
            bar_x = pos_int[0] - bar_width // 2
            bar_y = pos_int[1] + self.radius + 15
            
            # Fond barre
            pygame.draw.rect(screen, (40, 60, 40), (bar_x, bar_y, bar_width, bar_height))
            
            # Barre bouclier avec couleur raciale
            if shield_ratio > 0:
                shield_color = (120, 200, 120) if shield_ratio > 0.3 else (200, 120, 120)
                pygame.draw.rect(screen, shield_color, 
                               (bar_x, bar_y, int(bar_width * shield_ratio), bar_height))
