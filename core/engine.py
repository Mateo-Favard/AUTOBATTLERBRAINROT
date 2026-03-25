from __future__ import annotations

from enum import Enum

from ai.brain import Brain
from combat.projectile import Projectile
from combat.resolver import resolve_action
from core.arena import Arena
from units.base import Unit
from units.registry import create_unit

# Ensure all unit types are registered
import units  # noqa: F401


class GameState(Enum):
    FIGHTING = "fighting"
    ENDED = "ended"


class GameEngine:
    """Main game engine — manages units, combat, and game state."""

    def __init__(self, config: dict) -> None:
        self.config = config
        display_cfg = config["display"]
        self.arena = Arena(display_cfg["width"], display_cfg["height"])
        self.brain = Brain(config.get("ai", {}))
        self.units: dict[int, Unit] = {}
        self.projectiles: list[Projectile] = []
        self.state = GameState.FIGHTING
        self.winner: str | None = None
        self._next_id = 1
        self.setup_battle()

    def setup_battle(self) -> None:
        """Create fresh armies and reset game state."""
        self.units.clear()
        self.projectiles.clear()
        self.state = GameState.FIGHTING
        self.winner = None
        self._next_id = 1

        for team_name, team_cfg in self.config["teams"].items():
            color = team_cfg["color"]
            for unit_type, count in team_cfg["composition"].items():
                unit_config = self.config["units"][unit_type]
                for _ in range(count):
                    x, y = self.arena.random_spawn(team_name)
                    unit = create_unit(
                        unit_type,
                        unit_id=self._next_id,
                        team=team_name,
                        x=x,
                        y=y,
                        config=unit_config,
                    )
                    self.units[self._next_id] = unit
                    self._next_id += 1

    def update(self) -> None:
        """Advance one frame of the simulation."""
        if self.state != GameState.FIGHTING:
            return

        self._tick_cooldowns()
        self._process_decisions()
        self._update_projectiles()
        self._clamp_units()
        self._check_victory()

    def _tick_cooldowns(self) -> None:
        for unit in self.units.values():
            if unit.is_alive():
                unit.update()

    def _process_decisions(self) -> None:
        """Each ready unit gets its action from the AI brain."""
        all_units = list(self.units.values())

        for unit in self.units.values():
            if not unit.is_alive() or not unit.is_ready():
                continue

            actions = unit.get_available_actions(all_units)
            if not actions:
                continue

            # Check if a decision is ready
            decision_idx = self.brain.get_decision(unit.unit_id)
            if decision_idx is not None:
                action = actions[min(decision_idx, len(actions) - 1)]
                projectile = resolve_action(action, self.units)
                if projectile:
                    self.projectiles.append(projectile)
            elif not self.brain.has_pending(unit.unit_id):
                # Request a new decision
                self.brain.request_decision(unit, actions, all_units)

    def _update_projectiles(self) -> None:
        positions = [
            (u.unit_id, u.team, u.x, u.y, u.is_alive())
            for u in self.units.values()
        ]

        for proj in self.projectiles:
            if not proj.alive:
                continue
            arrived = proj.update()
            if arrived:
                hit_ids = proj.get_hit_unit_ids(positions)
                for uid in hit_ids:
                    unit = self.units.get(uid)
                    if unit and unit.is_alive():
                        unit.take_damage(proj.damage)
                proj.alive = False

        self.projectiles = [p for p in self.projectiles if p.alive]

    def _clamp_units(self) -> None:
        for unit in self.units.values():
            if unit.is_alive():
                unit.x, unit.y = self.arena.clamp_position(unit.x, unit.y, unit.radius)

    def _check_victory(self) -> None:
        teams_alive: set[str] = set()
        for unit in self.units.values():
            if unit.is_alive():
                teams_alive.add(unit.team)

        if len(teams_alive) <= 1:
            self.state = GameState.ENDED
            self.winner = teams_alive.pop() if teams_alive else None

    # --- Queries for display / AI ---

    def alive_units(self) -> list[Unit]:
        return [u for u in self.units.values() if u.is_alive()]

    def team_count(self, team: str) -> int:
        return sum(1 for u in self.units.values() if u.team == team and u.is_alive())
