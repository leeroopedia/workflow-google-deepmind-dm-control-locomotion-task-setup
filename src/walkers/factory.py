"""Factory for creating walker entities.

Each walker wraps a MuJoCo MJCF model and provides actuators,
proprioceptive observables, and body-frame information required
by locomotion tasks.

Supported walkers:
    - ``cmu_humanoid``: 56-joint full-body humanoid (position control)
    - ``rat``: 65-joint biomechanical rodent
    - ``ant``: lightweight 4-legged quadruped
    - ``jumping_ball``: minimal ball agent for testing

Example::

    walker = create_walker("cmu_humanoid")
    print(walker.mjcf_model)
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from dm_control.locomotion.walkers import (
    cmu_humanoid,
    rodent,
    ant as ant_module,
    jumping_ball,
)

logger = logging.getLogger(__name__)

WALKER_TYPES = ("cmu_humanoid", "rat", "ant", "jumping_ball")


def create_walker(
    walker_type: str,
    observable_options: Optional[Dict[str, Any]] = None,
    name: str = "walker",
) -> Any:
    """Create and return a walker entity.

    Args:
        walker_type: One of ``WALKER_TYPES``.
        observable_options: Optional dict passed to walkers that accept
            ``observable_options`` (CMU humanoid, rat).  Keys are
            observable names, values are dicts of settings
            (e.g. ``{"egocentric_camera": {"enabled": True}}``).
        name: MJCF entity name.

    Returns:
        A ``Walker`` instance (a ``composer.Entity`` subclass).

    Raises:
        ValueError: If *walker_type* is not recognised.
    """
    observable_options = observable_options or {}

    if walker_type == "cmu_humanoid":
        logger.info("Creating CMU humanoid (position-controlled) walker")
        walker = cmu_humanoid.CMUHumanoidPositionControlled(
            observable_options=observable_options,
            name=name,
        )
    elif walker_type == "rat":
        logger.info("Creating Rat walker")
        walker = rodent.Rat(
            observable_options=observable_options,
            name=name,
        )
    elif walker_type == "ant":
        logger.info("Creating Ant walker")
        walker = ant_module.Ant(name=name)
    elif walker_type == "jumping_ball":
        logger.info("Creating JumpingBallWithHead walker")
        walker = jumping_ball.JumpingBallWithHead(name=name)
    else:
        raise ValueError(
            f"Unknown walker_type={walker_type!r}. "
            f"Choose from {WALKER_TYPES}"
        )

    logger.info(
        "Walker created: type=%s, actuators=%d",
        walker_type,
        len(walker.actuators),
    )
    return walker
