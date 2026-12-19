"""Weighted graph with Dijkstra and A* pathfinding traces."""

from __future__ import annotations

import math
from typing import Any

from app.structures.trace import Tracer


class _PriorityQueue:
    """Binary min-heap of (priority, sequence, node_id) tuples."""

    def __init__(self) -> None:
        self._data: list[tuple[float, int, str]] = []
        self._seq = 0

    def __len__(self) -> int:
        return len(self._data)

    def push(self, priority: float, node_id: str) -> None:
        self._seq += 1
        self._data.append((priority, self._seq, node_id))
        self._sift_up(len(self._data) - 1)

    def pop(self) -> tuple[float, str]:
        if not self._data:
            raise IndexError("pop from empty priority queue")
        top = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)
        return top[0], top[2]

    def _sift_up(self, index: int) -> None:
        while index > 0:
            parent = (index - 1) // 2
            if self._data[index] >= self._data[parent]:
                break
            self._data[index], self._data[parent] = self._data[parent], self._data[index]
            index = parent

    def _sift_down(self, index: int) -> None:
        n = len(self._data)
        while True:
            left = 2 * index + 1
            right = 2 * index + 2
            smallest = index
            if left < n and self._data[left] < self._data[smallest]:
                smallest = left
            if right < n and self._data[right] < self._data[smallest]:
                smallest = right
            if smallest == index:
                break
            self._data[index], self._data[smallest] = self._data[smallest], self._data[index]
            index = smallest


