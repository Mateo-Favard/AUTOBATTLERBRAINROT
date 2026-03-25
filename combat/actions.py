from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ActionType(Enum):
    ATTACK = "attack"
    MOVE_TOWARD = "move_toward"
    RETREAT = "retreat"


@dataclass
class Action:
    action_type: ActionType
    source_id: int
    target_id: int | None = None
    description: str = ""
