#!/usr/bin/env python3
"""Launch the interactive dm_control viewer for a locomotion environment.

Opens a GUI window with the configured locomotion environment.
Requires a display server (X11/Wayland) and an OpenGL backend
(GLFW or EGL).

Usage:
    python scripts/visualize.py
    python scripts/visualize.py --walker ant --arena floor --task go_to_target
    python scripts/visualize.py --config config/default.yaml
    python scripts/visualize.py --help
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
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to YAML config file (default: config/default.yaml).",
    )
    parser.add_argument(
        "--walker",
        type=str,
        default=None,
        choices=["cmu_humanoid", "rat", "ant", "jumping_ball"],
        help="Override walker type.",
    )
    parser.add_argument(
        "--arena",
        type=str,
        default=None,
        choices=["floor", "gaps_corridor", "walls_corridor", "bowl"],
        help="Override arena type.",
    )
    parser.add_argument(
        "--task",
        type=str,
        default=None,
        choices=["run_through_corridor", "go_to_target", "escape"],
        help="Override task type.",
    )
    parser.add_argument(
        "--title",
        type=str,
        default="Locomotion Explorer",
        help="Viewer window title.",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=1024,
        help="Viewer window width.",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=768,
        help="Viewer window height.",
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

    logger.info("Launching interactive viewer")
    logger.info(
        "  Walker: %s | Arena: %s | Task: %s",
        cfg.get("walker", {}).get("type", "cmu_humanoid"),
        cfg.get("arena", {}).get("type", "floor"),
        cfg.get("task", {}).get("type", "go_to_target"),
    )

    # Import viewer lazily — it requires a display.
    from dm_control import viewer

    def environment_loader():
        return build_environment(cfg)

    viewer.launch(
        environment_loader=environment_loader,
        title=args.title,
        width=args.width,
        height=args.height,
    )


if __name__ == "__main__":
    main()
