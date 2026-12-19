"""Tests for the empirical benchmark runner."""

from app.benchmarks.runner import COMPLEXITY_CATALOG, run_benchmarks


def test_complexity_catalog_covers_core_structures() -> None:
    names = {row["structure"] for row in COMPLEXITY_CATALOG}
    assert "AVL Tree" in names
    assert "Min-Heap" in names
    assert "Hash Map" in names
    assert "LRU Cache" in names
    assert "Weighted Graph" in names


def test_run_benchmarks_returns_series_for_small_sizes() -> None:
    result = run_benchmarks(sizes=[50, 100, 200], seed=7)
    assert result["sizes"] == [50, 100, 200]
    assert len(result["series"]) >= 6
    for series in result["series"]:
        assert len(series["points"]) == 3
        assert series["complexity"]
        for point in series["points"]:
            assert point["timeMs"] >= 0
            assert "theoreticalMs" in point
