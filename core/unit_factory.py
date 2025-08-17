"""
Factory pour créer des unités à partir des configurations
Permet l'ajout facile de nouvelles unités
"""

from typing import Type, Optional, Dict, Any
import pygame
from core.unit_base import Unit
from core.enums import Kingdom, UnitType
from core.utils import Vector2
from config.units.unit_configs import get_unit_config, UnitConfig
from core.registry.unit_registry import get_unit_class, register_unit


class UnitFactory:
    """Factory pour créer des unités de manière flexible"""
    
    @staticmethod
    def create_unit(unit_type: UnitType, kingdom: Kingdom, position: Vector2) -> Optional[Unit]:
        """
        Crée une unité à partir du type et du royaume
        
        Args:
            unit_type: Type d'unité
            kingdom: Royaume
            position: Position initiale
        
        Returns:
            Instance d'unité ou None si non trouvée
        """
        # Récupérer la classe d'unité du registre
        unit_class = get_unit_class(unit_type)
        if not unit_class:
            return None
        
        # Créer l'unité
        unit = unit_class(position, kingdom, unit_type)
        
        # Appliquer la configuration si elle existe
        config = get_unit_config(unit_type.value, kingdom.value)
        if config:
            UnitFactory._apply_config(unit, config)
        
        return unit
    
    @staticmethod
    def _apply_config(unit: Unit, config: UnitConfig):
        """
        Applique une configuration à une unité
        
        Args:
            unit: Unité à configurer
            config: Configuration à appliquer
        """
        # Stats de base
        unit.hp = config.hp
        unit.max_hp = config.hp
        unit.damage = config.damage
        unit.attack_range = config.attack_range
        unit.attack_cooldown_max = config.attack_cooldown
        unit.movement_cooldown_max = config.movement_cooldown
        unit.dash_speed = config.dash_speed
        
        # Visuels
        unit.color = config.color
        unit.radius = config.radius
        
        # Arme
        if config.weapon:
            unit.load_weapon_image(config.weapon.image_path)
            unit.weapon_offset_x = config.weapon.offset_x
            unit.weapon_offset_y = config.weapon.offset_y
            # Note: scale et rotation peuvent être ajoutés si nécessaire
        
        # Capacités spéciales
        if config.special_abilities:
            for ability, value in config.special_abilities.items():
                setattr(unit, ability, value)
    
    @staticmethod
    def create_custom_unit(unit_class: Type[Unit], config: UnitConfig, 
                          position: Vector2, kingdom: Kingdom, 
                          unit_type: UnitType) -> Unit:
        """
        Crée une unité personnalisée avec une configuration spécifique
        
        Args:
            unit_class: Classe d'unité à utiliser
            config: Configuration personnalisée
            position: Position initiale
            kingdom: Royaume
            unit_type: Type d'unité
        
        Returns:
            Instance d'unité configurée
        """
        unit = unit_class(position, kingdom, unit_type)
        UnitFactory._apply_config(unit, config)
        return unit
    
    @staticmethod
    def register_custom_unit_type(unit_type: UnitType, unit_class: Type[Unit]):
        """
        Enregistre un nouveau type d'unité dans le système
        
        Args:
            unit_type: Type d'unité
            unit_class: Classe Python de l'unité
        """
        register_unit(unit_type)(unit_class)


