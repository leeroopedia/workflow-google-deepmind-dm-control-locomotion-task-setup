"""Environment inspection helpers.

Provides ``inspect_environment`` which prints action and observation
specs in a human-readable format, and runs a short random-action
episode to verify the environment is functional.

Example::

    inspect_environment(env, num_steps=50)
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)


def inspect_environment(env: Any, num_steps: int = 10) -> None:
    """Print specs and run a short validation episode.

    Args:
        env: A ``dm_env.Environment`` instance.
        num_steps: Number of random-action steps to execute.
    """
    action_spec = env.action_spec()
    obs_spec = env.observation_spec()

    logger.info("=== Action Spec ===")
    logger.info("  shape : %s", action_spec.shape)
    logger.info("  dtype : %s", action_spec.dtype)
    logger.info("  min   : %s", action_spec.minimum)
    logger.info("  max   : %s", action_spec.maximum)

    logger.info("=== Observation Spec ===")
    for key, spec in obs_spec.items():
        logger.info("  %-40s shape=%-15s dtype=%s", key, spec.shape, spec.dtype)

    logger.info("=== Validation Episode (%d steps) ===", num_steps)
    timestep = env.reset()
    total_reward = 0.0

    for step_idx in range(num_steps):
        action = np.random.uniform(
            action_spec.minimum, action_spec.maximum, size=action_spec.shape
        ).astype(action_spec.dtype)
        timestep = env.step(action)
        reward = timestep.reward or 0.0
        total_reward += reward
        if timestep.last():
            logger.info("  Episode ended at step %d", step_idx + 1)
            break

    logger.info("  Total reward over %d steps: %.4f", num_steps, total_reward)
    logger.info("Validation episode completed successfully.")
