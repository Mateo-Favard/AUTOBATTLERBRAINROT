import math
import json
import os
from typing import Dict, Any

class Vector2:
    __slots__ = ("x", "y")
    
    def __init__(self, x: float = 0.0, y: float = 0.0):
        self.x, self.y = x, y
    
    def __add__(self, other): 
        return Vector2(self.x + other.x, self.y + other.y)
    
    def __sub__(self, other): 
        return Vector2(self.x - other.x, self.y - other.y)
    
    def __mul__(self, scalar: float): 
        return Vector2(self.x * scalar, self.y * scalar)
    
    def length(self): 
        return math.hypot(self.x, self.y)
    
    def normalized(self):
        length = self.length()
        return Vector2(self.x / length, self.y / length) if length > 0 else Vector2()

def angle_in_cone(facing: Vector2, to_target: Vector2, cone_deg: float = 120) -> bool:
    """Vérifie si la cible est dans le cône d'attaque"""
    f = facing.normalized()
    t = to_target.normalized()
    if f.length() == 0 or t.length() == 0:
        return True
    
    dot = max(-1.0, min(1.0, f.x * t.x + f.y * t.y))
    angle = math.degrees(math.acos(dot))
    return angle <= cone_deg * 0.5

def load_stats() -> Dict[str, Any]:
    """Charge les statistiques depuis le fichier JSON"""
    # Chercher le fichier stats.json dans le dossier config
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        stats_path = os.path.join(project_root, 'config', 'stats.json')
        
        with open(stats_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Erreur lors du chargement de stats.json: {e}")
        print("Utilisation des stats par défaut...")
        return get_default_stats()

def get_default_stats() -> Dict[str, Any]:
    """Statistiques par défaut si le fichier JSON est absent"""
    return {
        "kingdoms": {
            "LEFT": {
                "name": "Royaume des Orcs",
                "color": [150, 255, 150],
                "unit_modifiers": {
                    "WARRIOR": {"max_hp": 1.3, "damage": 1.1, "dash_speed": 0.8, "attack_cooldown_max": 1.1, "movement_cooldown_max": 1.2},
                    "ARCHER": {"max_hp": 0.9, "damage": 1.2, "dash_speed": 0.9, "attack_cooldown_max": 0.8, "movement_cooldown_max": 1.0},
                    "ASSASSIN": {"max_hp": 0.8, "damage": 1.0, "dash_speed": 1.1, "attack_cooldown_max": 0.9, "movement_cooldown_max": 0.8}
                }
            },
            "RIGHT": {
                "name": "Empire Elfe",
                "color": [150, 150, 255],
                "unit_modifiers": {
                    "WARRIOR": {"max_hp": 0.8, "damage": 0.9, "dash_speed": 1.3, "attack_cooldown_max": 0.8, "movement_cooldown_max": 0.7},
                    "ARCHER": {"max_hp": 1.1, "damage": 1.1, "dash_speed": 1.2, "attack_cooldown_max": 0.7, "movement_cooldown_max": 0.8},
                    "ASSASSIN": {"max_hp": 0.7, "damage": 1.3, "dash_speed": 1.4, "attack_cooldown_max": 0.6, "movement_cooldown_max": 0.6}
                }
            }
        },
        "base_units": {
            "WARRIOR": {"max_hp": 100, "damage": 25, "attack_range": 40, "attack_cooldown_max": 60, "dash_speed": 8, "radius": 15, "movement_cooldown_max": 20, "line": 0},
            "ARCHER": {"max_hp": 70, "damage": 20, "attack_range": 120, "attack_cooldown_max": 90, "dash_speed": 6, "radius": 12, "movement_cooldown_max": 20, "line": 1, "strafe_timeout": 180, "strafe_cooldown": 30},
            "ASSASSIN": {"max_hp": 55, "damage": 30, "attack_range": 34, "attack_cooldown_max": 55, "dash_speed": 9.5, "radius": 12, "movement_cooldown_max": 16, "line": 2}
        },
        "army_composition": {"WARRIOR": 4, "ARCHER": 3, "ASSASSIN": 1},
        "formation": {"spacing_x": 100, "spacing_y": 60, "random_offset_x": 12, "random_offset_y": 8, "line_ratios": [0.30, 0.50, 0.70]}
    }

def get_unit_stats(unit_type: str, kingdom: str) -> Dict[str, Any]:
    """Récupère les stats finales d'une unité pour un royaume donné"""
    stats = load_stats()
    base_stats = stats["base_units"][unit_type].copy()
    modifiers = stats["kingdoms"][kingdom]["unit_modifiers"][unit_type]
    
    # Appliquer les modificateurs du royaume
    for stat_name, modifier in modifiers.items():
        if stat_name in base_stats:
            base_stats[stat_name] = int(base_stats[stat_name] * modifier)
    
    return base_stats