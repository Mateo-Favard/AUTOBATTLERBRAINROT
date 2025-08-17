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
                 alpha_on_death: bool = True):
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
        """
        self.position = position
        self.display_mode = display_mode
        self.size_multiplier = size_multiplier
        self.offset_x = offset_x
        self.offset_y = offset_y
        self.rotation_enabled = rotation_enabled
        self.alpha_on_death = alpha_on_death

class WeaponSystem:
    """
    Système central de gestion des armes
    Gère le chargement, la mise en cache et l'affichage des armes
    """
    
    def __init__(self):
        # Cache des images d'armes chargées
        self._weapon_cache: Dict[str, pygame.Surface] = {}
        
        # Configurations par défaut pour chaque type d'unité
        self._default_configs = {
            # Unités de mêlée - armes toujours visibles
            "OrcWarrior": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.4, 8, 0),
            "OrcBerserker": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.6, 10, -2),
            "OrcWarlordRacial": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.8, 12, 0),
            "DwarfGuardian": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.3, 6, 0),
            
            # Unités à distance - armes plus grandes et visibles
            "DwarfCrossbowman": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.7, 10, -3),
            "DwarfBallista": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 2.0, 15, -5),
            "ElfRanger": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.8, 8, -2),
            
            # Unités de support - armes plus discrètes
            "ElfHealerRacial": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.COMBAT_ONLY, 1.2, 5, 0),
            
            # Unités génériques
            "Warrior": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.5, 5, 0),
            "Archer": WeaponConfig(WeaponPosition.RIGHT, WeaponDisplayMode.ALWAYS, 1.6, 8, -2),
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
        if config.rotation_enabled and hasattr(unit, 'facing'):
            import math
            angle = math.atan2(unit.facing.y, unit.facing.x) * 180 / math.pi
            result_surface = pygame.transform.rotate(result_surface, -angle)
        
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
    
    def clear_cache(self):
        """Vide le cache des armes (utile pour le rechargement à chaud)"""
        self._weapon_cache.clear()
    
    def preload_all_weapons(self):
        """Précharge toutes les armes configurées (optimisation)"""
        for unit_class_name in self._default_configs.keys():
            self.load_weapon_for_unit(unit_class_name)


# Instance globale du système d'armes
weapon_system = WeaponSystem()