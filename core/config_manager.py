"""
Gestionnaire de configuration modulaire
Chaque race a son propre fichier de configuration
"""
import json
import os
from typing import Dict, Any, Optional
from core.enums import RaceType


class ConfigManager:
    """Gestionnaire centralisé des configurations modulaires"""
    
    _race_configs: Dict[RaceType, Dict] = {}
    _game_config: Dict = {}
    _loaded = False
    
    @classmethod
    def load_all_configs(cls):
        """Charge toutes les configurations (jeu + races)"""
        if cls._loaded:
            return
        
        # Charger config générale du jeu
        cls._load_game_config()
        
        # Charger configs de toutes les races
        cls._load_race_configs()
        
        cls._loaded = True
        print("✅ Configurations modulaires chargées")
    
    @classmethod
    def _load_game_config(cls):
        """Charge la configuration générale du jeu"""
        config_path = "config/game_config.json"
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                cls._game_config = json.load(f)
                print(f"📊 Config jeu chargée: {config_path}")
        except FileNotFoundError:
            print(f"⚠️ Config jeu non trouvée: {config_path}")
            cls._game_config = {}
    
    @classmethod
    def _load_race_configs(cls):
        """Charge les configurations de toutes les races"""
        race_configs = {
            RaceType.ORC: "races/orcs/orc_config.json",
            RaceType.ELF: "races/elves/elf_config.json",
            RaceType.DWARF: "races/dwarfs/dwarf_config.json",
            RaceType.HUMAN: "races/humans/human_config.json",
            RaceType.MAGMA: 'races/magma_tribe/magma_tribe_config.json'
        }
        
        for race_type, config_path in race_configs.items():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    cls._race_configs[race_type] = json.load(f)
                    race_name = cls._race_configs[race_type].get("race_info", {}).get("name", race_type.value)
                    print(f"🎭 Config race chargée: {race_name} ({config_path})")
            except FileNotFoundError:
                print(f"⚠️ Config race non trouvée: {config_path}")
                cls._race_configs[race_type] = {}
    
    @classmethod
    def get_race_config(cls, race_type: RaceType) -> Dict:
        """Retourne la configuration complète d'une race"""
        cls.load_all_configs()
        return cls._race_configs.get(race_type, {})
    
    @classmethod
    def get_race_info(cls, race_type: RaceType) -> Dict:
        """Retourne les infos de base d'une race (nom, couleur, description)"""
        race_config = cls.get_race_config(race_type)
        return race_config.get("race_info", {})
    
    @classmethod
    def get_race_unit_stats(cls, race_type: RaceType, unit_type: str) -> Dict:
        """Retourne les stats de base d'une unité pour une race"""
        # Charger les configs si pas déjà fait
        cls.load_all_configs()
        
        race_config = cls.get_race_config(race_type)
        
        # Chercher d'abord dans les unités spécifiques de la race
        race_units = race_config.get("base_units", {})
        if unit_type in race_units:
            return race_units[unit_type].copy()
        
        # Sinon, chercher dans les unités génériques
        generic_units = cls._game_config.get("generic_units", {})
        if unit_type in generic_units:
            return generic_units[unit_type].copy()
        
        # Si toujours pas trouvé, fournir des stats par défaut
        print(f"⚠️ Stats pour {unit_type} non trouvées - utilisation des valeurs par défaut")
        return {
            "max_hp": 100,
            "damage": 20,
            "attack_range": 50,
            "attack_cooldown_max": 30,
            "dash_speed": 5,
            "radius": 12,
            "movement_cooldown_max": 20
        }
    
    @classmethod
    def get_race_modifiers(cls, race_type: RaceType, unit_type: str) -> Dict:
        """Retourne les modificateurs raciaux pour un type d'unité"""
        race_config = cls.get_race_config(race_type)
        modifiers = race_config.get("unit_modifiers", {})
        return modifiers.get(unit_type, {})
    
    @classmethod
    def get_race_compositions(cls, race_type: RaceType) -> Dict:
        """Retourne les compositions d'armée d'une race"""
        race_config = cls.get_race_config(race_type)
        return race_config.get("army_compositions", {})
    
    @classmethod
    def get_race_formations(cls, race_type: RaceType) -> Dict:
        """Retourne les formations par stance d'une race"""
        race_config = cls.get_race_config(race_type)
        return race_config.get("formations", {})
    
    @classmethod
    def get_game_setting(cls, setting_name: str, default_value=None):
        """Retourne un paramètre général du jeu"""
        cls.load_all_configs()
        return cls._game_config.get("game_settings", {}).get(setting_name, default_value)
    
    @classmethod
    def get_kingdom_race_assignments(cls) -> Dict:
        """Retourne les assignations royaume->race par défaut"""
        cls.load_all_configs()
        return cls._game_config.get("kingdom_race_assignments", {})
    
    @classmethod
    def reload_configs(cls):
        """Recharge toutes les configurations"""
        cls._race_configs.clear()
        cls._game_config.clear()
        cls._loaded = False
        cls.load_all_configs()
        print("🔄 Configurations rechargées")
    
    @classmethod
    def get_all_race_types(cls) -> list:
        """Retourne tous les types de races configurés"""
        cls.load_all_configs()
        return list(cls._race_configs.keys())
    
    @classmethod
    def is_race_configured(cls, race_type: RaceType) -> bool:
        """Vérifie si une race est configurée"""
        cls.load_all_configs()
        return race_type in cls._race_configs and bool(cls._race_configs[race_type])
    
    @classmethod
    def get_config_status(cls):
        """Affiche l'état des configurations"""
        cls.load_all_configs()
        
        print("=" * 50)
        print("📊 ÉTAT DES CONFIGURATIONS MODULAIRES")
        print("=" * 50)
        
        print(f"🎮 Configuration jeu: {'✅ Chargée' if cls._game_config else '❌ Manquante'}")
        
        print(f"\n🎭 Configurations raciales ({len(cls._race_configs)}):")
        for race_type, config in cls._race_configs.items():
            if config:
                race_name = config.get("race_info", {}).get("name", "Sans nom")
                unit_count = len(config.get("base_units", {}))
                composition_count = len(config.get("army_compositions", {}))
                print(f"   ✅ {race_type.value}: {race_name} ({unit_count} unités, {composition_count} compositions)")
            else:
                print(f"   ❌ {race_type.value}: Configuration manquante")
        
        print("=" * 50)


