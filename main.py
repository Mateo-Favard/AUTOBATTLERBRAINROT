from __future__ import annotations

import json
import sys

import pygame

from core.display import Display
from core.engine import GameEngine


def load_config(path: str = "config.json") -> dict:
    with open(path) as f:
        return json.load(f)


def main() -> None:
    config = load_config()
    display_cfg = config["display"]

    pygame.init()
    screen = pygame.display.set_mode((display_cfg["width"], display_cfg["height"]))
    pygame.display.set_caption("Autobattler AI")
    clock = pygame.time.Clock()

    engine = GameEngine(config)
    display = Display(screen, config)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    engine.setup_battle()

        engine.update()
        display.draw_frame(engine)
        clock.tick(display_cfg["fps"])

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
