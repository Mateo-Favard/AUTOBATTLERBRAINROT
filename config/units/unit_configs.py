"""
Configuration centralisée pour toutes les unités
Facilite l'ajout de nouvelles unités sans toucher au code
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any

@dataclass
class WeaponConfig:
    """Configuration d'une arme"""
    image_path: str
    offset_x: int = 0
    offset_y: int = 0
    scale: float = 1.0
    rotation: float = 0.0
    animation_duration: int = 15

@dataclass
class UnitConfig:
    """Configuration complète d'une unité"""
    # Stats de base
    hp: int
    damage: int
    attack_range: float
    attack_cooldown: int
    movement_cooldown: int
    dash_speed: float
    
    # Visuels
    color: tuple
    radius: int = 12
    weapon: Optional[WeaponConfig] = None
    
    # Comportement
    behavior_type: str = "standard"  # standard, healer, tank, assassin, etc.
    special_abilities: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.special_abilities is None:
            self.special_abilities = {}

# Configurations des armes par défaut
WEAPON_CONFIGS = {
    "sword": WeaponConfig("assets/weapons/sword.png", offset_x=5, offset_y=0),
    "bow": WeaponConfig("assets/weapons/bow.png", offset_x=8, offset_y=0),
    "dagger": WeaponConfig("assets/weapons/dagger.png", offset_x=3, offset_y=0, scale=0.8),
    "staff": WeaponConfig("assets/weapons/staff.png", offset_x=10, offset_y=0),
    "axe": WeaponConfig("assets/weapons/axe.png", offset_x=7, offset_y=0, scale=1.2),
    "spear": WeaponConfig("assets/weapons/spear.png", offset_x=12, offset_y=0),
}

