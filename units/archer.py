from __future__ import annotations

from units.base import Unit
from units.registry import register_unit


@register_unit("archer")
class Archer(Unit):
    """Ranged attacker — low HP, medium damage, long range."""

    @property
    def unit_type(self) -> str:
        return "archer"

    def get_attack_params(self) -> dict:
        return {
            "projectile_speed": self.projectile_speed,
            "aoe_radius": 0,
        }
