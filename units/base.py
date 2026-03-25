from __future__ import annotations

import math
from abc import ABC, abstractmethod

from combat.actions import Action, ActionType


class Unit(ABC):
    """Base class for all units."""

    def __init__(self, unit_id: int, team: str, x: float, y: float, config: dict) -> None:
        self.unit_id = unit_id
        self.team = team
        self.x = x
        self.y = y
        self.max_hp: int = config["hp"]
        self.hp: int = self.max_hp
        self.damage: int = config["damage"]
        self.attack_range: int = config["range"]
        self.speed: float = config["speed"]
        self.cooldown_max: int = config["cooldown"]
        self.cooldown: int = 0
        self.radius: int = config["radius"]
        self.projectile_speed: float = config.get("projectile_speed", 10.0)

    @property
    @abstractmethod
    def unit_type(self) -> str:
        """Unique type identifier for this unit."""
        ...

    # --- State ---

    def is_alive(self) -> bool:
        return self.hp > 0

    def is_ready(self) -> bool:
        return self.cooldown <= 0

    def take_damage(self, amount: int) -> None:
        self.hp = max(0, self.hp - amount)

    def reset_cooldown(self) -> None:
        self.cooldown = self.cooldown_max

    def update(self) -> None:
        """Tick down cooldown each frame."""
        if self.cooldown > 0:
            self.cooldown -= 1

    # --- Movement ---

    def distance_to(self, other: Unit) -> float:
        return math.hypot(self.x - other.x, self.y - other.y)

    def move_toward(self, target_x: float, target_y: float) -> None:
        dx = target_x - self.x
        dy = target_y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

    def move_away_from(self, target_x: float, target_y: float) -> None:
        dx = self.x - target_x
        dy = self.y - target_y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

    # --- Targeting ---

    def get_enemies(self, all_units: list[Unit]) -> list[Unit]:
        return [u for u in all_units if u.team != self.team and u.is_alive()]

    def get_closest_enemy(self, enemies: list[Unit]) -> Unit | None:
        if not enemies:
            return None
        return min(enemies, key=lambda e: self.distance_to(e))

    # --- Actions ---

    def get_available_actions(self, all_units: list[Unit]) -> list[Action]:
        """Return all valid actions for this unit given the board state."""
        enemies = self.get_enemies(all_units)
        if not enemies:
            return []

        actions: list[Action] = []

        for enemy in enemies:
            dist = self.distance_to(enemy)

            if dist <= self.attack_range:
                actions.append(Action(
                    action_type=ActionType.ATTACK,
                    source_id=self.unit_id,
                    target_id=enemy.unit_id,
                    description=f"Attack {enemy.unit_type} #{enemy.unit_id} (dist:{dist:.0f}, HP:{enemy.hp}/{enemy.max_hp})",
                ))

            actions.append(Action(
                action_type=ActionType.MOVE_TOWARD,
                source_id=self.unit_id,
                target_id=enemy.unit_id,
                description=f"Move toward {enemy.unit_type} #{enemy.unit_id} (dist:{dist:.0f})",
            ))

        actions.append(Action(
            action_type=ActionType.RETREAT,
            source_id=self.unit_id,
            description="Retreat from closest enemy",
        ))

        return actions

    @abstractmethod
    def get_attack_params(self) -> dict:
        """Return unit-specific attack parameters.

        Expected keys: projectile_speed, aoe_radius (0 for single target).
        """
        ...
