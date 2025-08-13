# core/unit_base.py - Version mise à jour avec le système d'armes modulaire

from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
import pygame
from enum import Enum
import random
import os

# Import du nouveau système d'armes
from core.weapon_system import weapon_system
from core.attack_animation import attack_animation_manager
from core.utils import Vector2, get_unit_stats, load_stats

class Kingdom(Enum):
    LEFT = "LEFT"
    RIGHT = "RIGHT"

class UnitType(Enum):
    WARRIOR = "WARRIOR"
    ARCHER = "ARCHER"
    ASSASSIN = "ASSASSIN"
    WARLORD = "WARLORD"    # Spécial Orcs
    HEALER = "HEALER"   

class Unit(ABC):
    """
    Classe abstraite pour toutes les unités avec système d'armes modulaire intégré
    
    Cette classe fournit maintenant un système d'armes standardisé qui permet à chaque
    sous-classe d'avoir automatiquement son arme affichée selon sa configuration,
    sans avoir besoin de réécrire le code d'affichage.
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        self.pos = pos
        self.kingdom = kingdom
        self.unit_type = unit_type
        self.velocity = Vector2()
        self.facing = Vector2(1, 0)
        
        # Charger les stats avec modificateurs du royaume
        unit_stats = get_unit_stats(unit_type.value, kingdom.value)
        kingdom_data = load_stats()["kingdoms"][kingdom.value]
        
        # Stats de base avec modificateurs
        self.max_hp = unit_stats["max_hp"]
        self.damage = unit_stats["damage"]
        self.attack_range = unit_stats["attack_range"]
        self.attack_cooldown_max = unit_stats["attack_cooldown_max"]
        self.dash_speed = unit_stats["dash_speed"]
        self.radius = unit_stats["radius"]
        self.movement_cooldown_max = unit_stats["movement_cooldown_max"]
        
        # État de l'unité
        self.hp = self.max_hp
        self.attack_cooldown = 0
        self.movement_cooldown = 0
        self.hit_flash = 0
        self.fade_alpha = 255
        self.is_alive = True
        self.target: Optional["Unit"] = None
        self.color = tuple(kingdom_data["color"])
        
        # Chargement automatique de l'arme via le système modulaire
        self.weapon_image = self._load_weapon_via_system()
    
    def _load_weapon_via_system(self) -> Optional[pygame.Surface]:
        """
        Charge l'arme de l'unité via le système d'armes modulaire
        Cette méthode remplace l'ancienne load_weapon_image pour une approche centralisée
        """
        return weapon_system.load_weapon_for_unit(self.__class__.__name__)
    
    def get_weapon_config(self):
        """
        Permet aux sous-classes d'override la configuration d'arme si nécessaire
        Par défaut, utilise la configuration du système d'armes
        """
        return weapon_system.get_weapon_config(self.__class__.__name__)
    
    @abstractmethod
    def get_target(self, all_units: List["Unit"]) -> Optional["Unit"]:
        """Méthode abstraite pour la sélection de cible"""
        pass
    
    @abstractmethod
    def update_behavior(self, target_distance: float):
        """Méthode abstraite pour le comportement spécifique"""
        pass
    
    @abstractmethod
    def can_attack(self, target: "Unit") -> bool:
        """Méthode abstraite pour vérifier si l'unité peut attaquer"""
        pass
    
    @abstractmethod
    def perform_attack(self, target: "Unit", projectiles: List):
        """Méthode abstraite pour effectuer l'attaque avec animation"""
        pass

    def take_damage(self, damage: int):
        """
        Prendre des dégâts avec effet visuel
        Cette méthode peut être overridée pour des effets spéciaux (résistances, etc.)
        """
        self.hp -= damage
        self.hit_flash = 10
        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False
    
    def update(self, all_units: List["Unit"], arena_bounds: Tuple[float, float, float, float], projectiles: List):
        """
        Mise à jour générique de l'unité
        Cette méthode gère la logique commune à toutes les unités
        """
        # Import des constantes ici pour éviter les imports circulaires
        from config.settings import DASH_FRICTION_FAST, DASH_FRICTION_MID, DASH_FRICTION_SLOW, STOP_EPS, BOUNCE_FACTOR
        
        if not self.is_alive:
            self.fade_alpha -= 8
            return self.fade_alpha > 0
        
        # Gestion des cooldowns
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.movement_cooldown > 0:
            self.movement_cooldown -= 1
        if self.hit_flash > 0:
            self.hit_flash -= 1
        
        # Sélection de cible
        if not self.target or not self.target.is_alive:
            self.target = self.get_target(all_units)
        
        if not self.target:
            return True
        
        # Comportement spécifique à la sous-classe
        target_distance = (self.pos - self.target.pos).length()
        self.update_behavior(target_distance)
        
        # Mise à jour de la direction de regard
        if self.target:
            direction_to_target = (self.target.pos - self.pos).normalized()
            # Mise à jour progressive de la direction pour un mouvement plus naturel
            self.facing = self.facing * 0.8 + direction_to_target * 0.2
            self.facing = self.facing.normalized()
        
        # Attaque si possible
        if self.attack_cooldown == 0 and target_distance <= self.attack_range and self.can_attack(self.target):
            self.perform_attack(self.target, projectiles)
        
        # Mise à jour physique
        self.pos = self.pos + self.velocity
        
        # Application de la friction selon la vitesse
        speed = self.velocity.length()
        if speed > 8:
            self.velocity = self.velocity * DASH_FRICTION_FAST
        elif speed > 3:
            self.velocity = self.velocity * DASH_FRICTION_MID
        else:
            self.velocity = self.velocity * DASH_FRICTION_SLOW
        
        if speed < STOP_EPS:
            self.velocity = Vector2()
        
        # Gestion des collisions avec les murs de l'arène
        left, top, right, bottom = arena_bounds
        if self.pos.x - self.radius < left:
            self.pos.x = left + self.radius
            self.velocity.x = abs(self.velocity.x) * BOUNCE_FACTOR
        elif self.pos.x + self.radius > right:
            self.pos.x = right - self.radius
            self.velocity.x = -abs(self.velocity.x) * BOUNCE_FACTOR
        
        if self.pos.y - self.radius < top:
            self.pos.y = top + self.radius
            self.velocity.y = abs(self.velocity.y) * BOUNCE_FACTOR
        elif self.pos.y + self.radius > bottom:
            self.pos.y = bottom - self.radius
            self.velocity.y = -abs(self.velocity.y) * BOUNCE_FACTOR
        
        return True
    
    def dash_towards(self, target_pos: Vector2):
        """
        Effectue un dash vers une position cible
        Inclut une petite variation aléatoire pour rendre le mouvement plus naturel
        """
        direction = (target_pos - self.pos).normalized()
        self.velocity = direction * (self.dash_speed * random.uniform(0.95, 1.05))
        self.facing = direction
    
    def dash_away_from(self, threat_pos: Vector2):
        """
        Effectue un dash pour s'éloigner d'une menace
        Ajoute un mouvement latéral pour éviter les poursuites directes
        """
        direction = (self.pos - threat_pos).normalized()
        lateral = Vector2(-direction.y, direction.x) * random.uniform(-0.4, 0.4)
        escape_direction = (direction + lateral).normalized()
        self.velocity = escape_direction * (self.dash_speed * 1.2)
        self.facing = escape_direction
    
    def resolve_collision(self, other: "Unit"):
        """
        Résolution des collisions physiques entre unités
        Utilise un système de séparation et de rebond pour un gameplay fluide
        """
        if not (self.is_alive and other.is_alive):
            return
        
        direction = self.pos - other.pos
        distance = direction.length()
        min_distance = self.radius + other.radius
        
        if distance == 0:
            direction = Vector2(1, 0)
            distance = 1
        
        if distance < min_distance:
            overlap = min_distance - distance
            normal = direction * (1.0 / distance)
            separation = normal * (overlap * 0.6)
            
            # Séparation des unités
            self.pos = self.pos + separation
            other.pos = other.pos - separation
            
            # Calcul du rebond
            relative_velocity = self.velocity - other.velocity
            speed_normal = relative_velocity.x * normal.x + relative_velocity.y * normal.y
            
            if speed_normal < 0:
                restitution = 0.3
                impulse = -(1 + restitution) * speed_normal * 0.5
                impulse_vector = normal * impulse
                
                self.velocity = self.velocity + impulse_vector
                other.velocity = other.velocity - impulse_vector
    
    def draw(self, screen: pygame.Surface, hp_font: pygame.font.Font):
        """
        Méthode de dessin principale de l'unité
        Gère l'affichage du corps, des effets visuels et délègue l'arme au système modulaire
        """
        from config.settings import WHITE, SHADOW_COLOR
        
        if not self.is_alive and self.fade_alpha <= 0:
            return
        
        pos_int = (int(self.pos.x), int(self.pos.y))
        
        # Affichage de l'ombre pour donner de la profondeur
        shadow_pos = (pos_int[0] + 2, pos_int[1] + 2)
        pygame.draw.circle(screen, SHADOW_COLOR, shadow_pos, self.radius)
        
        # Couleur avec effet de clignotement lors des dégâts
        color = self.color
        if self.hit_flash > 0 and (self.hit_flash % 4) < 2:
            color = (255, 255, 255)
        
        # Corps de l'unité avec gestion de la transparence pour les morts
        if not self.is_alive:
            # Surface avec alpha pour les unités mortes
            surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*color, max(0, min(255, self.fade_alpha))), 
                             (self.radius, self.radius), self.radius)
            screen.blit(surf, (pos_int[0] - self.radius, pos_int[1] - self.radius))
        else:
            pygame.draw.circle(screen, color, pos_int, self.radius)
        
        # Contour blanc pour délimiter l'unité
        pygame.draw.circle(screen, WHITE, pos_int, self.radius, 2)
        
        # Éléments spécifiques à la sous-classe (effets visuels, etc.)
        self.draw_specific_elements(screen, pos_int)
        
        # Affichage de l'arme via le système modulaire
        self.draw_weapon(screen)
        
        # Barre de vie avec police lisible
        if self.is_alive:
            hp_text = hp_font.render(str(self.hp), True, WHITE)
            hp_rect = hp_text.get_rect(center=pos_int)
            screen.blit(hp_text, hp_rect)
    
    def draw_weapon(self, screen: pygame.Surface):
        """
        Affiche l'arme de l'unité via le système modulaire
        Cette méthode peut être overridée si une unité a besoin d'un comportement spécial
        """
        weapon_system.draw_weapon(screen, self, self.weapon_image)
    
    def draw_specific_elements(self, screen: pygame.Surface, pos_int: Tuple[int, int]):
        """
        Méthode abstraite pour les éléments visuels spécifiques à chaque type d'unité
        
        Cette méthode doit être implémentée par les sous-classes pour ajouter :
        - Effets visuels spéciaux (auras, particules, etc.)
        - Indicateurs d'état (rage, formation, précision, etc.)
        - Éléments décoratifs propres au type d'unité
        
        IMPORTANT : Cette méthode ne doit PLUS gérer l'affichage de l'arme,
        qui est maintenant géré automatiquement par draw_weapon()
        
        Args:
            screen: Surface d'affichage pygame
            pos_int: Position entière de l'unité (x, y)
        """
        pass  # Implémentation par défaut vide
    
    def customize_weapon_config(self, **kwargs):
        """
        Permet de personnaliser la configuration d'arme pour cette instance spécifique
        
        Exemples d'utilisation :
        - unit.customize_weapon_config(position=WeaponPosition.LEFT)
        - unit.customize_weapon_config(size_multiplier=2.0, display_mode=WeaponDisplayMode.COMBAT_ONLY)
        
        Args:
            **kwargs: Arguments de configuration (voir WeaponConfig)
        """
        from core.weapon_system import WeaponConfig
        
        current_config = self.get_weapon_config()
        
        # Créer une nouvelle configuration avec les modifications
        new_config = WeaponConfig(
            position=kwargs.get('position', current_config.position),
            display_mode=kwargs.get('display_mode', current_config.display_mode),
            size_multiplier=kwargs.get('size_multiplier', current_config.size_multiplier),
            offset_x=kwargs.get('offset_x', current_config.offset_x),
            offset_y=kwargs.get('offset_y', current_config.offset_y),
            rotation_enabled=kwargs.get('rotation_enabled', current_config.rotation_enabled),
            alpha_on_death=kwargs.get('alpha_on_death', current_config.alpha_on_death)
        )
        
        # Appliquer la configuration personnalisée
        weapon_system.set_custom_config(self.__class__.__name__, new_config)
    
    def reload_weapon(self):
        """
        Recharge l'arme de l'unité (utile pour le hot-reload pendant le développement)
        """
        weapon_system.clear_cache()
        self.weapon_image = self._load_weapon_via_system()
    
    def has_weapon(self) -> bool:
        """
        Vérifie si l'unité a une arme chargée
        
        Returns:
            True si l'unité a une arme, False sinon
        """
        return self.weapon_image is not None
    
    def __repr__(self):
        """Représentation textuelle pour le debug"""
        return f"{self.__class__.__name__}(pos={self.pos}, hp={self.hp}/{self.max_hp}, kingdom={self.kingdom.value})"