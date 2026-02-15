"""Smoke tests for walker, arena, and task factories.

These tests verify that each factory creates valid objects without
raising exceptions.  They do NOT test RL training convergence.
"""

from __future__ import annotations

import unittest

from src.walkers.factory import create_walker, WALKER_TYPES
from src.arenas.factory import create_arena, ARENA_TYPES
from src.tasks.factory import create_task, TASK_TYPES


class TestWalkerFactory(unittest.TestCase):
    """Verify each walker type can be instantiated."""

    def test_all_walker_types_listed(self):
        self.assertIn("cmu_humanoid", WALKER_TYPES)
        self.assertIn("ant", WALKER_TYPES)

    def test_create_ant(self):
        walker = create_walker("ant")
        self.assertTrue(hasattr(walker, "actuators"))
        self.assertGreater(len(walker.actuators), 0)

    def test_create_jumping_ball(self):
        walker = create_walker("jumping_ball")
        self.assertTrue(hasattr(walker, "actuators"))

    def test_invalid_walker_type_raises(self):
        with self.assertRaises(ValueError):
            create_walker("nonexistent_walker")


class TestArenaFactory(unittest.TestCase):
    """Verify each arena type can be instantiated."""

    def test_create_floor(self):
        arena = create_arena("floor")
        self.assertTrue(hasattr(arena, "mjcf_model"))

    def test_create_gaps_corridor(self):
        arena = create_arena("gaps_corridor", corridor_length=20)
        self.assertTrue(hasattr(arena, "mjcf_model"))

    def test_invalid_arena_type_raises(self):
        with self.assertRaises(ValueError):
            create_arena("nonexistent_arena")


class TestTaskFactory(unittest.TestCase):
    """Verify each task type can be instantiated with ant + floor."""

    def _make_walker_arena(self):
        walker = create_walker("ant")
        arena = create_arena("floor")
        return walker, arena

    def test_create_go_to_target(self):
        walker, arena = self._make_walker_arena()
        task = create_task("go_to_target", walker=walker, arena=arena)
        self.assertTrue(hasattr(task, "get_reward"))

    def test_create_run_through_corridor(self):
        walker = create_walker("ant")
        arena = create_arena("gaps_corridor")
        task = create_task(
            "run_through_corridor", walker=walker, arena=arena
        )
        self.assertTrue(hasattr(task, "get_reward"))

    def test_invalid_task_type_raises(self):
        walker, arena = self._make_walker_arena()
        with self.assertRaises(ValueError):
            create_task("nonexistent_task", walker=walker, arena=arena)


if __name__ == "__main__":
    unittest.main()
