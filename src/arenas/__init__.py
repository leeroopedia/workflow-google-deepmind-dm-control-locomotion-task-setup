"""Terrain arena construction and configuration.

Provides factory functions for building locomotion arenas
(floors, corridors, bowls) used as the physical world in
Composer environments.
"""

from src.arenas.factory import create_arena, ARENA_TYPES

__all__ = ["create_arena", "ARENA_TYPES"]
