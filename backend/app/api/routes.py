"""FastAPI route definitions for visualization and benchmarks."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.api.lab import SESSION
from app.api.schemas import (
    BenchmarkRequest,
    IntKeyRequest,
    IntListRequest,
    IntValueRequest,
    KeyRequest,
    KeyValueRequest,
    LRUConfigRequest,
    PathRequest,
)
from app.benchmarks.runner import COMPLEXITY_CATALOG, run_benchmarks
from app.structures.lru import LRUCache

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "structlab"}


@router.get("/lab/state")
def lab_state() -> dict:
    return {
        "avl": SESSION.avl.snapshot(),
        "heap": SESSION.heap.snapshot(),
        "graph": SESSION.graph.snapshot(),
        "hashmap": SESSION.hashmap.snapshot(),
        "lru": SESSION.lru.snapshot(),
    }


@router.post("/lab/reset")
def lab_reset() -> dict:
    SESSION.reset_all()
    return lab_state()


@router.post("/avl/insert")
def avl_insert(body: IntKeyRequest) -> dict:
    return SESSION.avl.insert(body.key)


@router.post("/avl/delete")
def avl_delete(body: IntKeyRequest) -> dict:
    return SESSION.avl.delete(body.key)


@router.post("/avl/search")
def avl_search(body: IntKeyRequest) -> dict:
    return SESSION.avl.search(body.key)


@router.post("/avl/load")
def avl_load(body: IntListRequest) -> dict:
    return SESSION.avl.load(body.values)


@router.post("/avl/reset")
def avl_reset() -> dict:
    SESSION.avl.clear()
    return {"state": SESSION.avl.snapshot(), "trace": [], "metrics": {}}


@router.get("/avl/state")
def avl_state() -> dict:
    return SESSION.avl.snapshot()


@router.post("/heap/push")
def heap_push(body: IntValueRequest) -> dict:
    return SESSION.heap.push(body.value)


@router.post("/heap/pop")
def heap_pop() -> dict:
    return SESSION.heap.pop()


@router.post("/heap/heapify")
def heap_heapify(body: IntListRequest) -> dict:
    return SESSION.heap.heapify(body.values)


@router.post("/heap/reset")
def heap_reset() -> dict:
    SESSION.heap.clear()
    return {"state": SESSION.heap.snapshot(), "trace": [], "metrics": {}}


@router.get("/heap/state")
def heap_state() -> dict:
    return SESSION.heap.snapshot()


@router.post("/graph/sample")
def graph_sample() -> dict:
    return SESSION.graph.load_sample()


@router.post("/graph/dijkstra")
def graph_dijkstra(body: PathRequest) -> dict:
    if body.start not in SESSION.graph.nodes or body.goal not in SESSION.graph.nodes:
        raise HTTPException(status_code=400, detail="Unknown start or goal node")
    return SESSION.graph.dijkstra(body.start, body.goal)


@router.post("/graph/astar")
def graph_astar(body: PathRequest) -> dict:
    if body.start not in SESSION.graph.nodes or body.goal not in SESSION.graph.nodes:
        raise HTTPException(status_code=400, detail="Unknown start or goal node")
    return SESSION.graph.astar(body.start, body.goal)


@router.get("/graph/state")
def graph_state() -> dict:
    return SESSION.graph.snapshot()


@router.post("/hash/put")
def hash_put(body: KeyValueRequest) -> dict:
    return SESSION.hashmap.put(body.key, body.value)


@router.post("/hash/get")
def hash_get(body: KeyRequest) -> dict:
    return SESSION.hashmap.get(body.key)


@router.post("/hash/delete")
def hash_delete(body: KeyRequest) -> dict:
    return SESSION.hashmap.delete(body.key)


@router.post("/hash/reset")
def hash_reset() -> dict:
    SESSION.hashmap.clear()
    return {"state": SESSION.hashmap.snapshot(), "trace": [], "metrics": {}}


@router.get("/hash/state")
def hash_state() -> dict:
    return SESSION.hashmap.snapshot()


@router.post("/lru/config")
def lru_config(body: LRUConfigRequest) -> dict:
    SESSION.lru = LRUCache(capacity=body.capacity)
    return {"state": SESSION.lru.snapshot(), "trace": [], "metrics": {}}


@router.post("/lru/put")
def lru_put(body: KeyValueRequest) -> dict:
    return SESSION.lru.put(body.key, body.value)


@router.post("/lru/get")
def lru_get(body: KeyRequest) -> dict:
    return SESSION.lru.get(body.key)


@router.post("/lru/reset")
def lru_reset() -> dict:
    SESSION.lru.clear()
    return {"state": SESSION.lru.snapshot(), "trace": [], "metrics": {}}


@router.get("/lru/state")
def lru_state() -> dict:
    return SESSION.lru.snapshot()


@router.get("/benchmarks/complexity")
def benchmarks_complexity() -> dict:
    return {"complexity": COMPLEXITY_CATALOG}


@router.post("/benchmarks/run")
def benchmarks_run(body: BenchmarkRequest | None = None) -> dict:
    payload = body or BenchmarkRequest()
    sizes = payload.sizes
    if sizes is not None:
        if not sizes or any(n < 10 or n > 20000 for n in sizes):
            raise HTTPException(status_code=400, detail="Each size must be between 10 and 20,000")
    return run_benchmarks(sizes=sizes, seed=payload.seed)
