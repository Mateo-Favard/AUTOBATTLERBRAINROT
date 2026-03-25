from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from core.engine import GameEngine


BACKGROUND = (15, 15, 20)
HEALTH_GREEN = (80, 200, 80)
HEALTH_RED = (200, 60, 60)
HEALTH_BG = (40, 40, 40)
PROJECTILE_COLOR = (255, 255, 150)
TEXT_COLOR = (240, 240, 240)
OVERLAY_COLOR = (0, 0, 0, 160)


class Display:
    """Pygame renderer for vertical 1080x1920 display."""

    def __init__(self, screen: pygame.Surface, config: dict) -> None:
        self.screen = screen
        self.config = config
        self.width = config["display"]["width"]
        self.height = config["display"]["height"]
        self.team_colors: dict[str, tuple[int, int, int]] = {
            name: tuple(cfg["color"])
            for name, cfg in config["teams"].items()
        }
        self.font_large = pygame.font.SysFont("monospace", 64, bold=True)
        self.font_medium = pygame.font.SysFont("monospace", 36, bold=True)
        self.font_small = pygame.font.SysFont("monospace", 24)

    def draw_frame(self, engine: GameEngine) -> None:
        """Draw one complete frame."""
        self.screen.fill(BACKGROUND)
        self._draw_units(engine)
        self._draw_projectiles(engine)
        self._draw_hud(engine)

        if engine.state.value == "ended":
            self._draw_winner(engine)

        pygame.display.flip()

    def _draw_units(self, engine: GameEngine) -> None:
        for unit in engine.units.values():
            if not unit.is_alive():
                continue

            color = self.team_colors.get(unit.team, (200, 200, 200))
            x, y = int(unit.x), int(unit.y)
            r = unit.radius

            # Unit body
            pygame.draw.circle(self.screen, color, (x, y), r)
            pygame.draw.circle(self.screen, (255, 255, 255), (x, y), r, 1)

            # Health bar
            bar_w = r * 3
            bar_h = 4
            bar_x = x - bar_w // 2
            bar_y = y - r - 8

            pygame.draw.rect(self.screen, HEALTH_BG, (bar_x, bar_y, bar_w, bar_h))

            hp_ratio = unit.hp / unit.max_hp
            hp_color = HEALTH_GREEN if hp_ratio > 0.3 else HEALTH_RED
            pygame.draw.rect(self.screen, hp_color, (bar_x, bar_y, int(bar_w * hp_ratio), bar_h))

    def _draw_projectiles(self, engine: GameEngine) -> None:
        for proj in engine.projectiles:
            if not proj.alive:
                continue
            color = self.team_colors.get(proj.source_team, PROJECTILE_COLOR)
            bright = tuple(min(255, c + 80) for c in color)
            pygame.draw.circle(self.screen, bright, (int(proj.x), int(proj.y)), 4)

    def _draw_hud(self, engine: GameEngine) -> None:
        # Red team (top)
        red_count = engine.team_count("red")
        red_color = self.team_colors.get("red", (220, 60, 60))
        red_text = self.font_medium.render(f"RED  {red_count}", True, red_color)
        self.screen.blit(red_text, (self.width // 2 - red_text.get_width() // 2, 10))

        # Blue team (bottom)
        blue_count = engine.team_count("blue")
        blue_color = self.team_colors.get("blue", (60, 100, 220))
        blue_text = self.font_medium.render(f"BLUE  {blue_count}", True, blue_color)
        self.screen.blit(blue_text, (self.width // 2 - blue_text.get_width() // 2, self.height - 50))

    def _draw_winner(self, engine: GameEngine) -> None:
        # Semi-transparent overlay
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill(OVERLAY_COLOR)
        self.screen.blit(overlay, (0, 0))

        if engine.winner:
            color = self.team_colors.get(engine.winner, TEXT_COLOR)
            label = f"{engine.winner.upper()} WINS"
        else:
            color = TEXT_COLOR
            label = "DRAW"

        text = self.font_large.render(label, True, color)
        self.screen.blit(text, (self.width // 2 - text.get_width() // 2, self.height // 2 - 50))

        restart = self.font_small.render("Press R to restart", True, TEXT_COLOR)
        self.screen.blit(restart, (self.width // 2 - restart.get_width() // 2, self.height // 2 + 30))
