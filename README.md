# Reinforcement Learning for Reactive Mobile Robot Navigation in Cluttered Static and Dynamic Environments

**Author:** Nathnael Biresaw Mengist (MSc Researcher, Electronics & Control Systems, Kazakh-British Technical University — KBTU)  
**Platform:** NVIDIA Isaac Lab / Isaac Sim · PyTorch · RSL-RL (PPO) · ROS 2 · TurtleBot3 Burger

---

## Overview

This repository implements a **modular three-stage curriculum Reinforcement Learning (PPO) framework** for training a differential-drive mobile robot (**TurtleBot3 Burger**) to navigate collision-free through cluttered static and non-stationary dynamic environments in **NVIDIA Isaac Lab**.

> **Note on Repository Layout:** This workspace builds directly on top of NVIDIA Isaac Lab. All custom mobile-robot MDP formulations, differential-drive wheel physics actions, curriculum environments, and training/evaluation runners developed for this research live in **[`Turtlebot/turtlebot3_isaaclab/`](Turtlebot/turtlebot3_isaaclab/)**.

---

## Key Technical Contributions

1. **Physics-Accurate Differential-Drive Action Space ([`Turtlebot/turtlebot3_isaaclab/mdp/actions.py`](Turtlebot/turtlebot3_isaaclab/mdp/actions.py)):**
   - Replaces simplified dummy-joint non-holonomic approximations with a custom `DifferentialDriveAction` mapping linear and angular velocity commands $[v, \omega]$ directly to physical left/right wheel angular velocity targets:
     $$v_{\text{left}} = \frac{v - \omega d / 2}{R}, \qquad v_{\text{right}} = \frac{v + \omega d / 2}{R}$$
   - Preserves true wheel–ground contact dynamics for reliable sim-to-real ROS 2 transfer, paired with collision-risk velocity attenuation under tight obstacle proximity.

2. **185-D Robot-Centric Observation Vector ([`Turtlebot/turtlebot3_isaaclab/mdp/observations.py`](Turtlebot/turtlebot3_isaaclab/mdp/observations.py)):**
   - Body-frame linear velocity (2-D) and angular velocity (1-D)
   - Goal position expressed in the robot body frame (2-D)
   - 2-D 360° LiDAR range scan — **180 rays at 2° angular resolution** (180-D), configured to detect both static structural walls/pillars and moving rigid-body obstacles (`/DynObs`).

3. **Three-Stage Static-to-Dynamic Obstacle Curriculum ([`Turtlebot/turtlebot3_isaaclab/stages/`](Turtlebot/turtlebot3_isaaclab/stages/)):**
   - **Stage 1 (`stage1_empty_env_cfg.py`):** Open-arena USD physics, wheel-contact, and kinematics verification (`run_stage1.py`).
   - **Stage 2 (`stage2_static_env_cfg.py`):** $6 \times 6\text{ m}$ walled arena with cylindrical pillars and interior walls (`run_stage2.py`).
   - **Stage 3 (`stage3_dynamic_env_cfg.py`):** $8 \times 8\text{ m}$ arena adding randomized moving obstacles re-sampled at episode reset, augmented with **Time-to-Collision (`time_to_collision`)** and **Dynamic Clearance (`dynamic_clearance`)** reward shaping (`run_stage3.py`).

---

## Custom Module Directory

```text
Turtlebot/turtlebot3_isaaclab/
├── config/
│   └── robot_cfg.py                 # ArticulationCfg for TurtleBot3 Burger USD
├── mdp/
│   ├── actions.py                   # DifferentialDriveAction [v, w] -> wheel joint velocities
│   ├── observations.py              # 180-ray LiDAR, goal-in-body-frame, base velocities
│   ├── rewards.py                   # Goal shaping, collision penalty, TTC & dynamic clearance
│   └── terminations.py              # Goal reached, tilt/flip, and arena boundary checks
├── stages/
│   ├── stage1_empty_env_cfg.py      # Stage 1: spawn & kinematics verification
│   ├── stage2_static_env_cfg.py     # Stage 2: cluttered static obstacles
│   └── stage3_dynamic_env_cfg.py    # Stage 3: randomized moving obstacles
├── run_stage1.py                    # Stage 1 runner
├── run_stage2.py                    # Stage 2 parallel PPO training & evaluation
├── run_stage3.py                    # Stage 3 dynamic-obstacle PPO training & evaluation
└── play_ppo_record_lidar.py         # Policy rollout & LiDAR trajectory recorder
```

---

## Reward Structure

| Term | Weight | Formulation / Purpose |
|---|---:|---|
| `goal_distance` | `+2.0` | Dense progress shaping `1 - tanh(dist)` |
| `goal_reached` | `+10.0` | Terminal sparse bonus within `0.25 m` of target |
| `collision` | `-5.0` | Contact-sensor collision penalty |
| `time_to_collision` | `+1.0` | Stage 3 proactive safety shaping `tanh(min_range / (v_fwd * safe_ttc))` |
| `dynamic_clearance` | `-3.0` | Stage 3 proximity penalty when nearest obstacle `< 0.30 m` |
| `action_rate` | `-0.01` | $L_2$ command smoothness penalty |
| `ang_vel` | `-0.005` | Suppresses unnecessary oscillation/spinning |

---

## Quick Start

```bash
cd Turtlebot/turtlebot3_isaaclab

# 1. Verify USD physics & differential-drive wheel control
python run_stage1.py --headless --num_envs 64

# 2. Train Stage 2 PPO policy (cluttered static obstacles, 512 parallel envs)
python run_stage2.py --headless --mode train --num_envs 512 --max_iterations 1000

# 3. Train Stage 3 PPO policy (randomized dynamic obstacles)
python run_stage3.py --headless --mode train --num_envs 512 --max_iterations 2000

# 4. Evaluate trained policy with GUI visualization
python run_stage3.py --mode eval --checkpoint logs/stage3/model_2000.pt
```
