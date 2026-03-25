from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class Projectile:
    x: float
    y: float
    target_x: float
    target_y: float
    speed: float
    damage: int
    source_team: str
    target_id: int | None = None
    aoe_radius: float = 0
    alive: bool = True

    def update(self) -> bool:
        """Move toward target. Return True if arrived."""
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.hypot(dx, dy)
        if dist <= self.speed:
            self.x = self.target_x
            self.y = self.target_y
            return True
        self.x += (dx / dist) * self.speed
        self.y += (dy / dist) * self.speed
        return False

    def get_hit_unit_ids(self, units_positions: list[tuple[int, str, float, float, bool]]) -> list[int]:
        """Return IDs of units hit by this projectile.

        units_positions: list of (unit_id, team, x, y, alive)
        """
        if self.aoe_radius > 0:
            return [
                uid for uid, team, ux, uy, alive in units_positions
                if team != self.source_team
                and alive
                and math.hypot(ux - self.x, uy - self.y) <= self.aoe_radius
            ]
        if self.target_id is not None:
            return [self.target_id]
        return []
