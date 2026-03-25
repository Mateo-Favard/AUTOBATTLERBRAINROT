from __future__ import annotations

import random


class Arena:
    """Vertical arena (1080x1920). Red spawns top, Blue spawns bottom."""

    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.margin = 50

        self.spawn_zones: dict[str, tuple[float, float, float, float]] = {
            "red": (self.margin, self.margin, width - self.margin, height * 0.3),
            "blue": (self.margin, height * 0.7, width - self.margin, height - self.margin),
        }

    def random_spawn(self, team: str) -> tuple[float, float]:
        """Return a random (x, y) within the team's spawn zone."""
        x_min, y_min, x_max, y_max = self.spawn_zones[team]
        return random.uniform(x_min, x_max), random.uniform(y_min, y_max)

    def clamp_position(self, x: float, y: float, radius: float = 0) -> tuple[float, float]:
        """Clamp a position inside arena bounds."""
        cx = max(self.margin + radius, min(self.width - self.margin - radius, x))
        cy = max(self.margin + radius, min(self.height - self.margin - radius, y))
        return cx, cy