# Configurations des unités par type et royaume
UNIT_CONFIGS = {
    # Unités communes (utilisées par tous les royaumes)
    "WARRIOR": {
        "CRUSADE": UnitConfig(
            hp=150, damage=18, attack_range=45, attack_cooldown=30,
            movement_cooldown=25, dash_speed=6,
            color=(200, 180, 140),
            weapon=WEAPON_CONFIGS["sword"],
            behavior_type="tank"
        ),
        "DRAGONBORN": UnitConfig(
            hp=180, damage=20, attack_range=45, attack_cooldown=32,
            movement_cooldown=28, dash_speed=5.5,
            color=(150, 50, 50),
            weapon=WEAPON_CONFIGS["axe"],
            behavior_type="tank"
        ),
        "ELVEN": UnitConfig(
            hp=120, damage=16, attack_range=45, attack_cooldown=25,
            movement_cooldown=20, dash_speed=7,
            color=(100, 180, 100),
            weapon=WEAPON_CONFIGS["sword"],
            behavior_type="balanced"
        ),
        "DIVINITY": UnitConfig(
            hp=140, damage=17, attack_range=45, attack_cooldown=28,
            movement_cooldown=22, dash_speed=6.5,
            color=(255, 220, 100),
            weapon=WEAPON_CONFIGS["sword"],
            behavior_type="balanced"
        ),
    },
    
    "ARCHER": {
        "CRUSADE": UnitConfig(
            hp=80, damage=15, attack_range=150, attack_cooldown=35,
            movement_cooldown=20, dash_speed=5,
            color=(180, 160, 120),
            weapon=WEAPON_CONFIGS["bow"],
            behavior_type="ranged"
        ),
        "DRAGONBORN": UnitConfig(
            hp=90, damage=17, attack_range=140, attack_cooldown=38,
            movement_cooldown=22, dash_speed=4.5,
            color=(120, 40, 40),
            weapon=WEAPON_CONFIGS["bow"],
            behavior_type="ranged"
        ),
        "ELVEN": UnitConfig(
            hp=70, damage=14, attack_range=170, attack_cooldown=30,
            movement_cooldown=18, dash_speed=6,
            color=(80, 150, 80),
            weapon=WEAPON_CONFIGS["bow"],
            behavior_type="ranged",
            special_abilities={"precision": 0.9}  # 90% de précision
        ),
        "DIVINITY": UnitConfig(
            hp=75, damage=13, attack_range=160, attack_cooldown=32,
            movement_cooldown=20, dash_speed=5.5,
            color=(220, 200, 80),
            weapon=WEAPON_CONFIGS["bow"],
            behavior_type="ranged"
        ),
    },
    
    "ASSASSIN": {
        "CRUSADE": UnitConfig(
            hp=70, damage=25, attack_range=40, attack_cooldown=20,
            movement_cooldown=15, dash_speed=8,
            color=(150, 130, 100),
            weapon=WEAPON_CONFIGS["dagger"],
            behavior_type="assassin",
            special_abilities={"crit_chance": 0.25, "backstab_bonus": 1.4}
        ),
        "DRAGONBORN": UnitConfig(
            hp=80, damage=28, attack_range=40, attack_cooldown=22,
            movement_cooldown=17, dash_speed=7.5,
            color=(100, 30, 30),
            weapon=WEAPON_CONFIGS["dagger"],
            behavior_type="assassin",
            special_abilities={"crit_chance": 0.3, "backstab_bonus": 1.5}
        ),
        "ELVEN": UnitConfig(
            hp=60, damage=22, attack_range=40, attack_cooldown=18,
            movement_cooldown=12, dash_speed=9,
            color=(60, 120, 60),
            weapon=WEAPON_CONFIGS["dagger"],
            behavior_type="assassin",
            special_abilities={"crit_chance": 0.35, "backstab_bonus": 1.3}
        ),
        "DIVINITY": UnitConfig(
            hp=65, damage=23, attack_range=40, attack_cooldown=19,
            movement_cooldown=14, dash_speed=8.5,
            color=(200, 180, 60),
            weapon=WEAPON_CONFIGS["dagger"],
            behavior_type="assassin",
            special_abilities={"crit_chance": 0.25, "backstab_bonus": 1.4}
        ),
    },
    
    # Unités spécifiques aux royaumes
    "CRUSADE_PALADIN": {
        "CRUSADE": UnitConfig(
            hp=200, damage=15, attack_range=50, attack_cooldown=35,
            movement_cooldown=30, dash_speed=4,
            color=(220, 200, 160),
            weapon=WEAPON_CONFIGS["sword"],
            behavior_type="tank",
            special_abilities={"damage_reduction": 0.2, "heal_aura": 5}
        ),
    },
    
    "DRAGONBORN_BERSERKER": {
        "DRAGONBORN": UnitConfig(
            hp=120, damage=30, attack_range=60, attack_cooldown=25,
            movement_cooldown=20, dash_speed=7,
            color=(180, 60, 60),
            weapon=WEAPON_CONFIGS["axe"],
            behavior_type="berserker",
            special_abilities={"rage_damage_bonus": 0.5, "lifesteal": 0.2}
        ),
    },
    
    "ELF_HEALER": {
        "ELVEN": UnitConfig(
            hp=60, damage=8, attack_range=120, attack_cooldown=40,
            movement_cooldown=25, dash_speed=5,
            color=(120, 200, 120),
            weapon=WEAPON_CONFIGS["staff"],
            behavior_type="healer",
            special_abilities={"heal_power": 20, "heal_range": 100}
        ),
    },
    
    "DIVINITY_ANGEL": {
        "DIVINITY": UnitConfig(
            hp=100, damage=18, attack_range=80, attack_cooldown=30,
            movement_cooldown=15, dash_speed=10,
            color=(255, 240, 180),
            weapon=WEAPON_CONFIGS["spear"],
            behavior_type="flying",
            special_abilities={"flying": True, "holy_damage": 5}
        ),
    },
}

def get_unit_config(unit_type: str, kingdom: str) -> Optional[UnitConfig]:
    """
    Récupère la configuration d'une unité
    
    Args:
        unit_type: Type d'unité (WARRIOR, ARCHER, etc.)
        kingdom: Royaume (CRUSADE, DRAGONBORN, etc.)
    
    Returns:
        Configuration de l'unité ou None si non trouvée
    """
    if unit_type in UNIT_CONFIGS:
        kingdom_configs = UNIT_CONFIGS[unit_type]
        if kingdom in kingdom_configs:
            return kingdom_configs[kingdom]
    return None

def register_new_unit(unit_type: str, kingdom: str, config: UnitConfig):
    """
    Enregistre une nouvelle configuration d'unité
    Permet d'ajouter facilement de nouvelles unités
    
    Args:
        unit_type: Type d'unité
        kingdom: Royaume
        config: Configuration de l'unité
    """
    if unit_type not in UNIT_CONFIGS:
        UNIT_CONFIGS[unit_type] = {}
    UNIT_CONFIGS[unit_type][kingdom] = config

def register_new_weapon(weapon_name: str, config: WeaponConfig):
    """
    Enregistre une nouvelle arme
    
    Args:
        weapon_name: Nom de l'arme
        config: Configuration de l'arme
    """
    WEAPON_CONFIGS[weapon_name] = config
