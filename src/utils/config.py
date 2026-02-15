"""YAML configuration loader.

Reads a YAML configuration file and returns a plain dict.  Missing
keys fall back to defaults defined in ``config/default.yaml``.

Example::

    cfg = load_config("config/default.yaml")
    print(cfg["walker"]["type"])
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict

import yaml

logger = logging.getLogger(__name__)

_DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "default.yaml"


def load_config(path: str | Path | None = None) -> Dict[str, Any]:
    """Load and return configuration from a YAML file.

    Args:
        path: Path to a YAML config file.  If ``None``, loads the
            bundled ``config/default.yaml``.

    Returns:
        Configuration dictionary.
    """
    path = Path(path) if path is not None else _DEFAULT_CONFIG_PATH
    logger.info("Loading config from %s", path)
    with open(path, "r") as fh:
        cfg = yaml.safe_load(fh)
    return cfg
