"""Factory for creating locomotion tasks.

Tasks define the reward function, termination conditions, and
episode initialisation for a given walker-arena combination.

Supported tasks:
    - ``run_through_corridor``: velocity-tracking reward in a corridor
    - ``go_to_target``: distance-based reward for target reaching
    - ``escape``: maximize displacement from the origin

Example::

    task = create_task(
        "go_to_target", walker=walker, arena=arena, distance_tolerance=1.0
    )
"""

from __future__ import annotations

import logging
from typing import Any, Optional, Tuple

from dm_control.locomotion.tasks import (
    corridors as corridor_tasks,
    go_to_target as go_to_target_module,
    escape as escape_module,
)

logger = logging.getLogger(__name__)

TASK_TYPES = ("run_through_corridor", "go_to_target", "escape")


def create_task(
    task_type: str,
    *,
    walker: Any,
    arena: Any,
    # Shared
    physics_timestep: float = 0.005,
    control_timestep: float = 0.03,
    # RunThroughCorridor
    target_velocity: float = 3.0,
    contact_termination: bool = True,
    terminate_at_height: float = -0.5,
    walker_spawn_position: Tuple[float, float, float] = (0, 0, 0),
    walker_spawn_rotation: Optional[float] = None,
    # GoToTarget
    moving_target: bool = False,
    target_relative: bool = False,
    distance_tolerance: float = 1.0,
) -> Any:
    """Create and return a locomotion task.

    Args:
        task_type: One of ``TASK_TYPES``.
        walker: Walker entity instance.
        arena: Arena instance.
        physics_timestep: MuJoCo simulation timestep (seconds).
        control_timestep: Agent control timestep (seconds).
        target_velocity: Desired forward speed (RunThroughCorridor).
        contact_termination: End on bad contacts (RunThroughCorridor).
        terminate_at_height: Height threshold for fall (RunThroughCorridor).
        walker_spawn_position: Initial ``(x, y, z)`` position.
        walker_spawn_rotation: Initial yaw rotation (radians).
        moving_target: Reposition target after reaching (GoToTarget).
        target_relative: Spawn target relative to walker (GoToTarget).
        distance_tolerance: How close counts as "reached" (GoToTarget).

    Returns:
        A ``composer.Task`` instance.

    Raises:
        ValueError: If *task_type* is not recognised.
    """
    if task_type == "run_through_corridor":
        logger.info(
            "Creating RunThroughCorridor task, target_velocity=%.1f",
            target_velocity,
        )
        task = corridor_tasks.RunThroughCorridor(
            walker=walker,
            arena=arena,
            walker_spawn_position=walker_spawn_position,
            walker_spawn_rotation=walker_spawn_rotation,
            target_velocity=target_velocity,
            contact_termination=contact_termination,
            terminate_at_height=terminate_at_height,
            physics_timestep=physics_timestep,
            control_timestep=control_timestep,
        )
    elif task_type == "go_to_target":
        logger.info(
            "Creating GoToTarget task, distance_tolerance=%.1f",
            distance_tolerance,
        )
        task = go_to_target_module.GoToTarget(
            walker=walker,
            arena=arena,
            moving_target=moving_target,
            target_relative=target_relative,
            distance_tolerance=distance_tolerance,
            physics_timestep=physics_timestep,
            control_timestep=control_timestep,
        )
    elif task_type == "escape":
        logger.info("Creating Escape task")
        task = escape_module.Escape(
            walker=walker,
            arena=arena,
            physics_timestep=physics_timestep,
            control_timestep=control_timestep,
        )
    else:
        raise ValueError(
            f"Unknown task_type={task_type!r}. Choose from {TASK_TYPES}"
        )

    return task