class DynamicUnit(Unit):
    """
    Classe d'unité générique qui peut être configurée dynamiquement
    Permet de créer de nouvelles unités sans écrire de nouvelles classes
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        self.behavior_type = "standard"
        self.special_abilities = {}
    
    def get_target(self, all_units):
        """Comportement de ciblage basé sur le type"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        if self.behavior_type == "healer":
            # Les healers ciblent les alliés blessés
            allies = [u for u in all_units if u.kingdom == self.kingdom and u.is_alive 
                     and u.hp < u.max_hp]
            if allies:
                return min(allies, key=lambda a: a.hp / a.max_hp)
            return None
        
        elif self.behavior_type == "assassin":
            # Les assassins ciblent les unités faibles
            weak_enemies = [e for e in enemies if e.hp < e.max_hp * 0.4]
            if weak_enemies:
                return min(weak_enemies, key=lambda e: (self.pos - e.pos).length())
        
        # Comportement par défaut : ennemi le plus proche
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Comportement basé sur le type"""
        if self.movement_cooldown > 0:
            return
        
        if self.behavior_type == "tank":
            # Tanks : approche lente et méthodique
            if target_distance > self.attack_range * 1.2:
                self.dash_towards(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
        
        elif self.behavior_type == "ranged":
            # Tireurs : maintenir la distance
            if target_distance < self.attack_range * 0.5:
                self.dash_away_from(self.target.pos)
            elif target_distance > self.attack_range * 1.2:
                self.dash_towards(self.target.pos)
            self.movement_cooldown = self.movement_cooldown_max
        
        elif self.behavior_type == "assassin":
            # Assassins : approche rapide
            if target_distance > self.attack_range:
                self.dash_towards(self.target.pos)
                self.movement_cooldown = int(self.movement_cooldown_max * 0.7)
        
        elif self.behavior_type == "healer":
            # Healers : rester à distance de sécurité
            if self.target and target_distance < 50:
                self.dash_away_from(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
        
        else:
            # Comportement standard
            if target_distance > self.attack_range * 1.1:
                self.dash_towards(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer selon le type"""
        if self.behavior_type == "healer":
            # Les healers peuvent toujours soigner
            return target.kingdom == self.kingdom and target.hp < target.max_hp
        
        # Par défaut : peut attaquer si à portée
        return True
    
    def perform_attack(self, target: Unit, projectiles):
        """Attaque selon le type et les capacités"""
        from core.projectile import Projectile
        from core.unit_base import attack_animation_manager
        import random
        
        if self.behavior_type == "healer":
            # Soigner l'allié
            heal_power = self.special_abilities.get("heal_power", 15)
            target.hp = min(target.hp + heal_power, target.max_hp)
            attack_animation_manager.add_attack_animation(
                self.pos, target.pos, self.attack_range, self.kingdom, "heal"
            )
        
        elif self.behavior_type == "ranged":
            # Tir à distance
            attack_animation_manager.add_attack_animation(
                self.pos, target.pos, self.attack_range, self.kingdom, "ranged"
            )
            precision = self.special_abilities.get("precision", 0.85)
            if random.random() < precision:
                projectile = Projectile(self.pos, target.pos, self.damage, 
                                      (139, 100, 69), self.kingdom)
                projectiles.append(projectile)
        
        else:
            # Attaque de mêlée
            attack_animation_manager.add_attack_animation(
                self.pos, target.pos, self.attack_range, self.kingdom, "melee"
            )
            
            damage = self.damage
            
            # Appliquer les bonus
            if self.behavior_type == "assassin":
                # Bonus backstab
                backstab_bonus = self.special_abilities.get("backstab_bonus", 1.0)
                crit_chance = self.special_abilities.get("crit_chance", 0.15)
                
                to_self = self.pos - target.pos
                from core.utils import angle_in_cone
                if angle_in_cone(target.velocity, to_self, 90):
                    damage = int(damage * backstab_bonus)
                
                if random.random() < crit_chance:
                    damage = int(damage * 1.8)
            
            elif self.behavior_type == "berserker":
                # Bonus de rage
                rage_bonus = self.special_abilities.get("rage_damage_bonus", 0.0)
                if self.hp < self.max_hp * 0.5:
                    damage = int(damage * (1 + rage_bonus))
                
                # Lifesteal
                lifesteal = self.special_abilities.get("lifesteal", 0.0)
                if lifesteal > 0:
                    self.hp = min(self.hp + int(damage * lifesteal), self.max_hp)
            
            target.take_damage(damage)
        
        self.attack_cooldown = self.attack_cooldown_max
