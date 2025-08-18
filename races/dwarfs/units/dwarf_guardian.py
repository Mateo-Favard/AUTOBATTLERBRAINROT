"""
Guardian Nain - Guerrier blindé avec bouclier, lent mais indestructible
"""
import random
import pygame
from typing import List, Optional
from core.unit_base import Unit, attack_animation_manager
from core.utils import Vector2, angle_in_cone, get_unit_stats
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit


@register_unit(UnitType.DWARF_GUARDIAN)
class DwarfGuardian(Unit):
    """
    GUARDIAN NAIN - Tank ultime avec bouclier
    
    RÔLE: Défenseur inébranlable, protecteur de formation
    FORCES: HP énormes, bouclier robuste, dégâts lourds
    FAIBLESSES: Très lent, cooldowns énormes, portée courte
    
    SPÉCIALITÉS NAINES:
    - Bouclier auto-régénérant très résistant
    - Coups dévastateurs mais rares
    - Résistance aux critiques
    - Formation défensive prioritaire
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        stats = get_unit_stats("DWARF_GUARDIAN", kingdom.value)
        
        # Système de bouclier nain renforcé
        self.shield_hp = stats.get("shield_hp", 60)
        self.max_shield_hp = self.shield_hp
        self.shield_regen_delay = stats.get("shield_regen_delay", 360)  # 6 secondes
        self.shield_regen_rate = stats.get("shield_regen_rate", 1)
        self.last_damage_time = 0
        
        # Spécialités naines
        self.mountain_resilience = 0.3  # 30% résistance critiques
        self.defensive_stance = True    # Priorité défense
        self.fortress_bonus = 0         # Bonus près d'alliés
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Ciblage défensif - protéger les alliés"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        allies = [u for u in all_units if u.kingdom == self.kingdom and u.is_alive and u != self]
        
        # Priorité 1: Ennemis qui menacent des alliés fragiles
        threatened_allies = []
        for ally in allies:
            if ally.unit_type in [UnitType.DWARF_BALLISTA, UnitType.DWARF_CROSSBOWMAN]:
                nearby_enemies = [e for e in enemies if (e.pos - ally.pos).length() < 80]
                if nearby_enemies:
                    threatened_allies.extend(nearby_enemies)
        
        if threatened_allies:
            return min(threatened_allies, key=lambda e: (self.pos - e.pos).length())
        
        # Priorité 2: Ennemi le plus proche à portée
        enemies_in_range = [e for e in enemies if (self.pos - e.pos).length() <= self.attack_range * 1.3]
        if enemies_in_range:
            return min(enemies_in_range, key=lambda e: (self.pos - e.pos).length())
        
        # Priorité 3: Plus proche globalement
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement défensif - avance lentement mais sûrement"""
        if self.movement_cooldown == 0:
            # Calculer bonus de forteresse (près d'autres nains)
            allies = [u for u in getattr(self, 'all_units', []) 
                     if (u.kingdom == self.kingdom and u.is_alive and u != self and
                         (self.pos - u.pos).length() < 60)]
            
            self.fortress_bonus = min(3, len(allies))  # Max 3 alliés
            
            # Mouvement très calculé
            if target_distance > self.attack_range * 1.1:
                # Avance en formation
                self._fortress_advance()
            elif target_distance < self.attack_range * 0.7:
                # Maintenir distance optimale (pas de retraite)
                pass  # Reste en place, encaisse les dégâts
    
    def _fortress_advance(self):
        """Avance lente mais inexorable vers l'ennemi"""
        direction = (self.target.pos - self.pos).normalized()
        
        # Vitesse réduite mais constante
        movement_speed = self.dash_speed * 0.8  # Encore plus lent
        self.velocity = direction * movement_speed
        self.facing = direction
        
        # Cooldown très long
        fortress_modifier = 1.0 - (self.fortress_bonus * 0.1)  # Bonus si en groupe
        self.movement_cooldown = int(self.movement_cooldown_max * fortress_modifier)
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer avec grande précision malgré la lenteur"""
        return True  # Les nains visent toujours juste
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Attaque dévastatrice avec hache/marteau nain"""
        # Animation d'attaque lourde
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "dwarf_heavy"
        )
        
        damage = self.damage
        
        # Bonus forteresse
        if self.fortress_bonus > 0:
            damage = int(damage * (1.0 + self.fortress_bonus * 0.15))
        
        # Bonus contre unités agiles (anti-elfe/assassin)
        if target.unit_type in [UnitType.ELF_RANGER, UnitType.ASSASSIN, UnitType.ORC_BERSERKER]:
            damage = int(damage * 1.4)  # Les nains écrasent les agiles
        
        # Critiques dévastateurs mais rares
        if random.random() < 0.15:  # 15% seulement
            damage = int(damage * 2.5)  # Mais énormes
        
        target.take_damage(damage)
        self.attack_cooldown = self.attack_cooldown_max
    
    def take_damage(self, damage: int):
        """Système de défense naine avec résistance"""
        self.last_damage_time = 0  # Reset régén bouclier
        
        # Résistance montagnarde aux critiques
        if damage > self.max_hp * 0.4:  # Gros dégât = probable critique
            damage = int(damage * (1.0 - self.mountain_resilience))
        
        # Système bouclier prioritaire
        if self.shield_hp > 0:
            shield_absorbed = min(damage, self.shield_hp)
            self.shield_hp -= shield_absorbed
            remaining_damage = damage - shield_absorbed
            
            self.hit_flash = 6  # Flash bouclier
            
            if remaining_damage > 0:
                self.hp -= remaining_damage
                self.hit_flash = 10
        else:
            # Sans bouclier - résistance naine
            self.hp -= damage
            self.hit_flash = 10
        
        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False
        
        from core.sound import SoundManager
        now = pygame.time.get_ticks()
        SoundManager.play_hit()
        self._last_hit_snd = now
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Override pour régénération bouclier naine"""
        self.all_units = all_units
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Régénération bouclier naine (plus lente mais robuste)
        self.last_damage_time += 1
        
        if (self.shield_hp < self.max_shield_hp and 
            self.last_damage_time >= self.shield_regen_delay):
            regen_bonus = 1.0 + (self.fortress_bonus * 0.2)  # Bonus groupe
            self.shield_hp = min(self.max_shield_hp, 
                               self.shield_hp + int(self.shield_regen_rate * regen_bonus))
        
        return result
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels du Guardian Nain (sans armes)"""
        from config.settings import WHITE, GRAY
        
        # D'abord afficher l'arme (appel à la méthode parent)
        super().draw_specific_elements(screen, pos_int)
        
        # Puis ajouter les effets visuels spécifiques
        if self.shield_hp > 0:
            shield_ratio = self.shield_hp / self.max_shield_hp
            
            # Couleur bouclier nain
            if shield_ratio > 0.7:
                shield_color = (180, 140, 100)  # Bronze/cuivre
            elif shield_ratio > 0.4:
                shield_color = (160, 120, 80)   # Bronze terni
            else:
                shield_color = (140, 100, 60)   # Bronze abîmé
            
            # Bouclier massif
            pulse = int(abs(pygame.time.get_ticks() * 0.005) % 3)
            fortress_bonus_size = self.fortress_bonus * 2
            pygame.draw.circle(screen, shield_color, pos_int, 
                             self.radius + 8 + pulse + fortress_bonus_size, 4)
        
        # Indicateur forteresse (nombre d'alliés proches)
        if self.fortress_bonus > 0:
            fortress_color = (180, 140, 100)
            for i in range(self.fortress_bonus):
                star_x = pos_int[0] - 10 + (i * 7)
                star_y = pos_int[1] - self.radius - 8
                pygame.draw.circle(screen, fortress_color, (star_x, star_y), 2)
        
        # Barre de bouclier spéciale
        if self.is_alive and self.max_shield_hp > 0:
            shield_ratio = self.shield_hp / self.max_shield_hp
            bar_width = self.radius * 2 + 8
            bar_height = 6
            bar_x = pos_int[0] - bar_width // 2
            bar_y = pos_int[1] + self.radius + 18
            
            # Fond barre
            pygame.draw.rect(screen, (60, 40, 20), (bar_x, bar_y, bar_width, bar_height))
            
            # Barre bouclier bronze
            if shield_ratio > 0:
                shield_color = (180, 140, 100) if shield_ratio > 0.3 else (140, 100, 60)
                pygame.draw.rect(screen, shield_color, 
                               (bar_x, bar_y, int(bar_width * shield_ratio), bar_height))