class WeightedGraph:
    """Undirected weighted graph with optional planar coordinates for A*."""

    def __init__(self) -> None:
        self.nodes: dict[str, dict[str, float]] = {}
        self.edges: dict[str, list[tuple[str, float]]] = {}

    def clear(self) -> None:
        self.nodes.clear()
        self.edges.clear()

    def add_node(self, node_id: str, x: float = 0.0, y: float = 0.0) -> None:
        if node_id not in self.nodes:
            self.nodes[node_id] = {"x": x, "y": y}
            self.edges[node_id] = []
        else:
            self.nodes[node_id] = {"x": x, "y": y}

    def add_edge(self, source: str, target: str, weight: float, directed: bool = False) -> None:
        if weight < 0:
            raise ValueError("edge weights must be non-negative")
        if source not in self.nodes:
            self.add_node(source)
        if target not in self.nodes:
            self.add_node(target)
        self._upsert_edge(source, target, weight)
        if not directed:
            self._upsert_edge(target, source, weight)

    def snapshot(self) -> dict[str, Any]:
        unique_edges: list[dict[str, Any]] = []
        seen: set[tuple[str, str]] = set()
        for source, neighbors in self.edges.items():
            for target, weight in neighbors:
                key = tuple(sorted((source, target)))
                if key in seen:
                    continue
                seen.add(key)
                unique_edges.append({"source": source, "target": target, "weight": weight})
        return {
            "kind": "graph",
            "nodes": [
                {"id": node_id, "x": coords["x"], "y": coords["y"]}
                for node_id, coords in self.nodes.items()
            ],
            "edges": unique_edges,
        }

    def load_sample(self) -> dict[str, Any]:
        """Load a campus-style sample graph with coordinates."""
        self.clear()
        sample_nodes = [
            ("Library", 80, 90),
            ("Union", 220, 70),
            ("Lab", 360, 110),
            ("Dorm", 120, 230),
            ("Quad", 250, 210),
            ("Gym", 390, 240),
            ("Gate", 70, 360),
            ("Hall", 230, 350),
            ("Studio", 380, 360),
        ]
        for node_id, x, y in sample_nodes:
            self.add_node(node_id, x, y)
        sample_edges = [
            ("Library", "Union", 4),
            ("Library", "Dorm", 5),
            ("Union", "Lab", 3),
            ("Union", "Quad", 4),
            ("Lab", "Gym", 5),
            ("Dorm", "Quad", 3),
            ("Dorm", "Gate", 4),
            ("Quad", "Gym", 4),
            ("Quad", "Hall", 3),
            ("Gym", "Studio", 4),
            ("Gate", "Hall", 5),
            ("Hall", "Studio", 3),
            ("Lab", "Quad", 6),
        ]
        for source, target, weight in sample_edges:
            self.add_edge(source, target, weight)
        return {"state": self.snapshot(), "trace": [], "metrics": {"steps": 0}}

    def dijkstra(self, start: str, goal: str) -> dict[str, Any]:
        return self._shortest_path(start, goal, heuristic=False, algorithm="dijkstra")

    def astar(self, start: str, goal: str) -> dict[str, Any]:
        return self._shortest_path(start, goal, heuristic=True, algorithm="astar")

    def _shortest_path(
        self,
        start: str,
        goal: str,
        heuristic: bool,
        algorithm: str,
    ) -> dict[str, Any]:
        tracer = Tracer()
        if start not in self.nodes or goal not in self.nodes:
            tracer.record(
                "error",
                "Start or goal node is missing from the graph.",
                self._search_snapshot({}, {}, set(), [], None, start, goal, algorithm),
            )
            return self._result(tracer, path=[], distance=None, found=False)

        distances = {node_id: math.inf for node_id in self.nodes}
        previous: dict[str, str | None] = {node_id: None for node_id in self.nodes}
        distances[start] = 0.0
        frontier = _PriorityQueue()
        frontier.push(self._priority(0.0, start, goal, heuristic), start)
        visited: set[str] = set()
        settled_order: list[str] = []

        tracer.record(
            "start",
            f"Run {algorithm.upper()} from {start} to {goal}.",
            self._search_snapshot(distances, previous, visited, [start], None, start, goal, algorithm),
            highlight=[start],
        )

        found = False
        while len(frontier) > 0:
            _, current = frontier.pop()
            if current in visited:
                continue
            visited.add(current)
            settled_order.append(current)
            tracer.visits += 1
            tracer.record(
                "settle",
                f"Settle {current} with distance {distances[current]:.2f}.",
                self._search_snapshot(
                    distances, previous, visited, list(visited), current, start, goal, algorithm
                ),
                highlight=[current],
            )
            if current == goal:
                found = True
                break

            for neighbor, weight in self.edges[current]:
                tracer.comparisons += 1
                candidate = distances[current] + weight
                tracer.record(
                    "relax-check",
                    f"Inspect edge {current} -> {neighbor} (weight {weight}).",
                    self._search_snapshot(
                        distances,
                        previous,
                        visited,
                        list(visited),
                        current,
                        start,
                        goal,
                        algorithm,
                        active_edge=(current, neighbor),
                    ),
                    highlight=[current, neighbor],
                )
                if candidate < distances[neighbor]:
                    distances[neighbor] = candidate
                    previous[neighbor] = current
                    frontier.push(
                        self._priority(candidate, neighbor, goal, heuristic),
                        neighbor,
                    )
                    tracer.record(
                        "relax",
                        f"Relax {neighbor}: distance updated to {candidate:.2f}.",
                        self._search_snapshot(
                            distances,
                            previous,
                            visited,
                            list(visited),
                            neighbor,
                            start,
                            goal,
                            algorithm,
                            active_edge=(current, neighbor),
                        ),
                        highlight=[neighbor],
                    )

        path = self._reconstruct(previous, start, goal) if found else []
        distance = distances[goal] if found else None
        tracer.record(
            "complete",
            (
                f"Shortest path {' -> '.join(path)} with cost {distance:.2f}."
                if found
                else f"No path from {start} to {goal}."
            ),
            self._search_snapshot(
                distances, previous, visited, path, goal if found else None, start, goal, algorithm, path
            ),
            highlight=path,
        )
        return self._result(
            tracer,
            path=path,
            distance=distance,
            found=found,
            settled=settled_order,
            algorithm=algorithm,
        )

    def _priority(self, distance: float, node_id: str, goal: str, heuristic: bool) -> float:
        if not heuristic:
            return distance
        return distance + self._euclidean(node_id, goal)

    def _euclidean(self, a: str, b: str) -> float:
        ax, ay = self.nodes[a]["x"], self.nodes[a]["y"]
        bx, by = self.nodes[b]["x"], self.nodes[b]["y"]
        # Scale pixel distance so the heuristic stays admissible relative to edge weights.
        return math.hypot(ax - bx, ay - by) / 40.0

    def _reconstruct(
        self, previous: dict[str, str | None], start: str, goal: str
    ) -> list[str]:
        path: list[str] = []
        current: str | None = goal
        while current is not None:
            path.append(current)
            if current == start:
                break
            current = previous[current]
        path.reverse()
        if not path or path[0] != start:
            return []
        return path

    def _search_snapshot(
        self,
        distances: dict[str, float],
        previous: dict[str, str | None],
        visited: set[str],
        frontier_or_path: list[str],
        current: str | None,
        start: str,
        goal: str,
        algorithm: str,
        path: list[str] | None = None,
        active_edge: tuple[str, str] | None = None,
    ) -> dict[str, Any]:
        base = self.snapshot()
        formatted = {
            node_id: (None if math.isinf(dist) else round(dist, 3))
            for node_id, dist in distances.items()
        }
        base.update(
            {
                "algorithm": algorithm,
                "start": start,
                "goal": goal,
                "current": current,
                "visited": sorted(visited),
                "distances": formatted,
                "previous": previous,
                "path": path or [],
                "activeEdge": (
                    {"source": active_edge[0], "target": active_edge[1]} if active_edge else None
                ),
                "focus": frontier_or_path,
            }
        )
        return base

    def _upsert_edge(self, source: str, target: str, weight: float) -> None:
        neighbors = self.edges[source]
        for index, (existing, _) in enumerate(neighbors):
            if existing == target:
                neighbors[index] = (target, weight)
                return
        neighbors.append((target, weight))

    def _result(self, tracer: Tracer, **payload: Any) -> dict[str, Any]:
        state = tracer.steps[-1]["snapshot"] if tracer.steps else self.snapshot()
        return {
            "state": state,
            "trace": tracer.steps,
            "metrics": tracer.metrics(),
            **payload,
        }
