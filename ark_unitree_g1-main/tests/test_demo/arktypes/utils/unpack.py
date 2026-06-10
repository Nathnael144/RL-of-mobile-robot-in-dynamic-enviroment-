from __future__ import annotations

from arktypes import joint_state_t


def joint_state(msg) -> joint_state_t:
    # Accept either already-typed messages or simple dicts.
    if isinstance(msg, joint_state_t):
        return msg
    if isinstance(msg, dict) and "position" in msg:
        return joint_state_t(position=list(msg["position"]))
    # Fallback: try attribute access.
    pos = getattr(msg, "position", None)
    if pos is None:
        raise TypeError(f"Unsupported joint_state message type: {type(msg)}")
    return joint_state_t(position=list(pos))

