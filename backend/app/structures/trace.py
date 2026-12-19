"""Shared helpers for recording step-by-step operation traces."""

from __future__ import annotations

from copy import deepcopy
from typing import Any


class Tracer:
    """Collects visualization frames while a structure mutates."""

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled
        self.steps: list[dict[str, Any]] = []
        self.comparisons = 0
        self.swaps = 0
        self.rotations = 0
        self.visits = 0
        self.probes = 0

    def capture(self, snapshot: dict[str, Any] | None) -> dict[str, Any]:
        if not self.enabled or snapshot is None:
            return {}
        return snapshot

    def record(
        self,
        action: str,
        message: str,
        snapshot: dict[str, Any],
        highlight: list[Any] | None = None,
        extra: dict[str, Any] | None = None,
    ) -> None:
        if not self.enabled:
            return
        frame: dict[str, Any] = {
            "index": len(self.steps),
            "action": action,
            "message": message,
            "highlight": highlight or [],
            "snapshot": deepcopy(snapshot),
        }
        if extra:
            frame.update(extra)
        self.steps.append(frame)

    def metrics(self) -> dict[str, int]:
        return {
            "steps": len(self.steps),
            "comparisons": self.comparisons,
            "swaps": self.swaps,
            "rotations": self.rotations,
            "visits": self.visits,
        }
