"""
Healer Elfe racial - Version spécialisée du healer avec améliorations elfiques
"""
import random
import pygame
from typing import List, Optional
from core.unit_base import Unit, attack_animation_manager
from core.utils import Vector2, angle_in_cone, get_unit_stats
from core.projectile import HealProjectile
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit


@register_unit(UnitType.ELF_HEALER)
class ElfHealerRacial(Unit):
    """
    HEALER ELFE RACIAL - Support magique amélioré
    
    RÔLE: Soutien médical et magique avancé
    FORCES: Soins puissants, aura étendue, mobilité elfique
    FAIBLESSES: Fragile, dépendant du positionnement
    
    AMÉLIORATIONS RACIALES:
    - Soins plus puissants et rapides
    - Aura de régénération étendue
    - Mobilité elfique (peut soigner en mouvement)
    - Magie défensive (boucliers temporaires)
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        stats = get_unit_stats("ELF_HEALER", kingdom.value)
        
        # Système de soin amélioré
        self.heal_amount = stats.get("heal_amount", 40)
        self.heal_range = stats.get("heal_range", 130)
        self.aura_range = stats.get("aura_range", 90)
        self.aura_heal = stats.get("aura_heal", 3)
        self.self_heal_threshold = 0.4  # Se soigne si < 40% HP
        
        # Améliorations raciales elfiques
        self.magic_shields = {}  # Boucliers temporaires sur alliés
        self.shield_duration = 180  # 3 secondes
        self.shield_cooldown = 0
        self.shield_cooldown_max = 300  # 5 secondes
        
        # Targets de soin
        self.heal_target: Optional[Unit] = None
        self.last_aura_heal = 0
        
        # Mobilité elfique
        self.can_heal_while_moving = True
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Système de ciblage intelligent amélioré"""
        allies = [u for u in all_units if u.kingdom == self.kingdom and u.is_alive and u != self]
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        
        # 1. Priorité absolue : se soigner si critique
        if self.hp < self.max_hp * self.self_heal_threshold:
            self.heal_target = self
            return None
        
        # 2. Soigner allié critique (< 30% HP)
        critical_allies = [a for a in allies if a.hp < a.max_hp * 0.3]
        if critical_allies:
            closest_critical = min(critical_allies, key=lambda a: (self.pos - a.pos).length())
            if (self.pos - closest_critical.pos).length() <= self.heal_range:
                self.heal_target = closest_critical
                return None
        
        # 3. Chercher allié blessé à portée
        wounded_allies = [a for a in allies if a.hp < a.max_hp * 0.7]
        if wounded_allies:
            def heal_priority(ally):
                hp_ratio = ally.hp / ally.max_hp
                distance = (self.pos - ally.pos).length()
                # Priorité aux tanks (Warlords/Warriors)
                tank_bonus = 0.2 if ally.unit_type in [UnitType.ORC_WARRIOR, UnitType.WARRIOR] else 0
                return (hp_ratio - tank_bonus, distance)
            
            best_heal_target = min(wounded_allies, key=heal_priority)
            if (self.pos - best_heal_target.pos).length() <= self.heal_range:
                self.heal_target = best_heal_target
                return None
        
        # 4. Mode défensif - attaquer menace la plus proche
        self.heal_target = None
        if enemies:
            threatening_enemies = [e for e in enemies if (self.pos - e.pos).length() < 120]
            if threatening_enemies:
                return min(threatening_enemies, key=lambda e: (self.pos - e.pos).length())
        
        return None
    
    def update_behavior(self, target_distance: float):
        """Comportement de soutien intelligent avec mobilité elfique"""
        if self.movement_cooldown == 0:
            # Bouclier magique si disponible et allié en danger
            if self.shield_cooldown == 0:
                self._try_cast_shield()
            
            # Si on a une cible de soin ET qu'on peut se déplacer
            if self.heal_target and not self.can_heal_while_moving:
                return  # Rester immobile pour soigner
            
            # Mouvement tactique elfique
            allies = [u for u in getattr(self, 'all_units', []) 
                     if u.kingdom == self.kingdom and u.is_alive and u != self]
            
            if allies and self.target:
                # Rester à distance optimale des alliés et ennemis
                avg_ally_pos = Vector2(
                    sum(a.pos.x for a in allies) / len(allies),
                    sum(a.pos.y for a in allies) / len(allies)
                )
                
                ally_distance = (self.pos - avg_ally_pos).length()
                
                if ally_distance > self.aura_range * 1.2:
                    # Trop loin des alliés
                    self.dash_towards(avg_ally_pos)
                    self.movement_cooldown = int(self.movement_cooldown_max * 0.6)
                elif self.target and target_distance < self.attack_range * 0.8:
                    # Ennemi trop proche, reculer vers les alliés
                    retreat_dir = (avg_ally_pos - self.target.pos).normalized()
                    retreat_pos = self.pos + retreat_dir * 40
                    self.dash_towards(retreat_pos)
                    self.movement_cooldown = int(self.movement_cooldown_max * 0.7)
    
    def _try_cast_shield(self):
        """Tente de lancer un bouclier magique sur un allié en danger"""
        allies = [u for u in getattr(self, 'all_units', []) 
                 if (u.kingdom == self.kingdom and u.is_alive and u != self and
                     (self.pos - u.pos).length() <= self.heal_range)]
        
        # Chercher allié en danger immédiat
        for ally in allies:
            if (ally.hp < ally.max_hp * 0.5 and 
                ally not in self.magic_shields):
                
                # Lancer bouclier magique
                self.magic_shields[ally] = self.shield_duration
                self.shield_cooldown = self.shield_cooldown_max
                
                # Effet visuel (sera géré dans draw)
                break
    
    def can_attack(self, target: Unit) -> bool:
        """Peut soigner/attaquer en mouvement (capacité elfique)"""
        return True
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Soin ou attaque défensive avec magie elfique"""
        if self.heal_target:
            # MODE SOIN MAGIQUE
            heal_amount = self.heal_amount
            
            # Bonus soin critique
            if self.heal_target.hp < self.heal_target.max_hp * 0.3:
                heal_amount = int(heal_amount * 1.8)
            
            # Bonus soin elfique (plus puissant)
            heal_amount = int(heal_amount * 1.2)
            
            # Projectile de soin elfique amélioré
            heal_projectile = HealProjectile(
                self.pos, self.heal_target.pos, heal_amount, 
                (150, 255, 150), self.kingdom, self.heal_target
            )
            projectiles.append(heal_projectile)
            
        else:
            # MODE ATTAQUE DÉFENSIVE MAGIQUE
            attack_animation_manager.add_attack_animation(
                self.pos, target.pos, self.attack_range, self.kingdom, "elf_magic"
            )
            
            # Déclencher l'animation d'arme (magique pour les healers elfes)
            from core.weapon_system import weapon_system
            weapon_system.trigger_attack_animation(self, 12)
            
            damage = self.damage
            
            # Attaque magique elfique (précise)
            if random.random() < 0.25:  # 25% critique
                damage = int(damage * 1.8)
            
            target.take_damage(damage)
        
        self.attack_cooldown = self.attack_cooldown_max
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Override pour aura de soin étendue et boucliers magiques"""
        self.all_units = all_units
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Aura de régénération elfique améliorée
        self.last_aura_heal += 1
        if self.last_aura_heal >= 45:  # Plus rapide que version de base
            allies_in_aura = [
                u for u in all_units 
                if (u.kingdom == self.kingdom and u.is_alive and 
                    u != self and (self.pos - u.pos).length() <= self.aura_range)
            ]
            
            for ally in allies_in_aura:
                if ally.hp < ally.max_hp:
                    # Soin d'aura elfique plus puissant
                    heal_amount = int(self.aura_heal * 1.5)
                    ally.hp = min(ally.max_hp, ally.hp + heal_amount)
            
            self.last_aura_heal = 0
        
        # Gestion boucliers magiques
        if self.shield_cooldown > 0:
            self.shield_cooldown -= 1
        
        # Mise à jour boucliers actifs
        expired_shields = []
        for ally, duration in self.magic_shields.items():
            if not ally.is_alive or duration <= 0:
                expired_shields.append(ally)
            else:
                self.magic_shields[ally] = duration - 1
        
        for ally in expired_shields:
            del self.magic_shields[ally]
        
        return result
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels du healer elfique avec magie"""
        from config.settings import WHITE
        
        
        # Aura de soin elfique étendue
        if self.is_alive:
            # Cercle d'aura plus grand et plus beau
            pulse = int(abs(pygame.time.get_ticks() * 0.003) % 15) - 7
            aura_radius = self.aura_range + pulse
            aura_color = (100, 255, 150, 25)
            
            aura_surface = pygame.Surface((aura_radius * 2, aura_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(aura_surface, aura_color, (aura_radius, aura_radius), aura_radius, 3)
            screen.blit(aura_surface, (pos_int[0] - aura_radius, pos_int[1] - aura_radius))
        
        # Symbole de guérison elfique
        cross_size = 8
        cross_color = (200, 255, 200)
        pygame.draw.line(screen, cross_color, 
                        (pos_int[0] - cross_size, pos_int[1]), 
                        (pos_int[0] + cross_size, pos_int[1]), 4)
        pygame.draw.line(screen, cross_color, 
                        (pos_int[0], pos_int[1] - cross_size), 
                        (pos_int[0], pos_int[1] + cross_size), 4)
        
        # Indicateur cooldown bouclier
        if self.shield_cooldown > 0:
            cooldown_ratio = self.shield_cooldown / self.shield_cooldown_max
            arc_length = int(360 * cooldown_ratio)
            if arc_length > 0:
                # Dessiner arc de cooldown
                pygame.draw.arc(screen, (100, 150, 255), 
                               (pos_int[0] - self.radius - 3, pos_int[1] - self.radius - 3,
                                (self.radius + 3) * 2, (self.radius + 3) * 2),
                               0, 3.14159 * 2 * cooldown_ratio, 2)
