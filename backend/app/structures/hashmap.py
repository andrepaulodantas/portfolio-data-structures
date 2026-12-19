"""Open-addressing hash map with linear probing and operation traces."""

from __future__ import annotations

from typing import Any

from app.structures.trace import Tracer

_EMPTY = object()
_TOMBSTONE = object()


class HashMap:
    """Hash map using open addressing and linear probing."""

    def __init__(self, capacity: int = 8) -> None:
        if capacity < 4:
            raise ValueError("capacity must be at least 4")
        self.capacity = capacity
        self.size = 0
        self._keys: list[Any] = [_EMPTY] * capacity
        self._values: list[Any] = [_EMPTY] * capacity
        self.collisions = 0
        self.probes = 0

    def clear(self) -> None:
        self._keys = [_EMPTY] * self.capacity
        self._values = [_EMPTY] * self.capacity
        self.size = 0
        self.collisions = 0
        self.probes = 0

    def load_factor(self) -> float:
        return self.size / self.capacity

    def _trace_snapshot(self, tracer: Tracer) -> dict[str, Any]:
        return self.snapshot() if tracer.enabled else {}

    def snapshot(self) -> dict[str, Any]:
        buckets = []
        for index in range(self.capacity):
            key = self._keys[index]
            if key is _EMPTY:
                state = "empty"
                stored_key = None
                stored_value = None
            elif key is _TOMBSTONE:
                state = "tombstone"
                stored_key = None
                stored_value = None
            else:
                state = "occupied"
                stored_key = key
                stored_value = self._values[index]
            buckets.append(
                {
                    "index": index,
                    "state": state,
                    "key": stored_key,
                    "value": stored_value,
                }
            )
        return {
            "kind": "hashmap",
            "capacity": self.capacity,
            "size": self.size,
            "loadFactor": round(self.load_factor(), 3),
            "collisions": self.collisions,
            "buckets": buckets,
        }

    def put(self, key: str, value: str) -> dict[str, Any]:
        tracer = Tracer()
        if self.load_factor() >= 0.7:
            self._resize(self.capacity * 2, tracer)

        tracer.record(
            "start",
            f"Insert ({key!r} -> {value!r}) with linear probing.",
            self._trace_snapshot(tracer),
        )
        index = self._hash(key)
        first_tombstone: int | None = None
        for probe in range(self.capacity):
            slot = (index + probe) % self.capacity
            tracer.probes += 1
            self.probes += 1
            current = self._keys[slot]
            tracer.record(
                "probe",
                f"Probe slot {slot} for key {key!r}.",
                self._trace_snapshot(tracer),
                highlight=[slot],
                extra={"probe": probe},
            )
            if current is _EMPTY:
                target = first_tombstone if first_tombstone is not None else slot
                self._write(target, key, value)
                tracer.record(
                    "insert",
                    f"Store {key!r} in slot {target}.",
                    self._trace_snapshot(tracer),
                    highlight=[target],
                )
                return self._result(tracer, inserted=True, updated=False)
            if current is _TOMBSTONE:
                if first_tombstone is None:
                    first_tombstone = slot
                continue
            tracer.comparisons += 1
            if current == key:
                self._values[slot] = value
                tracer.record(
                    "update",
                    f"Key {key!r} already exists in slot {slot}; update the value.",
                    self._trace_snapshot(tracer),
                    highlight=[slot],
                )
                return self._result(tracer, inserted=False, updated=True)
            self.collisions += 1
            tracer.record(
                "collision",
                f"Collision at slot {slot}: occupied by {current!r}.",
                self._trace_snapshot(tracer),
                highlight=[slot],
            )

        if first_tombstone is not None:
            self._write(first_tombstone, key, value)
            tracer.record(
                "insert",
                f"Reuse tombstone slot {first_tombstone} for {key!r}.",
                self._trace_snapshot(tracer),
                highlight=[first_tombstone],
            )
            return self._result(tracer, inserted=True, updated=False)

        raise RuntimeError("hash map is full")

    def raw_put(self, key: str, value: str) -> None:
        """Insert without recording a visualization trace."""
        if self.load_factor() >= 0.7:
            self._resize(self.capacity * 2, Tracer(enabled=False))
        index = self._hash(key)
        first_tombstone: int | None = None
        for probe in range(self.capacity):
            slot = (index + probe) % self.capacity
            current = self._keys[slot]
            if current is _EMPTY:
                target = first_tombstone if first_tombstone is not None else slot
                self._write(target, key, value)
                return
            if current is _TOMBSTONE:
                if first_tombstone is None:
                    first_tombstone = slot
                continue
            if current == key:
                self._values[slot] = value
                return
        if first_tombstone is not None:
            self._write(first_tombstone, key, value)
            return
        raise RuntimeError("hash map is full")

    def raw_get(self, key: str) -> str | None:
        """Lookup without recording a visualization trace."""
        index = self._hash(key)
        for probe in range(self.capacity):
            slot = (index + probe) % self.capacity
            current = self._keys[slot]
            if current is _EMPTY:
                return None
            if current is _TOMBSTONE:
                continue
            if current == key:
                value = self._values[slot]
                return str(value)
        return None

    def get(self, key: str) -> dict[str, Any]:
        tracer = Tracer()
        tracer.record("start", f"Lookup key {key!r}.", self._trace_snapshot(tracer))
        index = self._hash(key)
        for probe in range(self.capacity):
            slot = (index + probe) % self.capacity
            tracer.probes += 1
            self.probes += 1
            current = self._keys[slot]
            tracer.record(
                "probe",
                f"Probe slot {slot} while looking up {key!r}.",
                self._trace_snapshot(tracer),
                highlight=[slot],
            )
            if current is _EMPTY:
                tracer.record(
                    "miss",
                    f"Encountered an empty slot; {key!r} is absent.",
                    self._trace_snapshot(tracer),
                    highlight=[slot],
                )
                return self._result(tracer, found=False, value=None)
            if current is _TOMBSTONE:
                continue
            tracer.comparisons += 1
            if current == key:
                tracer.record(
                    "hit",
                    f"Found {key!r} in slot {slot}.",
                    self._trace_snapshot(tracer),
                    highlight=[slot],
                )
                return self._result(tracer, found=True, value=self._values[slot])
        tracer.record("miss", f"{key!r} was not found.", self._trace_snapshot(tracer))
        return self._result(tracer, found=False, value=None)

    def delete(self, key: str) -> dict[str, Any]:
        tracer = Tracer()
        tracer.record("start", f"Delete key {key!r}.", self._trace_snapshot(tracer))
        index = self._hash(key)
        for probe in range(self.capacity):
            slot = (index + probe) % self.capacity
            tracer.probes += 1
            current = self._keys[slot]
            tracer.record(
                "probe",
                f"Probe slot {slot} while deleting {key!r}.",
                self._trace_snapshot(tracer),
                highlight=[slot],
            )
            if current is _EMPTY:
                tracer.record("miss", f"{key!r} is not present.", self._trace_snapshot(tracer), highlight=[slot])
                return self._result(tracer, deleted=False)
            if current is _TOMBSTONE:
                continue
            tracer.comparisons += 1
            if current == key:
                self._keys[slot] = _TOMBSTONE
                self._values[slot] = _EMPTY
                self.size -= 1
                tracer.record(
                    "delete",
                    f"Mark slot {slot} as a tombstone.",
                    self._trace_snapshot(tracer),
                    highlight=[slot],
                )
                return self._result(tracer, deleted=True)
        tracer.record("miss", f"{key!r} is not present.", self._trace_snapshot(tracer))
        return self._result(tracer, deleted=False)

    def _write(self, slot: int, key: str, value: str) -> None:
        if self._keys[slot] is _EMPTY or self._keys[slot] is _TOMBSTONE:
            self.size += 1
        self._keys[slot] = key
        self._values[slot] = value

    def _resize(self, new_capacity: int, tracer: Tracer) -> None:
        old_items = [
            (self._keys[i], self._values[i])
            for i in range(self.capacity)
            if self._keys[i] is not _EMPTY and self._keys[i] is not _TOMBSTONE
        ]
        tracer.record(
            "resize",
            f"Load factor {self.load_factor():.2f} exceeded 0.70; resize {self.capacity} -> {new_capacity}.",
            self._trace_snapshot(tracer),
        )
        self.capacity = new_capacity
        self._keys = [_EMPTY] * new_capacity
        self._values = [_EMPTY] * new_capacity
        self.size = 0
        silent = Tracer()
        for key, value in old_items:
            self._reinsert(str(key), str(value), silent)
        tracer.record("resized", f"Rehashed {len(old_items)} entries.", self._trace_snapshot(tracer))

    def _reinsert(self, key: str, value: str, tracer: Tracer) -> None:
        index = self._hash(key)
        for probe in range(self.capacity):
            slot = (index + probe) % self.capacity
            current = self._keys[slot]
            if current is _EMPTY or current is _TOMBSTONE:
                self._write(slot, key, value)
                return
        raise RuntimeError("hash map is full during resize")

    def _hash(self, key: str) -> int:
        # FNV-1a 32-bit keeps the demo independent of Python's randomized hash seed.
        hashed = 2166136261
        for char in key.encode("utf-8"):
            hashed ^= char
            hashed = (hashed * 16777619) & 0xFFFFFFFF
        return hashed % self.capacity

    def _result(self, tracer: Tracer, **payload: Any) -> dict[str, Any]:
        metrics = tracer.metrics()
        metrics["probes"] = tracer.probes
        return {
            "state": self.snapshot(),
            "trace": tracer.steps,
            "metrics": metrics,
            **payload,
        }
