"""Unit tests for the AVL tree implementation."""

from app.structures.avl import AVLTree


def test_insert_keeps_bst_and_balance() -> None:
    tree = AVLTree()
    for key in [30, 20, 40, 10, 25, 35, 50, 5, 15]:
        result = tree.insert(key)
        assert result["inserted"] is True
        assert tree.is_balanced()
    assert tree.inorder() == [5, 10, 15, 20, 25, 30, 35, 40, 50]
    assert tree.size == 9


def test_sorted_inserts_trigger_rotations() -> None:
    tree = AVLTree()
    rotations = 0
    for key in range(1, 16):
        result = tree.insert(key)
        rotations += result["metrics"]["rotations"]
        assert tree.is_balanced()
    assert rotations > 0
    assert tree.height() <= 5
    assert tree.inorder() == list(range(1, 16))


def test_duplicate_insert_is_ignored() -> None:
    tree = AVLTree()
    tree.insert(10)
    result = tree.insert(10)
    assert result["inserted"] is False
    assert tree.size == 1


def test_delete_leaf_one_child_and_two_children() -> None:
    tree = AVLTree()
    for key in [20, 10, 30, 5, 15, 25, 35, 27]:
        tree.insert(key)
    assert tree.delete(5)["deleted"] is True
    assert tree.delete(30)["deleted"] is True
    assert tree.delete(20)["deleted"] is True
    assert tree.is_balanced()
    assert tree.inorder() == [10, 15, 25, 27, 35]
    missing = tree.delete(99)
    assert missing["deleted"] is False


def test_search_trace_reports_path() -> None:
    tree = AVLTree()
    tree.load([8, 3, 10, 1, 6, 14])
    found = tree.search(6)
    assert found["found"] is True
    assert 6 in found["path"]
    missing = tree.search(7)
    assert missing["found"] is False
    assert missing["trace"]


def test_insert_trace_contains_snapshots() -> None:
    tree = AVLTree()
    result = tree.insert(1)
    result = tree.insert(2)
    result = tree.insert(3)
    assert result["metrics"]["rotations"] >= 1
    assert any(step["action"].startswith("rotate") for step in result["trace"])
    assert result["trace"][-1]["snapshot"]["root"]["key"] == 2
