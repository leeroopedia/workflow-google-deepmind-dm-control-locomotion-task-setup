# Locomotion Task Setup for dm_control

> Build locomotion RL environments by combining walker agents, terrain arenas, and locomotion tasks using the dm_control Composer framework.

## Overview

### What is this?

This project provides a streamlined workflow for constructing locomotion reinforcement learning environments with [dm_control](https://github.com/google-deepmind/dm_control). It wraps the dm_control locomotion library into a configuration-driven pipeline so you can assemble a walker (humanoid, rat, ant, or ball), a terrain (floor, corridor, bowl), and a task (run, reach target, escape) with a single command.

### Why use this?

Setting up a dm_control locomotion environment from scratch requires knowing which walker classes to import, how to pair them with compatible arenas, and how to wire together the Composer task, physics timestep, and observation system. This project encapsulates those decisions behind a YAML config and CLI flags, letting you focus on the RL algorithm instead of environment plumbing.

### When to use this?

Use this workflow when you need to:

- Prototype a locomotion policy on a specific walker/terrain combination
- Compare RL algorithms across different body morphologies or terrains
- Inspect observation and action specs before writing an agent
- Quickly visualise a locomotion environment in the dm_control viewer

**Example use cases:**

- Train a humanoid to run through a corridor with wall obstacles
- Benchmark a locomotion algorithm on the ant walker across floor and bowl terrains
- Inspect the 56-joint CMU humanoid observation space before designing a neural network

---

## Quick Start

### Prerequisites

- Python 3.10+
- MuJoCo 3.0+ (installed automatically with `dm_control`)
- A display server (X11/Wayland) for the interactive viewer (optional)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-google-deepmind-dm-control-locomotion-task-setup.git
cd workflow-google-deepmind-dm-control-locomotion-task-setup
pip install -r requirements.txt
```

### Basic Usage

```bash
# Run a locomotion environment with default config (CMU humanoid + floor + GoToTarget)
python scripts/run_locomotion.py

# Use a lightweight walker for fast iteration
python scripts/run_locomotion.py --walker ant --arena floor --task go_to_target

# Inspect observation and action specs
python scripts/inspect_specs.py --walker cmu_humanoid

# Launch the interactive viewer (requires display)
python scripts/visualize.py --walker ant --arena gaps_corridor --task run_through_corridor
```

---

## Project Structure

```
workflow-google-deepmind-dm-control-locomotion-task-setup/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default walker/arena/task/env settings
├── src/
│   ├── __init__.py
│   ├── environment_builder.py    # Orchestrates the 6-step workflow
│   ├── walkers/
│   │   ├── __init__.py
│   │   └── factory.py            # Walker creation (humanoid, rat, ant, ball)
│   ├── arenas/
│   │   ├── __init__.py
│   │   └── factory.py            # Arena creation (floor, corridors, bowl)
│   ├── tasks/
│   │   ├── __init__.py
│   │   └── factory.py            # Task creation (run, go_to_target, escape)
│   ├── props/
│   │   ├── __init__.py
│   │   └── targets.py            # Target sphere helpers
│   └── utils/
│       ├── __init__.py
│       ├── config.py             # YAML config loader
│       └── inspection.py         # Spec printing and validation episodes
├── scripts/
│   ├── run_locomotion.py         # Main entry: build env + run random episodes
│   ├── inspect_specs.py          # Print action/observation specs
│   └── visualize.py              # Launch interactive dm_control viewer
└── tests/
    ├── __init__.py
    └── test_factories.py         # Smoke tests for factories
```

**Why this structure?** Locomotion environment setup follows a clear pipeline — walker, arena, task, environment — so the `src/` directory mirrors those stages. Each stage has its own factory module, and `environment_builder.py` orchestrates them. Scripts provide distinct entry points (run, inspect, visualise) so users only load what they need.

---

## Configuration

All settings live in `config/default.yaml`. Copy it to create experiment-specific configs:

```bash
cp config/default.yaml config/my_experiment.yaml
python scripts/run_locomotion.py --config config/my_experiment.yaml
```

### Key Parameters

| Section | Parameter | Description | Default |
|---------|-----------|-------------|---------|
| `walker.type` | Walker morphology | `cmu_humanoid`, `rat`, `ant`, `jumping_ball` | `cmu_humanoid` |
| `arena.type` | Terrain type | `floor`, `gaps_corridor`, `walls_corridor`, `bowl` | `floor` |
| `task.type` | Locomotion objective | `run_through_corridor`, `go_to_target`, `escape` | `go_to_target` |
| `environment.time_limit` | Episode duration (s) | Max seconds per episode | `30` |
| `environment.physics_timestep` | MuJoCo sim step (s) | Simulation fidelity | `0.005` |
| `environment.control_timestep` | Agent control step (s) | How often the agent acts | `0.03` |
| `environment.random_seed` | RNG seed | Reproducibility | `42` |
| `task.run_through_corridor.target_velocity` | Target speed (m/s) | Desired forward velocity | `3.0` |
| `task.go_to_target.distance_tolerance` | Success radius (m) | How close counts as reached | `1.0` |

---

## Detailed Usage

### Step-by-Step Guide

The workflow follows six steps, matching the dm_control locomotion design:

1. **Select a walker** — Choose a body morphology (`cmu_humanoid`, `rat`, `ant`, `jumping_ball`). Each walker defines actuators, proprioceptive observables, and body kinematics.

2. **Build an arena** — Pick a terrain (`floor`, `gaps_corridor`, `walls_corridor`, `bowl`). The walker is attached to the arena as a free entity with a freejoint.

3. **Define a task** — Select the reward function and termination logic (`run_through_corridor`, `go_to_target`, `escape`). The task binds the walker to the arena and registers observables.

4. **Configure props** — Some tasks internally create target spheres or other props. The `src/props/` module exposes helpers if you need to customise them.

5. **Assemble the environment** — `composer.Environment` compiles the combined MJCF model, initialises physics, and provides the `dm_env` interface (`reset`, `step`, `action_spec`, `observation_spec`).

6. **Visualise or train** — Use `scripts/visualize.py` to launch the interactive viewer, or connect the environment to your RL training loop.

### Recommended Walker-Arena-Task Combinations

| Walker | Arena | Task | Description |
|--------|-------|------|-------------|
| `cmu_humanoid` | `walls_corridor` | `run_through_corridor` | Humanoid navigates wall obstacles |
| `cmu_humanoid` | `gaps_corridor` | `run_through_corridor` | Humanoid jumps over gaps |
| `cmu_humanoid` | `floor` | `go_to_target` | Humanoid walks to a target |
| `rat` | `bowl` | `escape` | Rat climbs out of bowl terrain |
| `rat` | `gaps_corridor` | `run_through_corridor` | Rat traverses small gaps |
| `ant` | `floor` | `go_to_target` | Fast-prototyping ant reaches target |
| `jumping_ball` | `floor` | `go_to_target` | Minimal test environment |

### Advanced Options

CLI flags override any config file setting:

```bash
# Full override example
python scripts/run_locomotion.py \
    --walker rat \
    --arena bowl \
    --task escape \
    --time-limit 20 \
    --seed 123 \
    --num-episodes 5 \
    --max-steps 1000
```

---

## Development

### Running Tests

```bash
python -m pytest tests/ -v
```

### Code Style

The codebase uses type hints, logging, and docstrings throughout. Source files follow a factory pattern for extensibility.

---

## References

- [dm_control repository](https://github.com/google-deepmind/dm_control) — the upstream library this workflow wraps
- [dm_control Locomotion README](https://github.com/google-deepmind/dm_control/blob/main/dm_control/locomotion/README.md) — detailed documentation of walkers, arenas, and tasks
- [Emergence of Locomotion Behaviours in Rich Environments](https://arxiv.org/abs/1707.02286) — foundational paper on locomotion tasks
- [dm_control: Software and Tasks for Continuous Control](https://arxiv.org/abs/2006.12983) — dm_control software paper

---

## License

This project is released under the Apache License 2.0, consistent with the dm_control upstream library.
