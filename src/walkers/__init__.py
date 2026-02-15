"""Walker entity construction and configuration.

Provides factory functions for creating locomotion walkers with
the dm_control Composer framework.
"""

from src.walkers.factory import create_walker, WALKER_TYPES

__all__ = ["create_walker", "WALKER_TYPES"]
