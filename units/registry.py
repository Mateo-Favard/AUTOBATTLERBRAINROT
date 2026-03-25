from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from units.base import Unit

UNIT_REGISTRY: dict[str, type[Unit]] = {}


def register_unit(name: str) -> Any:
    """Decorator to register a unit class under a given name."""
    def decorator(cls: type[Unit]) -> type[Unit]:
        UNIT_REGISTRY[name] = cls
        return cls
    return decorator


def create_unit(name: str, **kwargs: Any) -> Unit:
    """Create a unit instance by registered name."""
    if name not in UNIT_REGISTRY:
        raise ValueError(f"Unknown unit type: {name}. Available: {list(UNIT_REGISTRY.keys())}")
    return UNIT_REGISTRY[name](**kwargs)
