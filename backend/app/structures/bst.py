"""Unbalanced binary search tree used as a benchmark baseline."""

from __future__ import annotations


class BSTNode:
    __slots__ = ("key", "left", "right")

    def __init__(self, key: int) -> None:
        self.key = key
        self.left: BSTNode | None = None
        self.right: BSTNode | None = None


class BinarySearchTree:
    """Plain BST without rebalancing, for empirical comparisons."""

    def __init__(self) -> None:
        self.root: BSTNode | None = None

    def insert(self, key: int) -> int:
        comparisons = 0
        if self.root is None:
            self.root = BSTNode(key)
            return comparisons
        node = self.root
        while True:
            comparisons += 1
            if key < node.key:
                if node.left is None:
                    node.left = BSTNode(key)
                    return comparisons
                node = node.left
            elif key > node.key:
                if node.right is None:
                    node.right = BSTNode(key)
                    return comparisons
                node = node.right
            else:
                return comparisons

    def contains(self, key: int) -> tuple[bool, int]:
        comparisons = 0
        node = self.root
        while node is not None:
            comparisons += 1
            if key == node.key:
                return True, comparisons
            node = node.left if key < node.key else node.right
        return False, comparisons
