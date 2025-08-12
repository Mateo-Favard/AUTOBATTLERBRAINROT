import pygame
from core.utils import Vector2
from random import *
from core.unit_base import Unit
from core.enums import Kingdom, UnitType

class Projectile:
    """Projectile pour les attaques à distance"""
    
    def __init__(self, start_pos: Vector2, target_pos: Vector2, damage: int, color: tuple, shooter_team: Kingdom):
        self.pos = Vector2(start_pos.x, start_pos.y)
        self.velocity = (target_pos - start_pos).normalized() * 12  # PROJECTILE_SPEED
        self.damage = damage
        self.color = color
        self.age = 0
        self.lifetime = 60
        self.team = shooter_team
    
    def update(self) -> bool:
        """Met à jour le projectile. Retourne False si le projectile doit être supprimé."""
        self.pos = self.pos + self.velocity
        self.age += 1
        return self.age < self.lifetime
    
    def draw(self, screen: pygame.Surface):
        """Dessine le projectile avec un effet de traînée"""
        from config.settings import WHITE
        
        head = (int(self.pos.x), int(self.pos.y))
        tail = (int(self.pos.x - self.velocity.x * 0.8), int(self.pos.y - self.velocity.y * 0.8))
        
        thickness = max(1, 3 - self.age // 20)
        pygame.draw.line(screen, self.color, tail, head, thickness)

        pygame.draw.circle(screen, WHITE, head, 2)


class HealProjectile:
    """Projectile de soin pour le Healer"""
    
    def __init__(self, start_pos: Vector2, target_pos: Vector2, heal_amount: int, 
                 color: tuple, shooter_team: Kingdom, target_unit: Unit):
        self.pos = Vector2(start_pos.x, start_pos.y)
        self.velocity = (target_pos - start_pos).normalized() * 10  # Plus lent que attaque
        self.heal_amount = heal_amount
        self.color = color
        self.age = 0
        self.lifetime = 60
        self.team = shooter_team
        self.target_unit = target_unit  # Cible spécifique du soin
    
    def update(self) -> bool:
        self.pos = self.pos + self.velocity
        self.age += 1
        return self.age < self.lifetime
    
    def draw(self, screen: pygame.Surface):
        from config.settings import WHITE
        
        head = (int(self.pos.x), int(self.pos.y))
        tail = (int(self.pos.x - self.velocity.x * 0.6), int(self.pos.y - self.velocity.y * 0.6))
        
        thickness = max(1, 4 - self.age // 15)
        # Trait vert pulsant pour le soin
        pygame.draw.line(screen, self.color, tail, head, thickness)
        pygame.draw.circle(screen, WHITE, head, 3)
        
        # Particules de soin
        if self.age % 5 == 0:
            sparkle_pos = (head[0] + random.randint(-5, 5), head[1] + random.randint(-5, 5))
            pygame.draw.circle(screen, (200, 255, 200), sparkle_pos, 1)