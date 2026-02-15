#!/usr/bin/env python3
"""Build and run a locomotion environment with random actions.

This is the main entry point for the Locomotion Task Setup workflow.
It reads a YAML configuration, builds the full environment (walker +
arena + task), prints specs, and runs a short episode with random
actions to verify everything works.

Usage:
    python scripts/run_locomotion.py
    python scripts/run_locomotion.py --config config/default.yaml
    python scripts/run_locomotion.py --walker ant --arena floor --task go_to_target
    python scripts/run_locomotion.py --help
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import numpy as np

# Ensure the project root is on sys.path
_PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from src.utils.config import load_config
from src.environment_builder import build_environment
from src.utils.inspection import inspect_environment

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to YAML config file (default: config/default.yaml)",
    )
    parser.add_argument(
        "--walker",
        type=str,
        default=None,
        choices=["cmu_humanoid", "rat", "ant", "jumping_ball"],
        help="Override walker type from config.",
    )
    parser.add_argument(
        "--arena",
        type=str,
        default=None,
        choices=["floor", "gaps_corridor", "walls_corridor", "bowl"],
        help="Override arena type from config.",
    )
    parser.add_argument(
        "--task",
        type=str,
        default=None,
        choices=["run_through_corridor", "go_to_target", "escape"],
        help="Override task type from config.",
    )
    parser.add_argument(
        "--time-limit",
        type=float,
        default=None,
        help="Override episode time limit (seconds).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Override random seed.",
    )
    parser.add_argument(
        "--num-episodes",
        type=int,
        default=1,
        help="Number of episodes to run (default: 1).",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=500,
        help="Maximum steps per episode (default: 500).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # Load config
    cfg = load_config(args.config)

    # Apply CLI overrides
    if args.walker:
        cfg.setdefault("walker", {})["type"] = args.walker
    if args.arena:
        cfg.setdefault("arena", {})["type"] = args.arena
    if args.task:
        cfg.setdefault("task", {})["type"] = args.task
    if args.time_limit is not None:
        cfg.setdefault("environment", {})["time_limit"] = args.time_limit
    if args.seed is not None:
        cfg.setdefault("environment", {})["random_seed"] = args.seed

    logger.info("Starting Locomotion Task Setup")
    logger.info(
        "  Walker: %s | Arena: %s | Task: %s",
        cfg.get("walker", {}).get("type", "cmu_humanoid"),
        cfg.get("arena", {}).get("type", "floor"),
        cfg.get("task", {}).get("type", "go_to_target"),
    )

    # Build environment
    env = build_environment(cfg)

    # Inspect specs
    inspect_environment(env, num_steps=10)

    # Run episodes
    action_spec = env.action_spec()
    for ep in range(args.num_episodes):
        logger.info("=== Episode %d/%d ===", ep + 1, args.num_episodes)
        timestep = env.reset()
        total_reward = 0.0
        step = 0

        while not timestep.last() and step < args.max_steps:
            action = np.random.uniform(
                action_spec.minimum,
                action_spec.maximum,
                size=action_spec.shape,
            ).astype(action_spec.dtype)
            timestep = env.step(action)
            total_reward += timestep.reward or 0.0
            step += 1

        logger.info(
            "  Episode %d finished: steps=%d, total_reward=%.4f",
            ep + 1,
            step,
            total_reward,
        )

    env.close()
    logger.info("Completed successfully!")


if __name__ == "__main__":
    main()
