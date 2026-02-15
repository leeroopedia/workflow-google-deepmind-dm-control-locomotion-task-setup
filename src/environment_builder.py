"""High-level environment builder.

Orchestrates the six-step locomotion task setup workflow:

1. Select and configure a walker
2. Build a terrain arena
3. Define the locomotion task
4. (Optional) configure props/targets
5. Assemble the Composer environment
6. (Optional) launch the viewer

Example::

    from src.environment_builder import build_environment
    env = build_environment(config)
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

import numpy as np
from dm_control import composer

from src.walkers.factory import create_walker
from src.arenas.factory import create_arena
from src.tasks.factory import create_task

logger = logging.getLogger(__name__)


def build_environment(config: Dict[str, Any]) -> composer.Environment:
    """Build a locomotion Composer environment from a configuration dict.

    The configuration dict should match the schema of
    ``config/default.yaml``.

    Args:
        config: Configuration dictionary with ``walker``, ``arena``,
            ``task``, and ``environment`` sections.

    Returns:
        A ``composer.Environment`` ready for RL interaction.
    """
    walker_cfg = config.get("walker", {})
    arena_cfg = config.get("arena", {})
    task_cfg = config.get("task", {})
    env_cfg = config.get("environment", {})

    # --- Step 1: Select and configure walker ---
    walker_type = walker_cfg.get("type", "cmu_humanoid")
    observable_options = walker_cfg.get("observable_options", {})
    walker = create_walker(
        walker_type=walker_type,
        observable_options=observable_options if observable_options else None,
    )
    logger.info("Step 1 complete: Walker '%s' created.", walker_type)

    # --- Step 2: Build terrain arena ---
    arena_type = arena_cfg.get("type", "floor")
    arena_params = arena_cfg.get(arena_type, {})
    arena_kwargs = _map_arena_kwargs(arena_type, arena_params)
    arena = create_arena(arena_type, **arena_kwargs)
    logger.info("Step 2 complete: Arena '%s' created.", arena_type)

    # --- Step 3: Define locomotion task ---
    task_type = task_cfg.get("type", "go_to_target")
    task_params = task_cfg.get(task_type, {})
    physics_timestep = env_cfg.get("physics_timestep", 0.005)
    control_timestep = env_cfg.get("control_timestep", 0.03)
    task = create_task(
        task_type,
        walker=walker,
        arena=arena,
        physics_timestep=physics_timestep,
        control_timestep=control_timestep,
        **task_params,
    )
    logger.info("Step 3 complete: Task '%s' created.", task_type)

    # --- Step 4: Props/targets are handled internally by the task ---
    logger.info("Step 4: Props/targets configured by task internally.")

    # --- Step 5: Assemble Composer environment ---
    time_limit = env_cfg.get("time_limit", 30)
    random_seed = env_cfg.get("random_seed", None)
    strip_singleton = env_cfg.get("strip_singleton_obs_buffer_dim", True)

    random_state = np.random.RandomState(random_seed) if random_seed else None

    env = composer.Environment(
        task=task,
        time_limit=time_limit,
        random_state=random_state,
        strip_singleton_obs_buffer_dim=strip_singleton,
    )
    logger.info(
        "Step 5 complete: Composer environment assembled "
        "(time_limit=%s, seed=%s).",
        time_limit,
        random_seed,
    )

    return env


def _map_arena_kwargs(
    arena_type: str, params: Dict[str, Any]
) -> Dict[str, Any]:
    """Map arena config section to ``create_arena`` keyword arguments."""
    mapping = {
        "floor": {
            "size": "floor_size",
            "reflectance": "reflectance",
        },
        "gaps_corridor": {
            "corridor_width": "corridor_width",
            "corridor_length": "corridor_length",
            "platform_length": "platform_length",
            "gap_length": "gap_length",
        },
        "walls_corridor": {
            "corridor_width": "corridor_width",
            "corridor_length": "corridor_length",
            "wall_gap": "wall_gap",
            "wall_width": "wall_width",
            "wall_height": "wall_height",
        },
        "bowl": {
            "size": "bowl_size",
        },
    }

    type_map = mapping.get(arena_type, {})
    kwargs = {}
    for cfg_key, kwarg_key in type_map.items():
        if cfg_key in params:
            value = params[cfg_key]
            if isinstance(value, list):
                value = tuple(value)
            kwargs[kwarg_key] = value
    return kwargs
