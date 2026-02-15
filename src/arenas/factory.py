"""Factory for creating terrain arenas.

Arenas define the physical world geometry—ground planes, corridors
with obstacles, concave bowl terrains, etc.  A walker is attached to
the arena as a free entity before the Composer environment is compiled.

Supported arenas:
    - ``floor``: flat ground plane (simplest)
    - ``gaps_corridor``: platforms separated by gaps
    - ``walls_corridor``: walls along a corridor
    - ``bowl``: concave terrain for escape tasks

Example::

    arena = create_arena("gaps_corridor", corridor_length=40, gap_length=2.5)
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional, Tuple

from dm_control.locomotion.arenas import (
    floors,
    corridors,
    bowl as bowl_module,
)

logger = logging.getLogger(__name__)

ARENA_TYPES = ("floor", "gaps_corridor", "walls_corridor", "bowl")


def create_arena(
    arena_type: str,
    *,
    # Floor
    floor_size: Tuple[float, float] = (8, 8),
    reflectance: float = 0.2,
    # Corridor (shared)
    corridor_width: float = 4,
    corridor_length: float = 40,
    # GapsCorridor
    platform_length: float = 1.0,
    gap_length: float = 2.5,
    # WallsCorridor
    wall_gap: float = 3.0,
    wall_width: float = 1.5,
    wall_height: float = 3.0,
    # Bowl
    bowl_size: Tuple[float, float] = (10, 10),
) -> Any:
    """Create and return a terrain arena.

    Args:
        arena_type: One of ``ARENA_TYPES``.
        floor_size: Half-extents ``(x, y)`` for Floor arenas.
        reflectance: Ground reflectance for Floor arenas.
        corridor_width: Width of corridor arenas.
        corridor_length: Length of corridor arenas.
        platform_length: Platform length between gaps (GapsCorridor).
        gap_length: Gap length (GapsCorridor).
        wall_gap: Gap between successive walls (WallsCorridor).
        wall_width: Width of wall obstacles (WallsCorridor).
        wall_height: Height of wall obstacles (WallsCorridor).
        bowl_size: Half-extents ``(x, y)`` for Bowl arenas.

    Returns:
        An ``Arena`` instance (a ``composer.Arena`` subclass).

    Raises:
        ValueError: If *arena_type* is not recognised.
    """
    if arena_type == "floor":
        logger.info("Creating Floor arena, size=%s", floor_size)
        arena = floors.Floor(size=floor_size, reflectance=reflectance)
    elif arena_type == "gaps_corridor":
        logger.info(
            "Creating GapsCorridor arena, length=%s, gap=%s",
            corridor_length,
            gap_length,
        )
        arena = corridors.GapsCorridor(
            platform_length=platform_length,
            gap_length=gap_length,
            corridor_width=corridor_width,
            corridor_length=corridor_length,
        )
    elif arena_type == "walls_corridor":
        logger.info(
            "Creating WallsCorridor arena, length=%s, wall_gap=%s",
            corridor_length,
            wall_gap,
        )
        arena = corridors.WallsCorridor(
            corridor_width=corridor_width,
            corridor_length=corridor_length,
            wall_gap=wall_gap,
            wall_width=wall_width,
            wall_height=wall_height,
        )
    elif arena_type == "bowl":
        logger.info("Creating Bowl arena, size=%s", bowl_size)
        arena = bowl_module.Bowl(size=bowl_size)
    else:
        raise ValueError(
            f"Unknown arena_type={arena_type!r}. Choose from {ARENA_TYPES}"
        )

    return arena
