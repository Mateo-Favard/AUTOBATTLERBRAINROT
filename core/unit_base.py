from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
import pygame
from enum import Enum
import random
import os
from core.sound import SoundManager
# Ajouter cet import en haut du fichier
from core.attack_animation import attack_animation_manager


# Import direct pour éviter les problèmes circulaires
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
    """Classe abstraite pour toutes les unités"""
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        self.pos = pos
        self.kingdom = kingdom
        self.unit_type = unit_type
        self.velocity = Vector2()
        self.facing = Vector2(1, 0)
        
        # Obtenir la race du royaume pour les stats et la couleur
        from core.race_manager import RaceManager
        race_type = RaceManager.get_kingdom_race(kingdom)
        
        # Charger les stats selon le nouveau système modulaire
        from core.config_manager import get_unit_stats_modular
        unit_stats = get_unit_stats_modular(unit_type.value, race_type)
        
        # Stats de base avec modificateurs raciaux déjà appliqués
        self.max_hp = int(unit_stats.get("max_hp", 100))
        self.damage = int(unit_stats.get("damage", 10))
        self.attack_range = unit_stats.get("attack_range", 50)
        self.attack_cooldown_max = int(unit_stats.get("attack_cooldown_max", 30))
        self.dash_speed = unit_stats.get("dash_speed", 5)
        self.radius = unit_stats.get("radius", 12)
        self.movement_cooldown_max = int(unit_stats.get("movement_cooldown_max", 20))
        self.temp_shield = int(unit_stats.get("temp_shield", 0))
        
        # État
        self.hp = self.max_hp
        self.attack_cooldown = 0
        self.movement_cooldown = 0
        self.hit_flash = 0
        self.fade_alpha = 255
        self.is_alive = True
        self.target: Optional["Unit"] = None
        self.shield_anim_timer = 0
        
        # Obtenir la couleur de la race au lieu du royaume
        if race_type:
            race_info = RaceManager.get_race_info(race_type)
            if race_info:
                race_color = race_info.get("color", [255, 255, 255])
                self.color = tuple(race_color) if isinstance(race_color, list) else race_color
            else:
                self.color = (200, 200, 200)  # Couleur par défaut
        else:
            # Couleur par défaut si pas de race
            self.color = (200, 200, 200)
        
        # Charger l'arme de l'unité - VERSION AMÉLIORÉE
        self.weapon_image = self.load_weapon_image()
    
    def apply_shield_visual(self, duration=30):
        """Déclenche l’animation visuelle de bouclier (durée en frames)."""
        self.shield_anim_timer = duration

    def load_weapon_image(self) -> Optional[pygame.Surface]:
        """Charge l'image de l'arme pour cette unité - VERSION AMÉLIORÉE"""
        try:
            # Construire le nom du dossier d'arme basé sur le nom de la classe de l'unité
            weapon_folder_name = self.__class__.__name__.upper()
            weapon_path = os.path.join("weapon", weapon_folder_name, "weapon.png")
            
            if os.path.exists(weapon_path):
                weapon_surface = pygame.image.load(weapon_path).convert_alpha()
                # Redimensionner l'arme pour qu'elle soit proportionnelle à la taille de l'unité
                weapon_size = int(self.radius * self.get_weapon_size_multiplier())
                weapon_surface = pygame.transform.scale(weapon_surface, (weapon_size, weapon_size))
                return weapon_surface
            else:
                print(f"Arme non trouvée pour {weapon_folder_name} à {weapon_path}")
                return None
        except Exception as e:
            print(f"Erreur lors du chargement de l'arme pour {self.__class__.__name__}: {e}")
            return None
    
    def get_weapon_size_multiplier(self) -> float:
        """Retourne le multiplicateur de taille pour l'arme - PEUT ÊTRE OVERRIDÉ"""
        return 1.5  # Valeur par défaut
    
    def get_weapon_offset(self) -> Tuple[int, int]:
        """Retourne le décalage de position pour l'arme - PEUT ÊTRE OVERRIDÉ"""
        return (5, 0)  # (offset_x, offset_y) par défaut
    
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
        """Prendre des dégâts"""
        self.hp -= damage
        self.hit_flash = 10
        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False
        
        shield = getattr(self, "temp_shield", 0)
        if shield > 0 and damage > 0:
            absorbed = min(damage, shield)
            # consommer le bouclier
            self.temp_shield = shield - absorbed
            damage -= absorbed
            # (optionnel) petit feedback: clignotement / son, etc.

         # Anti-spam: max 1 son / 80 ms par unité
        now = pygame.time.get_ticks()
        SoundManager.play_hit()
        self._last_hit_snd = now
    
    def update(self, all_units: List["Unit"], arena_bounds: Tuple[float, float, float, float], projectiles: List):
        """Mise à jour générique de l'unité"""
        # Import des constantes ici pour éviter les imports circulaires
        from config.settings import DASH_FRICTION_FAST, DASH_FRICTION_MID, DASH_FRICTION_SLOW, STOP_EPS, BOUNCE_FACTOR
        
        if not self.is_alive:
            self.fade_alpha -= 8
            return self.fade_alpha > 0
        
        # Cooldowns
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
        
        # Comportement spécifique
        target_distance = (self.pos - self.target.pos).length()
        self.update_behavior(target_distance)
        
        # Attaque si possible
        if self.attack_cooldown == 0 and target_distance <= self.attack_range and self.can_attack(self.target):
            self.perform_attack(self.target, projectiles)
        
        # Mise à jour physique
        self.pos = self.pos + self.velocity
        
        # Friction
        speed = self.velocity.length()
        if speed > 8:
            self.velocity = self.velocity * DASH_FRICTION_FAST
        elif speed > 3:
            self.velocity = self.velocity * DASH_FRICTION_MID
        else:
            self.velocity = self.velocity * DASH_FRICTION_SLOW
        
        if speed < STOP_EPS:
            self.velocity = Vector2()
        
        # Collisions avec les murs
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
        """Dash vers une position"""
        direction = (target_pos - self.pos).normalized()
        self.velocity = direction * (self.dash_speed * random.uniform(0.95, 1.05))
        self.facing = direction
    
    def dash_away_from(self, threat_pos: Vector2):
        """Dash pour s'éloigner d'une menace"""
        direction = (self.pos - threat_pos).normalized()
        lateral = Vector2(-direction.y, direction.x) * random.uniform(-0.4, 0.4)
        escape_direction = (direction + lateral).normalized()
        self.velocity = escape_direction * (self.dash_speed * 1.2)
        self.facing = escape_direction
    
    def resolve_collision(self, other: "Unit"):
        """Résolution des collisions physiques"""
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
            
            self.pos = self.pos + separation
            other.pos = other.pos - separation
            
            # Rebond simple
            relative_velocity = self.velocity - other.velocity
            speed_normal = relative_velocity.x * normal.x + relative_velocity.y * normal.y
            
            if speed_normal < 0:
                restitution = 0.3
                impulse = -(1 + restitution) * speed_normal * 0.5
                impulse_vector = normal * impulse
                
                self.velocity = self.velocity + impulse_vector
                other.velocity = other.velocity - impulse_vector
    
    def draw(self, screen: pygame.Surface, hp_font: pygame.font.Font):
        """Dessin de l'unité avec ombres et effets"""
        from config.settings import WHITE, SHADOW_COLOR
        
        if not self.is_alive and self.fade_alpha <= 0:
            return
        
        pos_int = (int(self.pos.x), int(self.pos.y))
        
        # Ombre
        shadow_pos = (pos_int[0] + 2, pos_int[1] + 2)
        pygame.draw.circle(screen, SHADOW_COLOR, shadow_pos, self.radius)
        
        # Couleur avec clignotement
        color = self.color
        if self.hit_flash > 0 and (self.hit_flash % 4) < 2:
            color = (255, 255, 255)
        
        # Si un bouclier est actif, dessiner une petite barre bleue au-dessus
        max_shield = getattr(self, "max_temp_shield", 0)
        cur_shield = getattr(self, "temp_shield", 0)
        if max_shield and cur_shield > 0:
            bar_w = 30
            bar_h = 3
            x = int(self.pos.x) - bar_w // 2
            y = int(self.pos.y) - self.radius - 10  # juste au-dessus de la barre de vie
            # fond
            pygame.draw.rect(screen, (30, 30, 60), (x, y, bar_w, bar_h))
            # valeur
            fill_w = int(bar_w * (cur_shield / max_shield))
            if fill_w > 0:
                pygame.draw.rect(screen, (80, 160, 255), (x, y, fill_w, bar_h))
        
        if self.shield_anim_timer > 0:
            # Rayon légèrement plus grand que le cercle de l’unité
            radius = self.radius + 8
            alpha = int(150 * (self.shield_anim_timer / 30))  # effet fade-out
            color = (80, 160, 255, alpha)  # bleu clair semi-transparent

            # Surface pour alpha
            surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
            pygame.draw.circle(surf, color, (radius, radius), radius, width=3)
            screen.blit(surf, (int(self.pos.x - radius), int(self.pos.y - radius)))

            self.shield_anim_timer -= 1
            
        # Corps de l'unité
        if not self.is_alive:
            # Surface avec alpha pour les morts
            surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*color, max(0, min(255, self.fade_alpha))), 
                             (self.radius, self.radius), self.radius)
            screen.blit(surf, (pos_int[0] - self.radius, pos_int[1] - self.radius))
        else:
            pygame.draw.circle(screen, color, pos_int, self.radius)
        
        # Contour blanc
        pygame.draw.circle(screen, WHITE, pos_int, self.radius, 2)
        
        # Éléments spécifiques par type
        self.draw_specific_elements(screen, pos_int)
        
        # PV avec police lisible
        if self.is_alive:
            hp_text = hp_font.render(str(self.hp), True, WHITE)
            hp_rect = hp_text.get_rect(center=pos_int)
            screen.blit(hp_text, hp_rect)
    
    def draw_specific_elements(self, screen: pygame.Surface, pos_int: Tuple[int, int]):
        """Éléments de dessin spécifiques à chaque type d'unité"""
        # Afficher l'arme si elle existe - VERSION AMÉLIORÉE
        if self.weapon_image:
            offset_x, offset_y = self.get_weapon_offset()
            
            # Position de l'arme
            weapon_x = pos_int[0] + self.radius + offset_x
            weapon_y = pos_int[1] - self.weapon_image.get_height() // 2 + offset_y
            
            # Appliquer l'alpha si l'unité est en train de mourir
            if not self.is_alive and self.fade_alpha < 255:
                # Créer une surface temporaire avec alpha
                temp_surface = pygame.Surface(self.weapon_image.get_size(), pygame.SRCALPHA)
                temp_surface.blit(self.weapon_image, (0, 0))
                # Appliquer l'alpha
                alpha_surface = pygame.Surface(self.weapon_image.get_size(), pygame.SRCALPHA)
                alpha_surface.fill((255, 255, 255, max(0, min(255, self.fade_alpha))))
                temp_surface.blit(alpha_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                screen.blit(temp_surface, (weapon_x, weapon_y))
            else:
                screen.blit(self.weapon_image, (weapon_x, weapon_y))
