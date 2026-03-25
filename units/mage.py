from __future__ import annotations

from units.base import Unit
from units.registry import register_unit


@register_unit("mage")
class Mage(Unit):
    """Ranged caster — low HP, AOE damage, medium range."""

    def __init__(self, unit_id: int, team: str, x: float, y: float, config: dict) -> None:
        super().__init__(unit_id, team, x, y, config)
        self.aoe_radius: float = config.get("aoe_radius", 50)

    @property
    def unit_type(self) -> str:
        return "mage"

    def get_attack_params(self) -> dict:
        return {
            "projectile_speed": self.projectile_speed,
            "aoe_radius": self.aoe_radius,
        }
