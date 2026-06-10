from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class joint_group_command_t:
    """Shim message for joint group commands."""

    cmd: List[float]
    name: str


@dataclass
class joint_state_t:
    """Shim message for joint states."""

    position: List[float]

