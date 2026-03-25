from __future__ import annotations

from units.base import Unit
from units.registry import register_unit


@register_unit("warrior")
class Warrior(Unit):
    """Melee tank — high HP, high damage, short range."""

    @property
    def unit_type(self) -> str:
        return "warrior"

    def get_attack_params(self) -> dict:
        return {
            "projectile_speed": self.projectile_speed,
            "aoe_radius": 0,
        }
