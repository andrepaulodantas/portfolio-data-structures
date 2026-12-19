"""Wall-clock benchmarks that compare empirical curves with Big-O models."""

from __future__ import annotations

import math
import random
import time
from typing import Any, Callable

from app.structures.avl import AVLTree
from app.structures.bst import BinarySearchTree
from app.structures.hashmap import HashMap
from app.structures.heap import MinHeap
from app.structures.lru import LRUCache
from app.structures.trace import Tracer

DEFAULT_SIZES = [100, 250, 500, 1000, 2500, 5000, 10000]

COMPLEXITY_CATALOG: list[dict[str, str]] = [
    {
        "structure": "AVL Tree",
        "operation": "Insert / Delete / Search",
        "average": "O(log n)",
        "worst": "O(log n)",
        "space": "O(n)",
        "notes": "Height is bounded by approximately 1.44 log2(n).",
    },
    {
        "structure": "Unbalanced BST",
        "operation": "Insert / Search",
        "average": "O(log n)",
        "worst": "O(n)",
        "space": "O(n)",
        "notes": "Sorted inserts degrade the tree into a linked list.",
    },
    {
        "structure": "Min-Heap",
        "operation": "Push / Pop",
        "average": "O(log n)",
        "worst": "O(log n)",
        "space": "O(n)",
        "notes": "Each sift walks the tree height.",
    },
    {
        "structure": "Min-Heap",
        "operation": "Heapify",
        "average": "O(n)",
        "worst": "O(n)",
        "space": "O(n)",
        "notes": "Bottom-up Floyd heapify.",
    },
    {
        "structure": "Hash Map",
        "operation": "Get / Put / Delete",
        "average": "O(1)",
        "worst": "O(n)",
        "space": "O(n)",
        "notes": "Open addressing with linear probing and resizing.",
    },
    {
        "structure": "LRU Cache",
        "operation": "Get / Put",
        "average": "O(1)",
        "worst": "O(1)",
        "space": "O(k)",
        "notes": "Hash map plus doubly linked list; k is capacity.",
    },
    {
        "structure": "Weighted Graph",
        "operation": "Dijkstra",
        "average": "O((V + E) log V)",
        "worst": "O((V + E) log V)",
        "space": "O(V)",
        "notes": "Binary heap priority queue.",
    },
    {
        "structure": "Weighted Graph",
        "operation": "A*",
        "average": "O((V + E) log V)",
        "worst": "O((V + E) log V)",
        "space": "O(V)",
        "notes": "Same worst-case bound; the Euclidean heuristic often expands fewer nodes.",
    },
]


class SilentTracer(Tracer):
    """Tracer that skips snapshot recording during timed benchmarks."""

    def __init__(self) -> None:
        super().__init__(enabled=False)


