"""Unit tests for the binary min-heap."""

from app.structures.heap import MinHeap


def test_push_pop_returns_sorted_order() -> None:
    heap = MinHeap()
    for value in [9, 4, 7, 1, 3, 8]:
        heap.push(value)
        assert heap.is_heap()
    popped = [heap.pop()["value"] for _ in range(6)]
    assert popped == [1, 3, 4, 7, 8, 9]
    assert heap.pop()["value"] is None


def test_heapify_builds_valid_heap() -> None:
    heap = MinHeap()
    result = heap.heapify([11, 5, 8, 3, 9, 1, 14, 2])
    assert heap.is_heap()
    assert heap.peek() == 1
    assert result["trace"]
    assert result["state"]["array"][0] == 1


def test_push_trace_records_swaps() -> None:
    heap = MinHeap()
    heap.push(10)
    result = heap.push(1)
    assert result["metrics"]["swaps"] >= 1
    assert heap.peek() == 1
