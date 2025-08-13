# core/weapon_system.py
"""
Système modulaire de gestion des armes pour les unités
Permet un chargement et affichage cohérent des armes sans modifier chaque classe d'unité
"""

import pygame
import os
from typing import Optional, Dict, Tuple
from enum import Enum
from core.utils import Vector2

class WeaponPosition(Enum):
    """Positions possibles pour l'affichage de l'arme"""
    RIGHT = "right"
    LEFT = "left" 
    ABOVE = "above"
    BELOW = "below"
    CENTER = "center"

class WeaponDisplayMode(Enum):
    """Modes d'affichage de l'arme"""
    ALWAYS = "always"           # Toujours affichée
    COMBAT_ONLY = "combat_only" # Seulement en combat
    ON_ATTACK = "on_attack"     # Seulement lors d'attaques

class WeaponConfig:
    """Configuration d'affichage pour une arme spécifique"""
    
    def __init__(self, 
                 position: WeaponPosition = WeaponPosition.RIGHT,
                 display_mode: WeaponDisplayMode = WeaponDisplayMode.ALWAYS,
                 size_multiplier: float = 1,
                 offset_x: int = 1,
                 offset_y: int = 0,
                 rotation_enabled: bool = False,
                 alpha_on_death: bool = True,
                 attack_animation: bool = True):
        """
        Initialise la configuration d'une arme
        
        Args:
            position: Position relative à l'unité
            display_mode: Quand afficher l'arme
            size_multiplier: Multiplicateur de taille par rapport au rayon de l'unité
            offset_x: Décalage horizontal en pixels
            offset_y: Décalage vertical en pixels  
            rotation_enabled: Si l'arme doit suivre la direction de l'unité
            alpha_on_death: Si l'arme doit devenir transparente avec l'unité
            attack_animation: Si l'arme doit s'animer lors des attaques (mêlée uniquement)
        """
        self.position = position
        self.display_mode = display_mode
        self.size_multiplier = size_multiplier
        self.offset_x = offset_x
        self.offset_y = offset_y
        self.rotation_enabled = rotation_enabled
        self.alpha_on_death = alpha_on_death
        self.attack_animation = attack_animation

