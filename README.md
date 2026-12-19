# StructLab

Interactive data structures and algorithms visualizer with live operation traces and empirical Big-O benchmarks.

![StructLab laboratory showing an AVL tree and benchmark metrics](docs/screenshot.png)

StructLab is a portfolio project by **André Paulo Dantas de Araújo**. The lab lets you insert, delete, search, heapify, and pathfind against from-scratch implementations, then compare measured runtimes with theoretical complexity curves.

## Architecture

```mermaid
flowchart LR
  UI[Next.js Lab UI] -->|REST JSON| API[FastAPI]
  API --> AVL[AVL Tree]
  API --> HEAP[Min-Heap]
  API --> GRAPH[Weighted Graph]
  API --> HASH[Hash Map]
  API --> LRU[LRU Cache]
  API --> BENCH[Benchmark Runner]
  AVL --> TRACE[Step Traces]
  HEAP --> TRACE
  GRAPH --> TRACE
  HASH --> TRACE
  LRU --> TRACE
  BENCH --> CHARTS[Empirical vs Big-O Series]
  TRACE --> UI
  CHARTS --> UI
```

The Next.js App Router frontend calls a FastAPI service. Each structure records snapshots after comparisons, rotations, relaxations, probes, hits, misses, and evictions. The benchmark runner times real workloads from N = 100 to 10,000 and fits a theoretical curve to the measured points.

## Complexity Summary

| Structure | Operation | Average | Worst | Space |
| --- | --- | --- | --- | --- |
| AVL Tree | Insert / Delete / Search | O(log n) | O(log n) | O(n) |
| Unbalanced BST | Insert / Search | O(log n) | O(n) | O(n) |
| Min-Heap | Push / Pop | O(log n) | O(log n) | O(n) |
| Min-Heap | Heapify | O(n) | O(n) | O(n) |
| Hash Map | Get / Put / Delete | O(1) | O(n) | O(n) |
| LRU Cache | Get / Put | O(1) | O(1) | O(k) |
| Weighted Graph | Dijkstra | O((V + E) log V) | O((V + E) log V) | O(V) |
| Weighted Graph | A* | O((V + E) log V) | O((V + E) log V) | O(V) |

## Features

- AVL tree with LL, RR, LR, and RL rotations and balance-factor overlays
- Binary min-heap with push, pop, sift, and Floyd heapify traces
- Weighted campus graph with Dijkstra and A* pathfinding
- Open-addressing hash map with linear probing, tombstones, and resizing
- O(1) LRU cache backed by a hash map and a doubly linked list
- Empirical benchmark charts with least-squares Big-O overlays and a complexity table

## Tech Stack

- **Backend:** Python 3.11+, FastAPI, Pydantic, Uvicorn, pytest
- **Frontend:** Next.js App Router, TypeScript, Tailwind CSS, SVG visualizations
- **DevOps:** isolated Python virtualenv startup script, Docker Compose, GitHub Actions

## Repository Layout

```text
backend/app/structures   From-scratch data structures and traces
backend/app/benchmarks   Wall-clock benchmark runner
backend/app/api          FastAPI routes and in-memory lab session
backend/tests            Unit and API tests
frontend/                Next.js laboratory interface
scripts/start.sh         Multi-service local startup
docs/screenshot.png      Running application screenshot
```

## Local Setup

Requirements: Python 3.11+, Node.js 20+, and npm.

```bash
git clone https://github.com/andrepaulodantas/portfolio-data-structures.git
cd portfolio-data-structures
./scripts/start.sh
```

Then open:

- Frontend: [http://localhost:3000](http://localhost:3000)
- API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### Manual startup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend && uvicorn app.main:app --reload --port 8000
```

In a second terminal:

```bash
cd frontend
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

### Docker

```bash
docker compose up --build
```

## Tests

```bash
cd backend
pytest -q

cd ../frontend
npm run lint
npm run build
```

## API Overview

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Service health |
| GET | `/api/lab/state` | Current laboratory state |
| POST | `/api/avl/insert` | Insert an AVL key and return the rotation trace |
| POST | `/api/heap/heapify` | Build a min-heap from an array |
| POST | `/api/graph/dijkstra` | Shortest path with a Dijkstra trace |
| POST | `/api/graph/astar` | Shortest path with an A* trace |
| POST | `/api/lru/put` | Insert into the LRU cache |
| POST | `/api/benchmarks/run` | Run the empirical benchmark suite |

## License

This project is released for portfolio and educational use.
