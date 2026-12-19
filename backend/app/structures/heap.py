"""Array-based binary min-heap with sift traces."""

from __future__ import annotations

from typing import Any

from app.structures.trace import Tracer


class MinHeap:
    """Binary min-heap stored in a contiguous array."""

    def __init__(self) -> None:
        self.data: list[int] = []

    def clear(self) -> None:
        self.data = []

    def __len__(self) -> int:
        return len(self.data)

    def peek(self) -> int | None:
        return self.data[0] if self.data else None

    def is_heap(self) -> bool:
        n = len(self.data)
        for i in range(n):
            left = 2 * i + 1
            right = 2 * i + 2
            if left < n and self.data[i] > self.data[left]:
                return False
            if right < n and self.data[i] > self.data[right]:
                return False
        return True

    def snapshot(self) -> dict[str, Any]:
        return {
            "kind": "heap",
            "size": len(self.data),
            "array": list(self.data),
            "root": self._tree_snapshot(0),
        }

    def _trace_snapshot(self, tracer: Tracer) -> dict[str, Any]:
        return self.snapshot() if tracer.enabled else {}

    def push(self, value: int) -> dict[str, Any]:
        tracer = Tracer()
        tracer.record(
            "start",
            f"Push {value} onto the min-heap.",
            self._trace_snapshot(tracer),
            highlight=[len(self.data)],
        )
        self.data.append(value)
        index = len(self.data) - 1
        tracer.record(
            "append",
            f"Append {value} at index {index}.",
            self._trace_snapshot(tracer),
            highlight=[index],
        )
        self._sift_up(index, tracer)
        tracer.record(
            "complete",
            f"Pushed {value}. Heap size is {len(self.data)}.",
            self._trace_snapshot(tracer),
            highlight=[0] if self.data else [],
        )
        return self._result(tracer, value=value)

    def pop(self) -> dict[str, Any]:
        tracer = Tracer()
        if not self.data:
            tracer.record("empty", "Cannot pop from an empty heap.", self._trace_snapshot(tracer))
            return self._result(tracer, value=None)

        minimum = self.data[0]
        tracer.record(
            "start",
            f"Pop minimum value {minimum}.",
            self._trace_snapshot(tracer),
            highlight=[0],
        )
        last = self.data.pop()
        if self.data:
            self.data[0] = last
            tracer.record(
                "move-last",
                f"Move last element {last} to the root and sift down.",
                self._trace_snapshot(tracer),
                highlight=[0],
            )
            self._sift_down(0, tracer)
        tracer.record(
            "complete",
            f"Popped {minimum}. Heap size is {len(self.data)}.",
            self._trace_snapshot(tracer),
        )
        return self._result(tracer, value=minimum)

    def heapify(self, values: list[int]) -> dict[str, Any]:
        tracer = Tracer()
        self.data = list(values)
        tracer.record(
            "start",
            f"Heapify {len(values)} values with Floyd's bottom-up algorithm.",
            self._trace_snapshot(tracer),
        )
        start = len(self.data) // 2 - 1
        for index in range(start, -1, -1):
            tracer.record(
                "heapify-node",
                f"Sift down index {index} (value {self.data[index]}).",
                self._trace_snapshot(tracer),
                highlight=[index],
            )
            self._sift_down(index, tracer)
        tracer.record(
            "complete",
            "Heapify complete. The array satisfies the min-heap property.",
            self._trace_snapshot(tracer),
        )
        return self._result(tracer)

    def _sift_up(self, index: int, tracer: Tracer) -> None:
        while index > 0:
            parent = (index - 1) // 2
            tracer.comparisons += 1
            tracer.record(
                "compare",
                f"Compare child {self.data[index]} at {index} with parent {self.data[parent]} at {parent}.",
                self._trace_snapshot(tracer),
                highlight=[index, parent],
            )
            if self.data[index] >= self.data[parent]:
                tracer.record(
                    "stop",
                    "Heap order holds; sift-up stops.",
                    self._trace_snapshot(tracer),
                    highlight=[index, parent],
                )
                break
            self.data[index], self.data[parent] = self.data[parent], self.data[index]
            tracer.swaps += 1
            tracer.record(
                "swap",
                f"Swap indices {index} and {parent}.",
                self._trace_snapshot(tracer),
                highlight=[index, parent],
            )
            index = parent

    def _sift_down(self, index: int, tracer: Tracer) -> None:
        n = len(self.data)
        while True:
            left = 2 * index + 1
            right = 2 * index + 2
            smallest = index
            if left < n:
                tracer.comparisons += 1
                if self.data[left] < self.data[smallest]:
                    smallest = left
            if right < n:
                tracer.comparisons += 1
                if self.data[right] < self.data[smallest]:
                    smallest = right
            tracer.record(
                "compare",
                f"Inspect index {index} and its children; smallest candidate is {smallest}.",
                self._trace_snapshot(tracer),
                highlight=[i for i in (index, left, right) if i < n],
            )
            if smallest == index:
                tracer.record(
                    "stop",
                    f"Index {index} is already smaller than its children.",
                    self._trace_snapshot(tracer),
                    highlight=[index],
                )
                break
            self.data[index], self.data[smallest] = self.data[smallest], self.data[index]
            tracer.swaps += 1
            tracer.record(
                "swap",
                f"Swap indices {index} and {smallest}.",
                self._trace_snapshot(tracer),
                highlight=[index, smallest],
            )
            index = smallest

    def _tree_snapshot(self, index: int) -> dict[str, Any] | None:
        if index >= len(self.data):
            return None
        return {
            "key": self.data[index],
            "index": index,
            "left": self._tree_snapshot(2 * index + 1),
            "right": self._tree_snapshot(2 * index + 2),
        }

    def _result(self, tracer: Tracer, **payload: Any) -> dict[str, Any]:
        return {
            "state": self.snapshot(),
            "trace": tracer.steps,
            "metrics": tracer.metrics(),
            **payload,
        }
