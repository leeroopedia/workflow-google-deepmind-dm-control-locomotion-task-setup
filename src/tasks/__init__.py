"""Locomotion task construction and configuration.

Provides factory functions for creating locomotion tasks that
define reward functions, termination conditions, and episode
initialization for Composer environments.
"""

from src.tasks.factory import create_task, TASK_TYPES

__all__ = ["create_task", "TASK_TYPES"]
