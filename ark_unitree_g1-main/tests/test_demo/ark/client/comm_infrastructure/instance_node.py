from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional, Type


@dataclass
class _Publisher:
    topic: str
    msg_type: Type[Any]

    def publish(self, msg: Any) -> None:
        # Offline shim: just keep it lightweight and visible.
        print(f"[ark-shim] publish topic={self.topic} type={getattr(self.msg_type, '__name__', self.msg_type)} msg={msg}")


class InstanceNode:
    """Minimal stand-in for Ark InstanceNode used by demo scripts.

    The upstream "ark" project provides networking + pub/sub. For IsaacLab demo
    runs we only need the API surface used in `demo_pick_place.py`.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self._subs: Dict[str, Callable[..., Any]] = {}

    def create_publisher(self, topic: str, msg_type: Type[Any]) -> _Publisher:
        return _Publisher(topic=topic, msg_type=msg_type)

    def create_subscriber(
        self,
        topic: str,
        msg_type: Type[Any],
        callback: Callable[[float, str, Any], Any],
    ) -> None:
        # Offline shim: store callback; no background IO.
        self._subs[topic] = callback

    # Convenience for tests: allow injecting a message into a subscriber.
    def _inject(self, topic: str, msg: Any, t: float = 0.0) -> None:
        cb = self._subs.get(topic)
        if cb is None:
            return
        cb(t, topic, msg)

