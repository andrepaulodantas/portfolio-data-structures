"""O(1) LRU cache using a hash map and a doubly linked list."""

from __future__ import annotations

from typing import Any

from app.structures.trace import Tracer


class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key: str = "", value: str = "") -> None:
        self.key = key
        self.value = value
        self.prev: _Node | None = None
        self.next: _Node | None = None


class LRUCache:
    """Least-recently-used cache with constant-time get and put."""

    def __init__(self, capacity: int = 4) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self.capacity = capacity
        self.map: dict[str, _Node] = {}
        self.head = _Node()
        self.tail = _Node()
        self.head.next = self.tail
        self.tail.prev = self.head
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def clear(self) -> None:
        self.map.clear()
        self.head.next = self.tail
        self.tail.prev = self.head
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def __len__(self) -> int:
        return len(self.map)

    def _trace_snapshot(self, tracer: Tracer) -> dict[str, Any]:
        return self.snapshot() if tracer.enabled else {}

    def snapshot(self) -> dict[str, Any]:
        order: list[dict[str, str]] = []
        node = self.head.next
        while node is not None and node is not self.tail:
            order.append({"key": node.key, "value": node.value})
            node = node.next
        return {
            "kind": "lru",
            "capacity": self.capacity,
            "size": len(self.map),
            "hits": self.hits,
            "misses": self.misses,
            "evictions": self.evictions,
            "order": order,
            "mapKeys": sorted(self.map.keys()),
        }

    def get(self, key: str) -> dict[str, Any]:
        tracer = Tracer()
        tracer.record("start", f"GET {key!r}.", self._trace_snapshot(tracer), highlight=[key])
        node = self.map.get(key)
        tracer.comparisons += 1
        if node is None:
            self.misses += 1
            tracer.record(
                "miss",
                f"Cache miss for {key!r}.",
                self._trace_snapshot(tracer),
                highlight=[key],
                extra={"result": "miss"},
            )
            return self._result(tracer, hit=False, value=None)

        self.hits += 1
        self._move_to_front(node)
        tracer.record(
            "hit",
            f"Cache hit for {key!r}; move it to the most-recently-used position.",
            self._trace_snapshot(tracer),
            highlight=[key],
            extra={"result": "hit"},
        )
        return self._result(tracer, hit=True, value=node.value)

    def raw_put(self, key: str, value: str) -> None:
        """Insert or update without recording a visualization trace."""
        node = self.map.get(key)
        if node is not None:
            node.value = value
            self._move_to_front(node)
            return
        if len(self.map) >= self.capacity:
            evicted = self.tail.prev
            assert evicted is not None and evicted is not self.head
            self._unlink(evicted)
            del self.map[evicted.key]
            self.evictions += 1
        fresh = _Node(key, value)
        self.map[key] = fresh
        self._insert_front(fresh)

    def put(self, key: str, value: str) -> dict[str, Any]:
        tracer = Tracer()
        tracer.record(
            "start",
            f"PUT {key!r} -> {value!r}.",
            self._trace_snapshot(tracer),
            highlight=[key],
        )
        node = self.map.get(key)
        tracer.comparisons += 1
        if node is not None:
            node.value = value
            self._move_to_front(node)
            tracer.record(
                "update",
                f"Updated {key!r} and marked it most recently used.",
                self._trace_snapshot(tracer),
                highlight=[key],
            )
            return self._result(tracer, evicted=None)

        evicted_key = None
        if len(self.map) >= self.capacity:
            evicted = self.tail.prev
            assert evicted is not None and evicted is not self.head
            evicted_key = evicted.key
            self._unlink(evicted)
            del self.map[evicted_key]
            self.evictions += 1
            tracer.record(
                "evict",
                f"Cache is full; evict least-recently-used key {evicted_key!r}.",
                self._trace_snapshot(tracer),
                highlight=[evicted_key],
                extra={"result": "eviction", "evicted": evicted_key},
            )

        fresh = _Node(key, value)
        self.map[key] = fresh
        self._insert_front(fresh)
        tracer.record(
            "insert",
            f"Insert {key!r} at the most-recently-used position.",
            self._trace_snapshot(tracer),
            highlight=[key],
        )
        return self._result(tracer, evicted=evicted_key)

    def _move_to_front(self, node: _Node) -> None:
        self._unlink(node)
        self._insert_front(node)

    def _insert_front(self, node: _Node) -> None:
        first = self.head.next
        assert first is not None
        node.prev = self.head
        node.next = first
        self.head.next = node
        first.prev = node

    def _unlink(self, node: _Node) -> None:
        assert node.prev is not None and node.next is not None
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = None
        node.next = None

    def _result(self, tracer: Tracer, **payload: Any) -> dict[str, Any]:
        return {
            "state": self.snapshot(),
            "trace": tracer.steps,
            "metrics": tracer.metrics(),
            **payload,
        }
