from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from combat.actions import Action


SYSTEM_PROMPT = (
    "You are a tactical AI controlling a unit in a battle. "
    "Pick the best action number. Reply ONLY with the number."
)


def build_prompt(board_state: str, actions: list[Action]) -> str:
    """Build the full prompt for the AI model."""
    lines = [board_state, "", "Actions:"]
    for i, action in enumerate(actions, 1):
        lines.append(f"  {i}. {action.description}")
    lines.append("")
    lines.append("Choose action number:")
    return "\n".join(lines)
