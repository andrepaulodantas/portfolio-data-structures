"""AVL tree implemented from scratch with rotation traces."""

from __future__ import annotations

from typing import Any

from app.structures.trace import Tracer


class AVLNode:
    """Binary search tree node that stores subtree height."""

    __slots__ = ("key", "left", "right", "height")

    def __init__(self, key: int) -> None:
        self.key = key
        self.left: AVLNode | None = None
        self.right: AVLNode | None = None
        self.height = 1


class AVLTree:
    """Self-balancing AVL tree supporting insert, delete, and search."""

    def __init__(self) -> None:
        self.root: AVLNode | None = None
        self.size = 0

    def clear(self) -> None:
        self.root = None
        self.size = 0

    def contains(self, key: int) -> bool:
        node = self.root
        while node is not None:
            if key == node.key:
                return True
            node = node.left if key < node.key else node.right
        return False

    def inorder(self) -> list[int]:
        values: list[int] = []

        def walk(node: AVLNode | None) -> None:
            if node is None:
                return
            walk(node.left)
            values.append(node.key)
            walk(node.right)

        walk(self.root)
        return values

    def height(self) -> int:
        return self._height(self.root)

    def is_balanced(self) -> bool:
        def check(node: AVLNode | None) -> bool:
            if node is None:
                return True
            if abs(self._balance(node)) > 1:
                return False
            if node.height != 1 + max(self._height(node.left), self._height(node.right)):
                return False
            return check(node.left) and check(node.right)

        return check(self.root)

    def snapshot(self) -> dict[str, Any]:
        return {
            "kind": "avl",
            "size": self.size,
            "height": self.height(),
            "inorder": self.inorder(),
            "root": self._serialize(self.root),
        }

    def _trace_snapshot(self, tracer: Tracer) -> dict[str, Any]:
        return self.snapshot() if tracer.enabled else {}

    def insert(self, key: int) -> dict[str, Any]:
        tracer = Tracer()
        if self.contains(key):
            tracer.record(
                "duplicate",
                f"Key {key} already exists; the tree is unchanged.",
                self._trace_snapshot(tracer),
                highlight=[key],
            )
            return self._result(tracer, inserted=False)

        tracer.record(
            "start",
            f"Insert {key} into the AVL tree.",
            self._trace_snapshot(tracer),
            highlight=[key],
        )
        self.root = self._insert(self.root, key, tracer)
        self.size += 1
        tracer.record(
            "complete",
            f"Inserted {key}. Tree height is {self.height()} with {self.size} nodes.",
            self._trace_snapshot(tracer),
            highlight=[key],
        )
        return self._result(tracer, inserted=True)

    def delete(self, key: int) -> dict[str, Any]:
        tracer = Tracer()
        if not self.contains(key):
            tracer.record(
                "missing",
                f"Key {key} is not in the tree.",
                self._trace_snapshot(tracer),
                highlight=[key],
            )
            return self._result(tracer, deleted=False)

        tracer.record(
            "start",
            f"Delete {key} from the AVL tree.",
            self._trace_snapshot(tracer),
            highlight=[key],
        )
        self.root = self._delete(self.root, key, tracer)
        self.size -= 1
        tracer.record(
            "complete",
            f"Deleted {key}. Tree height is {self.height()} with {self.size} nodes.",
            self._trace_snapshot(tracer),
        )
        return self._result(tracer, deleted=True)

    def search(self, key: int) -> dict[str, Any]:
        tracer = Tracer()
        node = self.root
        path: list[int] = []
        tracer.record("start", f"Search for {key}.", self._trace_snapshot(tracer), highlight=[key])
        while node is not None:
            tracer.comparisons += 1
            tracer.visits += 1
            path.append(node.key)
            tracer.record(
                "visit",
                f"Visit {node.key} while searching for {key}.",
                self._trace_snapshot(tracer),
                highlight=path[:],
            )
            if key == node.key:
                tracer.record(
                    "found",
                    f"Found {key} after {len(path)} comparisons.",
                    self._trace_snapshot(tracer),
                    highlight=path[:],
                )
                return self._result(tracer, found=True, path=path)
            node = node.left if key < node.key else node.right
        tracer.record(
            "missing",
            f"{key} is not present in the tree.",
            self._trace_snapshot(tracer),
            highlight=path[:],
        )
        return self._result(tracer, found=False, path=path)

    def load(self, keys: list[int]) -> dict[str, Any]:
        self.clear()
        tracer = Tracer()
        tracer.record("start", f"Load {len(keys)} keys into an empty AVL tree.", self._trace_snapshot(tracer))
        for key in keys:
            if not self.contains(key):
                self.root = self._insert(self.root, key, tracer)
                self.size += 1
        tracer.record(
            "complete",
            f"Loaded {self.size} unique keys. Height is {self.height()}.",
            self._trace_snapshot(tracer),
        )
        return self._result(tracer)

    def _insert(self, node: AVLNode | None, key: int, tracer: Tracer) -> AVLNode:
        if node is None:
            tracer.record(
                "insert-leaf",
                f"Place {key} as a new leaf.",
                self._trace_snapshot(tracer),
                highlight=[key],
            )
            return AVLNode(key)

        tracer.comparisons += 1
        tracer.visits += 1
        if key < node.key:
            tracer.record(
                "go-left",
                f"{key} < {node.key}; descend left.",
                self._trace_snapshot(tracer),
                highlight=[node.key, key],
            )
            node.left = self._insert(node.left, key, tracer)
        else:
            tracer.record(
                "go-right",
                f"{key} > {node.key}; descend right.",
                self._trace_snapshot(tracer),
                highlight=[node.key, key],
            )
            node.right = self._insert(node.right, key, tracer)

        return self._rebalance(node, tracer)

    def _delete(self, node: AVLNode | None, key: int, tracer: Tracer) -> AVLNode | None:
        if node is None:
            return None

        tracer.comparisons += 1
        tracer.visits += 1
        if key < node.key:
            tracer.record(
                "go-left",
                f"{key} < {node.key}; descend left to delete.",
                self._trace_snapshot(tracer),
                highlight=[node.key],
            )
            node.left = self._delete(node.left, key, tracer)
        elif key > node.key:
            tracer.record(
                "go-right",
                f"{key} > {node.key}; descend right to delete.",
                self._trace_snapshot(tracer),
                highlight=[node.key],
            )
            node.right = self._delete(node.right, key, tracer)
        else:
            tracer.record(
                "found-delete",
                f"Located {key} for deletion.",
                self._trace_snapshot(tracer),
                highlight=[node.key],
            )
            if node.left is None:
                tracer.record(
                    "replace-right",
                    f"Replace {key} with its right child.",
                    self._trace_snapshot(tracer),
                    highlight=[node.key],
                )
                return node.right
            if node.right is None:
                tracer.record(
                    "replace-left",
                    f"Replace {key} with its left child.",
                    self._trace_snapshot(tracer),
                    highlight=[node.key],
                )
                return node.left

            successor = self._min_node(node.right)
            tracer.record(
                "successor",
                f"Two children: replace {key} with in-order successor {successor.key}.",
                self._trace_snapshot(tracer),
                highlight=[node.key, successor.key],
            )
            node.key = successor.key
            node.right = self._delete(node.right, successor.key, tracer)

        return self._rebalance(node, tracer)

    def _rebalance(self, node: AVLNode, tracer: Tracer) -> AVLNode:
        self._update_height(node)
        balance = self._balance(node)
        tracer.record(
            "update-height",
            f"Node {node.key} height is {node.height}, balance factor {balance}.",
            self._trace_snapshot(tracer),
            highlight=[node.key],
            extra={"balance": balance},
        )

        if balance > 1:
            left_balance = self._balance(node.left)
            if left_balance < 0:
                tracer.record(
                    "rotate-left",
                    f"Left-Right case at {node.key}: rotate left child {node.left.key if node.left else '?' } left.",
                    self._trace_snapshot(tracer),
                    highlight=[node.key],
                )
                node.left = self._rotate_left(node.left, tracer)
            tracer.record(
                "rotate-right",
                f"Left-Left imbalance at {node.key}: rotate right.",
                self._trace_snapshot(tracer),
                highlight=[node.key],
            )
            return self._rotate_right(node, tracer)

        if balance < -1:
            right_balance = self._balance(node.right)
            if right_balance > 0:
                tracer.record(
                    "rotate-right",
                    f"Right-Left case at {node.key}: rotate right child {node.right.key if node.right else '?' } right.",
                    self._trace_snapshot(tracer),
                    highlight=[node.key],
                )
                node.right = self._rotate_right(node.right, tracer)
            tracer.record(
                "rotate-left",
                f"Right-Right imbalance at {node.key}: rotate left.",
                self._trace_snapshot(tracer),
                highlight=[node.key],
            )
            return self._rotate_left(node, tracer)

        return node

    def _rotate_left(self, node: AVLNode | None, tracer: Tracer) -> AVLNode:
        assert node is not None and node.right is not None
        pivot = node.right
        transferred = pivot.left
        pivot.left = node
        node.right = transferred
        self._update_height(node)
        self._update_height(pivot)
        tracer.rotations += 1
        tracer.record(
            "rotated-left",
            f"Left rotation around {node.key}; {pivot.key} becomes the subtree root.",
            self._trace_snapshot(tracer),
            highlight=[node.key, pivot.key],
        )
        return pivot

    def _rotate_right(self, node: AVLNode | None, tracer: Tracer) -> AVLNode:
        assert node is not None and node.left is not None
        pivot = node.left
        transferred = pivot.right
        pivot.right = node
        node.left = transferred
        self._update_height(node)
        self._update_height(pivot)
        tracer.rotations += 1
        tracer.record(
            "rotated-right",
            f"Right rotation around {node.key}; {pivot.key} becomes the subtree root.",
            self._trace_snapshot(tracer),
            highlight=[node.key, pivot.key],
        )
        return pivot

    def _serialize(self, node: AVLNode | None) -> dict[str, Any] | None:
        if node is None:
            return None
        return {
            "key": node.key,
            "height": node.height,
            "balance": self._balance(node),
            "left": self._serialize(node.left),
            "right": self._serialize(node.right),
        }

    @staticmethod
    def _height(node: AVLNode | None) -> int:
        return node.height if node is not None else 0

    def _update_height(self, node: AVLNode) -> None:
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    def _balance(self, node: AVLNode | None) -> int:
        if node is None:
            return 0
        return self._height(node.left) - self._height(node.right)

    @staticmethod
    def _min_node(node: AVLNode) -> AVLNode:
        current = node
        while current.left is not None:
            current = current.left
        return current

    def _result(self, tracer: Tracer, **payload: Any) -> dict[str, Any]:
        return {
            "state": self.snapshot(),
            "trace": tracer.steps,
            "metrics": tracer.metrics(),
            **payload,
        }
