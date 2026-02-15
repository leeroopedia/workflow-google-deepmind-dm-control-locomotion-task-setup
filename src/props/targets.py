"""Target sphere creation for locomotion tasks.

Target spheres act as visual goal indicators that detect walker
contact.  They are typically used by tasks like GoToTarget and
ManyGoalsMaze.

Example::

    target = create_target_sphere(radius=0.3, rgb1=(1, 0, 0))
"""

from __future__ import annotations

import logging
from typing import Tuple

from dm_control.locomotion.props.target_sphere import (
    TargetSphere,
    TargetSphereTwoTouch,
)

logger = logging.getLogger(__name__)


def create_target_sphere(
    radius: float = 0.3,
    height_above_ground: float = 0.0,
    rgb1: Tuple[float, float, float] = (0, 0.4, 0),
    rgb2: Tuple[float, float, float] = (0, 0.7, 0),
    two_touch: bool = False,
    name: str = "target",
) -> TargetSphere:
    """Create a target sphere entity.

    Args:
        radius: Sphere radius in metres.
        height_above_ground: Vertical offset from the ground plane.
        rgb1: Primary colour (RGB, 0-1).
        rgb2: Secondary colour (RGB, 0-1).
        two_touch: If ``True``, create a ``TargetSphereTwoTouch`` that
            requires two separate contacts to activate.
        name: MJCF entity name.

    Returns:
        A ``TargetSphere`` or ``TargetSphereTwoTouch`` instance.
    """
    if two_touch:
        logger.info("Creating TargetSphereTwoTouch, radius=%.2f", radius)
        return TargetSphereTwoTouch(
            radius=radius,
            height_above_ground=height_above_ground,
            name=name,
        )

    logger.info("Creating TargetSphere, radius=%.2f", radius)
    return TargetSphere(
        radius=radius,
        height_above_ground=height_above_ground,
        rgb1=rgb1,
        rgb2=rgb2,
        name=name,
    )
