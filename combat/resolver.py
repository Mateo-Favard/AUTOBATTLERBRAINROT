from __future__ import annotations

from combat.actions import Action, ActionType
from combat.projectile import Projectile
from units.base import Unit


def resolve_action(action: Action, units: dict[int, Unit]) -> Projectile | None:
    """Resolve an action and return a Projectile if an attack was performed."""
    source = units.get(action.source_id)
    if source is None or not source.is_alive():
        return None

    if action.action_type == ActionType.ATTACK:
        return _resolve_attack(source, action, units)

    if action.action_type == ActionType.MOVE_TOWARD:
        _resolve_move_toward(source, action, units)
        return None

    if action.action_type == ActionType.RETREAT:
        _resolve_retreat(source, units)
        return None

    return None


def _resolve_attack(source: Unit, action: Action, units: dict[int, Unit]) -> Projectile | None:
    if action.target_id is None:
        return None
    target = units.get(action.target_id)
    if target is None or not target.is_alive():
        return None

    source.reset_cooldown()
    params = source.get_attack_params()

    return Projectile(
        x=source.x,
        y=source.y,
        target_x=target.x,
        target_y=target.y,
        speed=params.get("projectile_speed", 10.0),
        damage=source.damage,
        source_team=source.team,
        target_id=target.unit_id,
        aoe_radius=params.get("aoe_radius", 0),
    )


def _resolve_move_toward(source: Unit, action: Action, units: dict[int, Unit]) -> None:
    if action.target_id is None:
        return
    target = units.get(action.target_id)
    if target is None or not target.is_alive():
        return
    source.move_toward(target.x, target.y)


def _resolve_retreat(source: Unit, units: dict[int, Unit]) -> None:
    enemies = source.get_enemies(list(units.values()))
    closest = source.get_closest_enemy(enemies)
    if closest:
        source.move_away_from(closest.x, closest.y)
