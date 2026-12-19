"""Unit tests for Dijkstra and A* pathfinding."""

from app.structures.graph import WeightedGraph


def _sample() -> WeightedGraph:
    graph = WeightedGraph()
    graph.load_sample()
    return graph


def test_dijkstra_finds_shortest_campus_path() -> None:
    graph = _sample()
    result = graph.dijkstra("Library", "Studio")
    assert result["found"] is True
    assert result["path"][0] == "Library"
    assert result["path"][-1] == "Studio"
    assert result["distance"] == 14
    assert result["trace"]


def test_astar_matches_dijkstra_cost() -> None:
    graph = _sample()
    dijkstra = graph.dijkstra("Gate", "Lab")
    astar = graph.astar("Gate", "Lab")
    assert dijkstra["found"] and astar["found"]
    assert dijkstra["distance"] == astar["distance"]
    assert astar["path"][0] == "Gate"
    assert astar["path"][-1] == "Lab"


def test_unreachable_nodes() -> None:
    graph = WeightedGraph()
    graph.add_node("A", 0, 0)
    graph.add_node("B", 10, 0)
    result = graph.dijkstra("A", "B")
    assert result["found"] is False
    assert result["path"] == []


def test_negative_weight_rejected() -> None:
    graph = WeightedGraph()
    try:
        graph.add_edge("A", "B", -1)
        raised = False
    except ValueError:
        raised = True
    assert raised