def run_benchmarks(sizes: list[int] | None = None, seed: int = 42) -> dict[str, Any]:
    """Run the full empirical suite and return chart-ready series."""
    selected = sizes or DEFAULT_SIZES
    rng = random.Random(seed)
    series = [
        _series_avl_insert(selected, rng),
        _series_bst_sorted_insert(selected),
        _series_heap_push(selected, rng),
        _series_heapify(selected, rng),
        _series_hash_get(selected, rng),
        _series_linear_scan(selected, rng),
        _series_lru_get(selected, rng),
    ]
    return {
        "sizes": selected,
        "series": series,
        "complexity": COMPLEXITY_CATALOG,
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


def _time_call(fn: Callable[[], None]) -> float:
    start = time.perf_counter()
    fn()
    return time.perf_counter() - start


def _series_avl_insert(sizes: list[int], rng: random.Random) -> dict[str, Any]:
    points = []
    for n in sizes:
        keys = list(range(n))
        rng.shuffle(keys)

        def timed(values: list[int] = keys) -> None:
            tree = AVLTree()
            tracer = SilentTracer()
            for key in values:
                tree.root = tree._insert(tree.root, key, tracer)
                tree.size += 1

        elapsed_ms = _time_call(timed) * 1000
        points.append({"n": n, "timeMs": round(elapsed_ms, 4), "ops": n})
    return _finalize_series(
        series_id="avl-insert",
        label="AVL insert (random keys)",
        theoretical="n log n",
        complexity="O(n log n)",
        color="#38bdf8",
        points=points,
        model=lambda n: n * math.log2(max(n, 2)),
    )


def _series_bst_sorted_insert(sizes: list[int]) -> dict[str, Any]:
    points = []
    for n in sizes:

        def timed(count: int = n) -> None:
            tree = BinarySearchTree()
            for key in range(count):
                tree.insert(key)

        elapsed_ms = _time_call(timed) * 1000
        points.append({"n": n, "timeMs": round(elapsed_ms, 4), "ops": n})
    return _finalize_series(
        series_id="bst-sorted-insert",
        label="Unbalanced BST insert (sorted keys)",
        theoretical="n^2",
        complexity="O(n^2)",
        color="#f97316",
        points=points,
        model=lambda n: float(n * n),
    )


def _series_heap_push(sizes: list[int], rng: random.Random) -> dict[str, Any]:
    points = []
    for n in sizes:
        values = [rng.randint(0, n * 10) for _ in range(n)]

        def timed(items: list[int] = values) -> None:
            heap = MinHeap()
            tracer = SilentTracer()
            for value in items:
                heap.data.append(value)
                heap._sift_up(len(heap.data) - 1, tracer)

        elapsed_ms = _time_call(timed) * 1000
        points.append({"n": n, "timeMs": round(elapsed_ms, 4), "ops": n})
    return _finalize_series(
        series_id="heap-push",
        label="Min-heap push n items",
        theoretical="n log n",
        complexity="O(n log n)",
        color="#a78bfa",
        points=points,
        model=lambda n: n * math.log2(max(n, 2)),
    )


def _series_heapify(sizes: list[int], rng: random.Random) -> dict[str, Any]:
    points = []
    for n in sizes:
        values = [rng.randint(0, n * 10) for _ in range(n)]

        def timed(items: list[int] = values) -> None:
            heap = MinHeap()
            tracer = SilentTracer()
            heap.data = list(items)
            start = len(heap.data) // 2 - 1
            for index in range(start, -1, -1):
                heap._sift_down(index, tracer)

        elapsed_ms = _time_call(timed) * 1000
        points.append({"n": n, "timeMs": round(elapsed_ms, 4), "ops": n})
    return _finalize_series(
        series_id="heapify",
        label="Min-heap heapify",
        theoretical="n",
        complexity="O(n)",
        color="#34d399",
        points=points,
        model=lambda n: float(n),
    )


def _series_hash_get(sizes: list[int], rng: random.Random) -> dict[str, Any]:
    points = []
    for n in sizes:
        table = HashMap(capacity=8)
        keys = [f"k{i}" for i in range(n)]
        for key in keys:
            table.raw_put(key, key)
        lookups = [keys[rng.randrange(n)] for _ in range(n)]

        def timed(store: HashMap = table, probes: list[str] = lookups) -> None:
            for key in probes:
                store.raw_get(key)

        elapsed_ms = _time_call(timed) * 1000
        points.append({"n": n, "timeMs": round(elapsed_ms, 4), "ops": n})
    return _finalize_series(
        series_id="hash-get",
        label="Hash map get (n lookups)",
        theoretical="n",
        complexity="O(n) total / O(1) each",
        color="#22d3ee",
        points=points,
        model=lambda n: float(n),
    )


def _series_linear_scan(sizes: list[int], rng: random.Random) -> dict[str, Any]:
    points = []
    for n in sizes:
        values = [f"k{i}" for i in range(n)]
        lookups = [values[rng.randrange(n)] for _ in range(n)]

        def timed(store: list[str] = values, probes: list[str] = lookups) -> None:
            for key in probes:
                for item in store:
                    if item == key:
                        break

        elapsed_ms = _time_call(timed) * 1000
        points.append({"n": n, "timeMs": round(elapsed_ms, 4), "ops": n})
    return _finalize_series(
        series_id="linear-scan",
        label="Linear scan (n lookups)",
        theoretical="n^2",
        complexity="O(n^2)",
        color="#fb7185",
        points=points,
        model=lambda n: float(n * n),
    )


def _series_lru_get(sizes: list[int], rng: random.Random) -> dict[str, Any]:
    points = []
    for n in sizes:
        cache = LRUCache(capacity=max(8, n // 10))
        keys = [f"k{i}" for i in range(n)]
        for key in keys:
            cache.raw_put(key, key)
        probes = [keys[rng.randrange(n)] for _ in range(n)]

        def timed(store: LRUCache = cache, items: list[str] = probes) -> None:
            for key in items:
                node = store.map.get(key)
                if node is not None:
                    store._move_to_front(node)

        elapsed_ms = _time_call(timed) * 1000
        points.append({"n": n, "timeMs": round(elapsed_ms, 4), "ops": n})
    return _finalize_series(
        series_id="lru-get",
        label="LRU cache get (n lookups)",
        theoretical="n",
        complexity="O(n) total / O(1) each",
        color="#facc15",
        points=points,
        model=lambda n: float(n),
    )


def _finalize_series(
    series_id: str,
    label: str,
    theoretical: str,
    complexity: str,
    color: str,
    points: list[dict[str, Any]],
    model: Callable[[int], float],
) -> dict[str, Any]:
    modeled = [model(point["n"]) for point in points]
    times = [point["timeMs"] for point in points]
    scale = _fit_scale(times, modeled)
    fitted = []
    for point, predicted in zip(points, modeled):
        fitted.append(
            {
                "n": point["n"],
                "timeMs": point["timeMs"],
                "ops": point["ops"],
                "theoreticalMs": round(predicted * scale, 4),
            }
        )
    return {
        "id": series_id,
        "label": label,
        "theoretical": theoretical,
        "complexity": complexity,
        "color": color,
        "points": fitted,
        "fitScale": scale,
        "rSquared": round(_r_squared(times, [p * scale for p in modeled]), 4),
    }


def _fit_scale(empirical: list[float], modeled: list[float]) -> float:
    numerator = sum(e * m for e, m in zip(empirical, modeled))
    denominator = sum(m * m for m in modeled) or 1.0
    return numerator / denominator


def _r_squared(empirical: list[float], predicted: list[float]) -> float:
    if not empirical:
        return 0.0
    mean = sum(empirical) / len(empirical)
    ss_tot = sum((value - mean) ** 2 for value in empirical) or 1e-12
    ss_res = sum((e - p) ** 2 for e, p in zip(empirical, predicted))
    return max(0.0, 1.0 - ss_res / ss_tot)
