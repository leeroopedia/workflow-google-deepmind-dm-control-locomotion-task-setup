#!/usr/bin/env python3
"""Inspect action and observation specs for a locomotion environment.

Builds the environment and prints detailed spec information without
running a full episode.  Useful for understanding the dimensions of
the observation and action spaces before writing an RL agent.

Usage:
    python scripts/inspect_specs.py
    python scripts/inspect_specs.py --walker ant --arena floor --task go_to_target
    python scripts/inspect_specs.py --help
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from src.utils.config import load_config
from src.environment_builder import build_environment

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
    parser.add_argument("--config", type=str, default=None)
    parser.add_argument(
        "--walker",
        type=str,
        default=None,
        choices=["cmu_humanoid", "rat", "ant", "jumping_ball"],
    )
    parser.add_argument(
        "--arena",
        type=str,
        default=None,
        choices=["floor", "gaps_corridor", "walls_corridor", "bowl"],
    )
    parser.add_argument(
        "--task",
        type=str,
        default=None,
        choices=["run_through_corridor", "go_to_target", "escape"],
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cfg = load_config(args.config)

    if args.walker:
        cfg.setdefault("walker", {})["type"] = args.walker
    if args.arena:
        cfg.setdefault("arena", {})["type"] = args.arena
    if args.task:
        cfg.setdefault("task", {})["type"] = args.task

    walker_type = cfg.get("walker", {}).get("type", "cmu_humanoid")
    arena_type = cfg.get("arena", {}).get("type", "floor")
    task_type = cfg.get("task", {}).get("type", "go_to_target")

    logger.info("Building environment: walker=%s, arena=%s, task=%s",
                walker_type, arena_type, task_type)

    env = build_environment(cfg)

    # Action spec
    action_spec = env.action_spec()
    print("\n===== ACTION SPEC =====")
    print(f"  Shape   : {action_spec.shape}")
    print(f"  Dtype   : {action_spec.dtype}")
    print(f"  Minimum : {action_spec.minimum}")
    print(f"  Maximum : {action_spec.maximum}")

    # Observation spec
    obs_spec = env.observation_spec()
    print("\n===== OBSERVATION SPEC =====")
    total_obs_dim = 0
    for key, spec in sorted(obs_spec.items()):
        print(f"  {key:45s} shape={str(spec.shape):15s} dtype={spec.dtype}")
        if len(spec.shape) == 1:
            total_obs_dim += spec.shape[0]
        elif len(spec.shape) == 0:
            total_obs_dim += 1

    print(f"\n  Total flat observation dimension (approx): {total_obs_dim}")
    print(f"  Number of observation keys: {len(obs_spec)}")

    # Control and physics timestep
    print(f"\n===== TIMESTEPS =====")
    print(f"  Control timestep : {env.control_timestep():.4f} s")

    env.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
