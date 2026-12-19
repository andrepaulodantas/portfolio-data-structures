"""API tests for StructLab endpoints."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_lab_state_contains_seeded_structures() -> None:
    client.post("/api/lab/reset")
    response = client.get("/api/lab/state")
    assert response.status_code == 200
    payload = response.json()
    assert payload["avl"]["size"] >= 1
    assert payload["heap"]["size"] >= 1
    assert payload["graph"]["nodes"]
    assert payload["lru"]["capacity"] == 4


def test_avl_insert_and_delete_endpoints() -> None:
    client.post("/api/avl/reset")
    inserted = client.post("/api/avl/insert", json={"key": 42})
    assert inserted.status_code == 200
    assert inserted.json()["state"]["size"] == 1
    assert inserted.json()["trace"]
    deleted = client.post("/api/avl/delete", json={"key": 42})
    assert deleted.json()["state"]["size"] == 0


def test_heap_push_pop_endpoints() -> None:
    client.post("/api/heap/reset")
    client.post("/api/heap/push", json={"value": 5})
    client.post("/api/heap/push", json={"value": 1})
    popped = client.post("/api/heap/pop")
    assert popped.json()["value"] == 1


def test_graph_pathfinding_endpoints() -> None:
    client.post("/api/graph/sample")
    dijkstra = client.post("/api/graph/dijkstra", json={"start": "Library", "goal": "Studio"})
    astar = client.post("/api/graph/astar", json={"start": "Library", "goal": "Studio"})
    assert dijkstra.status_code == 200
    assert astar.status_code == 200
    assert dijkstra.json()["distance"] == astar.json()["distance"]


def test_hash_and_lru_endpoints() -> None:
    client.post("/api/hash/reset")
    put = client.post("/api/hash/put", json={"key": "alpha", "value": "one"})
    assert put.status_code == 200
    got = client.post("/api/hash/get", json={"key": "alpha"})
    assert got.json()["found"] is True

    client.post("/api/lru/config", json={"capacity": 2})
    client.post("/api/lru/put", json={"key": "A", "value": "1"})
    client.post("/api/lru/put", json={"key": "B", "value": "2"})
    client.post("/api/lru/get", json={"key": "A"})
    evicted = client.post("/api/lru/put", json={"key": "C", "value": "3"})
    assert evicted.json()["evicted"] == "B"


def test_benchmark_endpoint_small_run() -> None:
    response = client.post("/api/benchmarks/run", json={"sizes": [40, 80], "seed": 1})
    assert response.status_code == 200
    payload = response.json()
    assert payload["series"]
    complexity = client.get("/api/benchmarks/complexity")
    assert complexity.status_code == 200
    assert complexity.json()["complexity"]
