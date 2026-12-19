"""In-memory lab session holding live structure instances."""

from __future__ import annotations

from app.structures.avl import AVLTree
from app.structures.graph import WeightedGraph
from app.structures.hashmap import HashMap
from app.structures.heap import MinHeap
from app.structures.lru import LRUCache


class LabSession:
    """Holds the interactive structures for a single process."""

    def __init__(self) -> None:
        self.avl = AVLTree()
        self.heap = MinHeap()
        self.graph = WeightedGraph()
        self.hashmap = HashMap(capacity=8)
        self.lru = LRUCache(capacity=4)
        self.graph.load_sample()
        self._seed_demo()

    def reset_all(self) -> None:
        self.avl.clear()
        self.heap.clear()
        self.hashmap = HashMap(capacity=8)
        self.lru = LRUCache(capacity=self.lru.capacity)
        self.graph.load_sample()
        self._seed_demo()

    def _seed_demo(self) -> None:
        for key in (40, 20, 60, 10, 30, 50, 70, 25, 35):
            self.avl.insert(key)
        self.heap.heapify([18, 7, 25, 3, 14, 11, 30, 9])
        for key, value in (("alpha", "1"), ("bravo", "2"), ("charlie", "3")):
            self.hashmap.put(key, value)
        for key, value in (("A", "red"), ("B", "blue"), ("C", "green")):
            self.lru.put(key, value)


SESSION = LabSession()