def get_unit_stats_modular(unit_type: str, race_type: Optional[RaceType]) -> Dict:
    """
    Version modulaire de get_unit_stats
    Remplace l'ancienne fonction qui utilisait stats.json centralisé
    """
    # Si pas de race, utiliser les stats génériques
    if not race_type:
        ConfigManager.load_all_configs()
        generic_units = ConfigManager._game_config.get("generic_units", {})
        if unit_type in generic_units:
            return generic_units[unit_type].copy()
        return {
            "max_hp": 100, "damage": 20, "attack_range": 50,
            "attack_cooldown_max": 30, "dash_speed": 5, "radius": 12,
            "movement_cooldown_max": 20
        }
    
    # Obtenir stats de base
    base_stats = ConfigManager.get_race_unit_stats(race_type, unit_type)
    
    # Appliquer modificateurs raciaux
    modifiers = ConfigManager.get_race_modifiers(race_type, unit_type)
    
    # Calculer stats finales
    final_stats = base_stats.copy()
    for stat_name, modifier in modifiers.items():
        if stat_name in final_stats:
            if isinstance(final_stats[stat_name], (int, float)):
                final_stats[stat_name] = final_stats[stat_name] * modifier
    
    # Appliquer modificateurs globaux de balance
    balance_settings = ConfigManager._game_config.get("balance_settings", {})
    
    # Vitesse globale
    speed_modifier = balance_settings.get("unit_speed_global", 1.0)
    if "dash_speed" in final_stats:
        final_stats["dash_speed"] *= speed_modifier
    
    # Cooldowns globaux (plus lent = cooldowns plus longs)
    attack_cd_modifier = balance_settings.get("attack_cooldown_global", 1.0)
    movement_cd_modifier = balance_settings.get("movement_cooldown_global", 1.0)
    
    if "attack_cooldown_max" in final_stats:
        final_stats["attack_cooldown_max"] = int(final_stats["attack_cooldown_max"] * attack_cd_modifier)
    if "movement_cooldown_max" in final_stats:
        final_stats["movement_cooldown_max"] = int(final_stats["movement_cooldown_max"] * movement_cd_modifier)
    
    # Dégâts et HP globaux
    damage_modifier = balance_settings.get("damage_global", 1.0)
    hp_modifier = balance_settings.get("hp_global", 1.0)
    
    if "damage" in final_stats:
        final_stats["damage"] = int(final_stats["damage"] * damage_modifier)
    if "max_hp" in final_stats:
        final_stats["max_hp"] = int(final_stats["max_hp"] * hp_modifier)
    
    # Stats de soin si applicable
    if "heal_amount" in final_stats:
        final_stats["heal_amount"] = int(final_stats["heal_amount"] * hp_modifier)
    
    return final_stats
