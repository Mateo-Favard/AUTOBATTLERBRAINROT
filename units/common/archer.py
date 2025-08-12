import random
from typing import List, Optional
from core.unit_base import Unit
from core.utils import Vector2, angle_in_cone, get_unit_stats
from core.enums import Kingdom, UnitType
from core.attack_animation import attack_animation_manager


class Archer(Unit):
    """
    ARCHER - Unité à distance avec mouvement tactique
    
    RÔLE: Support DPS à distance, contrôle de zone
    FORCES: Longue portée, projectiles, mobilité
    FAIBLESSES: Fragile en mêlée, dépendant du positionnement
    
    COMPORTEMENT:
    - Maintient distance optimale (60% de sa portée)
    - Fuit si ennemi trop proche, se rapproche si trop loin
    - Strafe automatique si immobile trop longtemps
    - Tire des projectiles visibles
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        stats = get_unit_stats("ARCHER", kingdom.value)
        self.strafe_timeout = stats.get("strafe_timeout", 180)
        self.strafe_cooldown_max = stats.get("strafe_cooldown", 30)
        self.idle_timer = 0
        self.strafe_cooldown = 0
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        def distance_key(enemy):
            return (self.pos - enemy.pos).length() * random.uniform(0.9, 1.1)
        
        return min(enemies, key=distance_key)
    
    def update_behavior(self, target_distance: float):
        ideal_distance = self.attack_range * 0.6
        moved_this_frame = False
        
        if self.movement_cooldown == 0:
            if target_distance < ideal_distance * 0.6:
                self.dash_away_from(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
                moved_this_frame = True
            elif target_distance > ideal_distance * 1.6:
                self.dash_towards(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
                moved_this_frame = True
        
        # Gestion strafe automatique (anti-camping)
        if self.strafe_cooldown > 0:
            self.strafe_cooldown -= 1
        
        if moved_this_frame:
            self.idle_timer = 0
        else:
            self.idle_timer += 1
        
        # Strafe latéral si immobile trop longtemps
        if (self.idle_timer >= self.strafe_timeout and 
            self.strafe_cooldown == 0 and 
            self.movement_cooldown == 0):
            
            # Direction latérale aléatoire
            lateral_dir = Vector2(-self.facing.y, self.facing.x)
            if random.random() < 0.5:
                lateral_dir = lateral_dir * -1
            
            self.velocity = lateral_dir * (self.dash_speed * 0.8)
            self.strafe_cooldown = self.strafe_cooldown_max
            self.idle_timer = 0
    
    def can_attack(self, target: Unit) -> bool:
        to_target = target.pos - self.pos
        if self.velocity.length() < 0.1:
            return True
        return angle_in_cone(self.velocity, to_target)
    
    def perform_attack(self, target: Unit, projectiles: List):
        from core.projectile import Projectile
        from config.settings import YELLOW
        
        damage = self.damage
        if random.random() < 0.10:
            damage = int(damage * 1.5)
        
        projectile = Projectile(self.pos, target.pos, damage, YELLOW, self.kingdom)
        projectiles.append(projectile)
        self.attack_cooldown = self.attack_cooldown_max
        
    
    def draw_specific_elements(self, screen, pos_int):
        # Contour blanc déjà géré dans la classe parent
        pass