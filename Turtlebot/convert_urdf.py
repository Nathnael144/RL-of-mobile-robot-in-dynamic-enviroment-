#!/usr/bin/env python3
"""Re-convert TurtleBot3 Burger URDF → USD with proper mesh visuals.

Run with:
    ./isaaclab.sh -p Turtlebot/convert_urdf.py
"""
from __future__ import annotations
import os
import sys

# Launch a headless Isaac Sim app for the converter
from isaaclab.app import AppLauncher
app_launcher = AppLauncher(headless=True)
simulation_app = app_launcher.app

from isaaclab.sim.converters import UrdfConverter, UrdfConverterCfg

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
URDF_PATH = os.path.join(
    _THIS_DIR, "turtlebot3", "turtlebot3_description", "urdf", "turtlebot3_burger.urdf"
)
OUTPUT_DIR = os.path.join(
    _THIS_DIR, "turtlebot3", "turtlebot3_description", "urdf", "turtlebot3_burger_fresh"
)
os.makedirs(OUTPUT_DIR, exist_ok=True)

OUTPUT_USD = os.path.join(OUTPUT_DIR, "turtlebot3_burger.usd")

print(f"URDF : {URDF_PATH}")
print(f"Output: {OUTPUT_USD}")

cfg = UrdfConverterCfg(
    asset_path=URDF_PATH,
    usd_dir=OUTPUT_DIR,
    usd_file_name="turtlebot3_burger.usd",
    force_usd_conversion=True,
    make_instanceable=False,
    fix_base=False,
    merge_fixed_joints=False,
    joint_drive=UrdfConverterCfg.JointDriveCfg(
        target_type="velocity",
        gains=UrdfConverterCfg.JointDriveCfg.PDGainsCfg(
            stiffness=0.0,
            damping=1.5,
        ),
    ),
)

converter = UrdfConverter(cfg)
usd_path = converter.usd_path

print(f"\n✓ USD written to: {usd_path}\n")
print("Contents:")
for root, dirs, files in os.walk(OUTPUT_DIR):
    for f in sorted(files):
        fpath = os.path.join(root, f)
        sz = os.path.getsize(fpath)
        rel = os.path.relpath(fpath, OUTPUT_DIR)
        print(f"  {rel:60s}  {sz:>10,d} bytes")

simulation_app.close()
