const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    cache: "no-store",
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed: ${response.status}`);
  }
  return (await response.json()) as T;
}

export const api = {
  health: () => request<{ status: string }>("/api/health"),
  labState: () => request<import("./types").LabState>("/api/lab/state"),
  resetLab: () => request<import("./types").LabState>("/api/lab/reset", { method: "POST" }),
  avlInsert: (key: number) =>
    request<import("./types").OperationResult>("/api/avl/insert", {
      method: "POST",
      body: JSON.stringify({ key }),
    }),
  avlDelete: (key: number) =>
    request<import("./types").OperationResult>("/api/avl/delete", {
      method: "POST",
      body: JSON.stringify({ key }),
    }),
  avlSearch: (key: number) =>
    request<import("./types").OperationResult>("/api/avl/search", {
      method: "POST",
      body: JSON.stringify({ key }),
    }),
  avlLoad: (values: number[]) =>
    request<import("./types").OperationResult>("/api/avl/load", {
      method: "POST",
      body: JSON.stringify({ values }),
    }),
  avlReset: () =>
    request<import("./types").OperationResult>("/api/avl/reset", { method: "POST" }),
  heapPush: (value: number) =>
    request<import("./types").OperationResult>("/api/heap/push", {
      method: "POST",
      body: JSON.stringify({ value }),
    }),
  heapPop: () => request<import("./types").OperationResult>("/api/heap/pop", { method: "POST" }),
  heapify: (values: number[]) =>
    request<import("./types").OperationResult>("/api/heap/heapify", {
      method: "POST",
      body: JSON.stringify({ values }),
    }),
  heapReset: () =>
    request<import("./types").OperationResult>("/api/heap/reset", { method: "POST" }),
  graphSample: () =>
    request<import("./types").OperationResult>("/api/graph/sample", { method: "POST" }),
  dijkstra: (start: string, goal: string) =>
    request<import("./types").OperationResult>("/api/graph/dijkstra", {
      method: "POST",
      body: JSON.stringify({ start, goal }),
    }),
  astar: (start: string, goal: string) =>
    request<import("./types").OperationResult>("/api/graph/astar", {
      method: "POST",
      body: JSON.stringify({ start, goal }),
    }),
  hashPut: (key: string, value: string) =>
    request<import("./types").OperationResult>("/api/hash/put", {
      method: "POST",
      body: JSON.stringify({ key, value }),
    }),
  hashGet: (key: string) =>
    request<import("./types").OperationResult>("/api/hash/get", {
      method: "POST",
      body: JSON.stringify({ key }),
    }),
  hashDelete: (key: string) =>
    request<import("./types").OperationResult>("/api/hash/delete", {
      method: "POST",
      body: JSON.stringify({ key }),
    }),
  lruPut: (key: string, value: string) =>
    request<import("./types").OperationResult>("/api/lru/put", {
      method: "POST",
      body: JSON.stringify({ key, value }),
    }),
  lruGet: (key: string) =>
    request<import("./types").OperationResult>("/api/lru/get", {
      method: "POST",
      body: JSON.stringify({ key }),
    }),
  lruReset: () =>
    request<import("./types").OperationResult>("/api/lru/reset", { method: "POST" }),
  runBenchmarks: () =>
    request<import("./types").BenchmarkResult>("/api/benchmarks/run", {
      method: "POST",
      body: JSON.stringify({ seed: 42 }),
    }),
  complexity: () =>
    request<{ complexity: import("./types").ComplexityRow[] }>("/api/benchmarks/complexity"),
};
