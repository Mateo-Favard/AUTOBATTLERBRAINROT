from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from units.base import Unit


def serialize_board(unit: Unit, all_units: list[Unit]) -> str:
    """Serialize the board state from a unit's perspective."""
    allies = [u for u in all_units if u.team == unit.team and u.is_alive() and u.unit_id != unit.unit_id]
    enemies = [u for u in all_units if u.team != unit.team and u.is_alive()]

    lines = [
        f"You are {unit.unit_type} #{unit.unit_id} ({unit.team} team)",
        f"HP:{unit.hp}/{unit.max_hp} Pos:({unit.x:.0f},{unit.y:.0f}) Range:{unit.attack_range} Dmg:{unit.damage}",
    ]

    if allies:
        lines.append("Allies:")
        for a in allies:
            lines.append(f"  {a.unit_type}#{a.unit_id} HP:{a.hp}/{a.max_hp} dist:{unit.distance_to(a):.0f}")

    lines.append("Enemies:")
    for e in sorted(enemies, key=lambda e: unit.distance_to(e)):
        lines.append(f"  {e.unit_type}#{e.unit_id} HP:{e.hp}/{e.max_hp} dist:{unit.distance_to(e):.0f}")

    return "\n".join(lines)
