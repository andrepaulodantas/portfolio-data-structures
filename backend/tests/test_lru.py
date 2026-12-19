"""Unit tests for the LRU cache."""

from app.structures.lru import LRUCache


def test_hit_miss_and_eviction_order() -> None:
    cache = LRUCache(capacity=2)
    cache.put("A", "1")
    cache.put("B", "2")
    hit = cache.get("A")
    assert hit["hit"] is True
    assert hit["value"] == "1"
    miss = cache.get("Z")
    assert miss["hit"] is False
    result = cache.put("C", "3")
    assert result["evicted"] == "B"
    assert cache.get("B")["hit"] is False
    assert cache.get("A")["hit"] is True
    assert cache.get("C")["value"] == "3"
    assert cache.snapshot()["order"][0]["key"] == "C"


def test_update_moves_key_to_front() -> None:
    cache = LRUCache(capacity=3)
    cache.put("A", "1")
    cache.put("B", "2")
    cache.put("A", "9")
    order = [item["key"] for item in cache.snapshot()["order"]]
    assert order[0] == "A"
    assert cache.get("A")["value"] == "9"


def test_capacity_validation() -> None:
    try:
        LRUCache(capacity=0)
        raised = False
    except ValueError:
        raised = True
    assert raised