class WeaponSystem:
    """
    Système central de gestion des armes
    Gère le chargement, la mise en cache et l'affichage des armes
    """
    
    def __init__(self):
        # Cache des images d'armes chargées
        self._weapon_cache: Dict[str, pygame.Surface] = {}
        
        # Cache des animations d'attaque par unité
        self._attack_animations: Dict[int, dict] = {}
        
        # Configurations par défaut pour chaque type d'unité
        self._default_configs = {
            # Unités de mêlée - armes toujours visibles (collées au cercle) SANS rotation mais AVEC animation d'attaque
            "OrcWarrior": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.4, 0, 0, False, True, True),
            "OrcBerserker": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.6, 0, -2, False, True, True),
            "OrcWarlordRacial": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.8, 0, 0, False, True, True),
            "DwarfGuardian": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.3, 0, 0, False, True, True),
            
            # Unités à distance - armes plus grandes et visibles (collées au cercle) AVEC rotation vers l'ennemi mais SANS animation d'attaque
            "DwarfCrossbowman": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.7, 0, -3, True, True, False),
            "DwarfBallista": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 2.0, 0, -5, True, True, False),
            "ElfRanger": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.8, 0, -2, True, True, False),
            
            # Unités de support - armes plus discrètes (collées au cercle) SANS rotation mais AVEC animation d'attaque
            "ElfHealerRacial": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.COMBAT_ONLY, 1.2, 0, 0, False, True, True),
            
            # Unités génériques (collées au cercle) SANS rotation mais AVEC animation d'attaque
            "Warrior": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.5, 0, 0, False, True, True),
            "Archer": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.6, 0, -2, True, True, False),
        }
        
        # Configuration personnalisée par instance (pour override)
        self._custom_configs: Dict[str, WeaponConfig] = {}
    
    def load_weapon_for_unit(self, unit_class_name: str) -> Optional[pygame.Surface]:
        """
        Charge l'image d'arme pour une classe d'unité donnée
        Utilise un système de cache pour éviter les rechargements
        
        Args:
            unit_class_name: Nom de la classe de l'unité (ex: "OrcWarrior")
            
        Returns:
            Surface pygame de l'arme ou None si non trouvée
        """
        # Vérifier le cache d'abord
        if unit_class_name in self._weapon_cache:
            return self._weapon_cache[unit_class_name]
        
        # Construire le chemin du fichier d'arme
        weapon_folder_name = unit_class_name.upper()
        weapon_path = os.path.join("weapon", weapon_folder_name, "weapon.png")
        
        try:
            if os.path.exists(weapon_path):
                # Charger l'image
                weapon_surface = pygame.image.load(weapon_path).convert_alpha()
                
                # Mettre en cache
                self._weapon_cache[unit_class_name] = weapon_surface
                return weapon_surface
            else:
                print(f"[WeaponSystem] Arme non trouvée pour {unit_class_name} à {weapon_path}")
                # Mettre None en cache pour éviter de retenter
                self._weapon_cache[unit_class_name] = None
                return None
                
        except Exception as e:
            print(f"[WeaponSystem] Erreur lors du chargement de l'arme pour {unit_class_name}: {e}")
            self._weapon_cache[unit_class_name] = None
            return None
    
    def get_weapon_config(self, unit_class_name: str) -> WeaponConfig:
        """
        Récupère la configuration d'affichage pour une classe d'unité
        
        Args:
            unit_class_name: Nom de la classe de l'unité
            
        Returns:
            Configuration d'arme (par défaut si non spécifiée)
        """
        # Priorité aux configurations personnalisées
        if unit_class_name in self._custom_configs:
            return self._custom_configs[unit_class_name]
        
        # Sinon utiliser la configuration par défaut
        if unit_class_name in self._default_configs:
            return self._default_configs[unit_class_name]
        
        # Configuration générique par défaut
        return WeaponConfig()
    
    def set_custom_config(self, unit_class_name: str, config: WeaponConfig):
        """
        Définit une configuration personnalisée pour une classe d'unité
        Utile pour override temporaires ou personnalisations spéciales
        
        Args:
            unit_class_name: Nom de la classe
            config: Nouvelle configuration
        """
        self._custom_configs[unit_class_name] = config
    
    def should_display_weapon(self, unit, config: WeaponConfig) -> bool:
        """
        Détermine si l'arme doit être affichée selon le mode et l'état de l'unité
        
        Args:
            unit: Instance de l'unité
            config: Configuration d'affichage
            
        Returns:
            True si l'arme doit être affichée
        """
        if config.display_mode == WeaponDisplayMode.ALWAYS:
            return True
        elif config.display_mode == WeaponDisplayMode.COMBAT_ONLY:
            # En combat si a une cible ou en cooldown d'attaque
            return (hasattr(unit, 'target') and unit.target is not None) or \
                   (hasattr(unit, 'attack_cooldown') and unit.attack_cooldown > 0)
        elif config.display_mode == WeaponDisplayMode.ON_ATTACK:
            # Seulement lors de l'attaque
            return hasattr(unit, 'attack_cooldown') and unit.attack_cooldown > 0
        
        return False
    
    def calculate_weapon_position(self, unit_pos: Vector2, unit_radius: int, 
                                config: WeaponConfig, weapon_size: Tuple[int, int]) -> Tuple[int, int]:
        """
        Calcule la position d'affichage de l'arme selon la configuration
        
        Args:
            unit_pos: Position de l'unité
            unit_radius: Rayon de l'unité
            config: Configuration d'affichage
            weapon_size: Taille de l'arme (width, height)
            
        Returns:
            Position (x, y) pour l'affichage
        """
        weapon_w, weapon_h = weapon_size
        
        if config.position == WeaponPosition.RIGHT:
            x = int(unit_pos.x + unit_radius + config.offset_x)
            y = int(unit_pos.y - weapon_h // 2 + config.offset_y)
        elif config.position == WeaponPosition.LEFT:
            x = int(unit_pos.x - unit_radius - weapon_w - config.offset_x)
            y = int(unit_pos.y - weapon_h // 2 + config.offset_y)
        elif config.position == WeaponPosition.ABOVE:
            x = int(unit_pos.x - weapon_w // 2 + config.offset_x)
            y = int(unit_pos.y - unit_radius - weapon_h - config.offset_y)
        elif config.position == WeaponPosition.BELOW:
            x = int(unit_pos.x - weapon_w // 2 + config.offset_x)
            y = int(unit_pos.y + unit_radius + config.offset_y)
        else:  # CENTER
            x = int(unit_pos.x - weapon_w // 2 + config.offset_x)
            y = int(unit_pos.y - weapon_h // 2 + config.offset_y)
        
        return (x, y)
    
    def scale_weapon(self, weapon_surface: pygame.Surface, unit_radius: int, config: WeaponConfig) -> pygame.Surface:
        """
        Redimensionne l'arme selon la configuration et la taille de l'unité
        
        Args:
            weapon_surface: Surface originale de l'arme
            unit_radius: Rayon de l'unité
            config: Configuration avec le multiplicateur de taille
            
        Returns:
            Surface redimensionnée
        """
        weapon_size = int(unit_radius * config.size_multiplier)
        return pygame.transform.scale(weapon_surface, (weapon_size, weapon_size))
    
    def apply_weapon_effects(self, weapon_surface: pygame.Surface, unit, config: WeaponConfig) -> pygame.Surface:
        """
        Applique des effets visuels à l'arme (transparence, rotation, etc.)
        
        Args:
            weapon_surface: Surface de l'arme
            unit: Instance de l'unité
            config: Configuration d'affichage
            
        Returns:
            Surface avec effets appliqués
        """
        result_surface = weapon_surface.copy()
        
        # Effet de transparence pour les unités mortes
        if config.alpha_on_death and not unit.is_alive and hasattr(unit, 'fade_alpha'):
            if unit.fade_alpha < 255:
                # Créer une surface avec alpha
                alpha_surface = pygame.Surface(result_surface.get_size(), pygame.SRCALPHA)
                alpha_surface.fill((255, 255, 255, max(0, min(255, unit.fade_alpha))))
                temp_surface = result_surface.copy()
                temp_surface.blit(alpha_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
                result_surface = temp_surface
        
        # Rotation selon la direction de l'unité (optionnel)
        if config.rotation_enabled:
            import math
            
            # Priorité à la direction vers la cible si elle existe
            if hasattr(unit, 'target') and unit.target is not None and unit.target.is_alive:
                # Direction vers la cible
                direction = unit.target.pos - unit.pos
                if direction.length() > 0:
                    angle = math.atan2(direction.y, direction.x) * 180 / math.pi
                    result_surface = pygame.transform.rotate(result_surface, -angle)
            # Sinon utiliser la direction de déplacement
            elif hasattr(unit, 'facing') and unit.facing.length() > 0:
                angle = math.atan2(unit.facing.y, unit.facing.x) * 180 / math.pi
                result_surface = pygame.transform.rotate(result_surface, -angle)
            # Sinon utiliser la vélocité
            elif hasattr(unit, 'velocity') and unit.velocity.length() > 0.1:
                angle = math.atan2(unit.velocity.y, unit.velocity.x) * 180 / math.pi
                result_surface = pygame.transform.rotate(result_surface, -angle)
        
        # Animation d'attaque pour les unités de mêlée
        if config.attack_animation and hasattr(unit, 'id'):
            unit_id = id(unit)  # Utiliser l'ID de l'objet comme identifiant unique
            if self.is_attack_animation_active(unit_id):
                progress = self.get_attack_animation_progress(unit_id)
                
                # Animation de balayage : l'arme fait un arc vers l'avant puis revient
                import math
                # Angle de balayage (0 = position normale, 1 = balayage complet)
                sweep_angle = math.sin(progress * math.pi) * 30  # 30 degrés max
                
                # Appliquer la rotation d'animation
                result_surface = pygame.transform.rotate(result_surface, sweep_angle)
        
        return result_surface
    
    def draw_weapon(self, screen: pygame.Surface, unit, weapon_surface: pygame.Surface = None):
        """
        Dessine l'arme d'une unité avec tous les effets et positionnements
        Méthode principale à appeler depuis draw_specific_elements
        
        Args:
            screen: Surface d'affichage
            unit: Instance de l'unité
            weapon_surface: Surface d'arme (optionnel, sera chargée si None)
        """
        unit_class_name = unit.__class__.__name__
        
        # Charger l'arme si pas fournie
        if weapon_surface is None:
            weapon_surface = self.load_weapon_for_unit(unit_class_name)
        
        if weapon_surface is None:
            return  # Pas d'arme à afficher
        
        # Récupérer la configuration
        config = self.get_weapon_config(unit_class_name)
        
        # Vérifier si on doit afficher l'arme
        if not self.should_display_weapon(unit, config):
            return
        
        # Redimensionner l'arme
        scaled_weapon = self.scale_weapon(weapon_surface, unit.radius, config)
        
        # Appliquer les effets
        final_weapon = self.apply_weapon_effects(scaled_weapon, unit, config)
        
        # Calculer la position
        weapon_pos = self.calculate_weapon_position(
            unit.pos, unit.radius, config, final_weapon.get_size()
        )
        
        # Afficher l'arme
        screen.blit(final_weapon, weapon_pos)
    
    def trigger_attack_animation(self, unit, duration: int = 15):
        """
        Déclenche l'animation d'attaque pour une unité
        À appeler dans perform_attack des unités de mêlée
        
        Args:
            unit: Instance de l'unité
            duration: Durée de l'animation en frames
        """
        unit_id = id(unit)
        self.start_attack_animation(unit_id, duration)
    
    def update_weapon_animations(self):
        """
        Met à jour toutes les animations d'armes actives
        À appeler dans la boucle principale du jeu
        """
        for unit_id in list(self._attack_animations.keys()):
            self.update_attack_animation(unit_id)
    
    def start_attack_animation(self, unit_id: int, duration: int = 15):
        """
        Démarre l'animation d'attaque pour une unité
        
        Args:
            unit_id: ID unique de l'unité
            duration: Durée de l'animation en frames
        """
        self._attack_animations[unit_id] = {
            'frame': 0,
            'duration': duration,
            'active': True
        }
    
    def update_attack_animation(self, unit_id: int):
        """
        Met à jour l'animation d'attaque pour une unité
        
        Args:
            unit_id: ID unique de l'unité
        """
        if unit_id in self._attack_animations:
            anim = self._attack_animations[unit_id]
            anim['frame'] += 1
            if anim['frame'] >= anim['duration']:
                anim['active'] = False
    
    def get_attack_animation_progress(self, unit_id: int) -> float:
        """
        Récupère le progrès de l'animation d'attaque (0.0 à 1.0)
        
        Args:
            unit_id: ID unique de l'unité
            
        Returns:
            Progrès de l'animation (0.0 = début, 1.0 = fin)
        """
        if unit_id in self._attack_animations:
            anim = self._attack_animations[unit_id]
            if anim['active']:
                return anim['frame'] / anim['duration']
        return 0.0
    
    def is_attack_animation_active(self, unit_id: int) -> bool:
        """
        Vérifie si une animation d'attaque est active
        
        Args:
            unit_id: ID unique de l'unité
            
        Returns:
            True si l'animation est active
        """
        if unit_id in self._attack_animations:
            return self._attack_animations[unit_id]['active']
        return False
    
    def clear_cache(self):
        """Vide le cache des armes (utile pour le rechargement à chaud)"""
        self._weapon_cache.clear()
        self._attack_animations.clear()
    
    def preload_all_weapons(self):
        """Précharge toutes les armes configurées (optimisation)"""
        for unit_class_name in self._default_configs.keys():
            self.load_weapon_for_unit(unit_class_name)


# Instance globale du système d'armes
weapon_system = WeaponSystem()