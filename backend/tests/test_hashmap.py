"""Unit tests for the open-addressing hash map."""

from app.structures.hashmap import HashMap


def test_put_get_delete_round_trip() -> None:
    table = HashMap(capacity=8)
    table.put("alpha", "1")
    table.put("bravo", "2")
    hit = table.get("alpha")
    assert hit["found"] is True
    assert hit["value"] == "1"
    miss = table.get("missing")
    assert miss["found"] is False
    deleted = table.delete("bravo")
    assert deleted["deleted"] is True
    assert table.get("bravo")["found"] is False
    assert table.size == 1


def test_update_existing_key() -> None:
    table = HashMap(capacity=8)
    table.put("alpha", "1")
    result = table.put("alpha", "9")
    assert result["updated"] is True
    assert table.get("alpha")["value"] == "9"
    assert table.size == 1


def test_resize_preserves_entries() -> None:
    table = HashMap(capacity=4)
    for i in range(20):
        table.put(f"key{i}", f"value{i}")
    assert table.capacity > 4
    for i in range(20):
        assert table.get(f"key{i}")["value"] == f"value{i}"
    assert table.size == 20


def test_raw_helpers_match_public_api() -> None:
    table = HashMap(capacity=8)
    table.raw_put("alpha", "1")
    assert table.raw_get("alpha") == "1"
    assert table.raw_get("nope") is None
