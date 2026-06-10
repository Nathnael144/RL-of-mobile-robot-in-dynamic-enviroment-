from __future__ import annotations

from arktypes import joint_group_command_t


def joint_group_command(cmd: list[float], name: str) -> joint_group_command_t:
    return joint_group_command_t(cmd=cmd, name=name)

