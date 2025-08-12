"""
EXEMPLE: Comment ajouter une nouvelle unité au système modulaire
Cet exemple montre comment créer un MAGE sans modifier le code existant
"""
import random
import pygame
from typing import List, Optional
from core.unit_base import Unit, attack_animation_manager
from core.utils import Vector2, angle_in_cone, get_unit_stats
from core.enums import Kingdom, UnitType
from core.registry.unit_registry import register_unit

# 1. Ajouter le nouveau type d'unité dans enums.py (à faire manuellement)
# UnitType.MAGE = "MAGE"

# 2. Ajouter les stats dans stats.json (à faire manuellement)
# "MAGE": { "max_hp": 60, "damage": 35, "attack_range": 150, ... }

# 3. Créer la classe avec le décorateur d'auto-enregistrement
@register_unit(UnitType.MAGE)  # ✨ Auto-enregistrement magique !
class Mage(Unit):
    """
    MAGE - Unité magique à très longue portée
    
    RÔLE: Support DPS magique, contrôle de zone
    FORCES: Très longue portée, dégâts en zone, projectiles multiples
    FAIBLESSES: Très fragile, long cooldown, coût en mana
    
    SPÉCIALITÉS:
    - Portée exceptionnelle (150+ unités)
    - Projectiles magiques multiples
    - Attaque en zone (splash damage)
    - Système de mana pour les sorts
    """
    
    def __init__(self, pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
        super().__init__(pos, kingdom, unit_type)
        
        # Système de mana spécifique au mage
        self.max_mana = 100
        self.mana = self.max_mana
        self.mana_regen_rate = 2  # Mana par frame
        self.spell_cost = 30
        
        # Cooldown spécial pour sorts
        self.spell_cooldown = 0
        self.spell_cooldown_max = 120  # 2 secondes
    
    def get_target(self, all_units: List[Unit]) -> Optional[Unit]:
        """Cible l'ennemi le plus dangereux à portée"""
        enemies = [u for u in all_units if u.kingdom != self.kingdom and u.is_alive]
        if not enemies:
            return None
        
        # Priorise les unités à distance (archers, healers, autres mages)
        priority_targets = [e for e in enemies if e.unit_type in [UnitType.ARCHER, UnitType.HEALER]]
        if priority_targets:
            return min(priority_targets, key=lambda e: (self.pos - e.pos).length())
        
        # Sinon le plus proche
        return min(enemies, key=lambda e: (self.pos - e.pos).length())
    
    def update_behavior(self, target_distance: float):
        """Maintient distance maximale et évite le combat rapproché"""
        if self.movement_cooldown == 0:
            # Fuir si l'ennemi est trop proche
            if target_distance < self.attack_range * 0.4:
                self.dash_away_from(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
            # Se rapprocher si hors de portée
            elif target_distance > self.attack_range * 0.9:
                self.dash_towards(self.target.pos)
                self.movement_cooldown = self.movement_cooldown_max
    
    def can_attack(self, target: Unit) -> bool:
        """Peut attaquer si assez de mana et pas en mouvement"""
        return (self.mana >= self.spell_cost and 
                self.spell_cooldown == 0 and
                self.velocity.length() < 2)
    
    def perform_attack(self, target: Unit, projectiles: List):
        """Lance un sort magique avec projectiles multiples"""
        from core.projectile import Projectile
        
        # Animation spéciale pour la magie
        attack_animation_manager.add_attack_animation(
            self.pos, target.pos, self.attack_range, self.kingdom, "magic"
        )
        
        # Consommer la mana
        self.mana -= self.spell_cost
        
        # Créer 3 projectiles magiques en éventail
        base_direction = (target.pos - self.pos).normalized()
        angles = [-0.2, 0, 0.2]  # Éventail de projectiles
        
        for angle_offset in angles:
            # Calculer direction avec offset
            cos_a = base_direction.x * cos(angle_offset) - base_direction.y * sin(angle_offset)
            sin_a = base_direction.x * sin(angle_offset) + base_direction.y * cos(angle_offset)
            direction = Vector2(cos_a, sin_a)
            
            # Position de destination avec dispersion
            target_pos = self.pos + direction * self.attack_range * random.uniform(0.8, 1.0)
            
            # Projectile magique violet
            magic_projectile = Projectile(
                self.pos, target_pos, self.damage, 
                (150, 50, 255),  # Violet magique
                self.kingdom
            )
            projectiles.append(magic_projectile)
        
        # Cooldowns
        self.attack_cooldown = self.attack_cooldown_max
        self.spell_cooldown = self.spell_cooldown_max
    
    def update(self, all_units: List[Unit], arena_bounds, projectiles: List):
        """Override pour la régénération de mana"""
        result = super().update(all_units, arena_bounds, projectiles)
        
        if not self.is_alive:
            return result
        
        # Régénération de mana
        if self.mana < self.max_mana:
            self.mana = min(self.max_mana, self.mana + self.mana_regen_rate)
        
        # Cooldown des sorts
        if self.spell_cooldown > 0:
            self.spell_cooldown -= 1
        
        return result
    
    def draw_specific_elements(self, screen, pos_int):
        """Éléments visuels spécifiques au mage"""
        from config.settings import WHITE
        
        # Bâton magique
        staff_end_x = int(self.pos.x + self.facing.x * (self.radius + 8))
        staff_end_y = int(self.pos.y + self.facing.y * (self.radius + 8))
        pygame.draw.line(screen, (200, 150, 255), pos_int, (staff_end_x, staff_end_y), 3)
        
        # Orbe magique au bout du bâton
        pygame.draw.circle(screen, (255, 100, 255), (staff_end_x, staff_end_y), 4)
        
        # Barre de mana sous les HP
        if self.is_alive:
            mana_ratio = self.mana / self.max_mana
            bar_width = self.radius * 2
            bar_height = 3
            bar_x = pos_int[0] - bar_width // 2
            bar_y = pos_int[1] + self.radius + 8
            
            # Fond barre mana
            pygame.draw.rect(screen, (30, 30, 60), (bar_x, bar_y, bar_width, bar_height))
            
            # Barre mana active
            if mana_ratio > 0:
                mana_color = (100, 50, 255) if mana_ratio > 0.3 else (150, 150, 150)
                pygame.draw.rect(screen, mana_color, 
                               (bar_x, bar_y, int(bar_width * mana_ratio), bar_height))


# Fonction helper pour tester sans math import
def cos(angle):
    """Approximation rapide du cosinus"""
    import math
    return math.cos(angle)

def sin(angle):
    """Approximation rapide du sinus"""
    import math
    return math.sin(angle)


# ✨ MAGIE ! La classe est automatiquement enregistrée grâce au décorateur
# Plus besoin de modifier UnitBuilder ou aucun autre fichier !

if __name__ == "__main__":
    print("🧙‍♂️ Exemple de nouvelle unité: MAGE")
    print("Cette classe sera automatiquement disponible dans le jeu")
    print("grâce au système de Registry Pattern !")
