export type TraceStep = {
  index: number;
  action: string;
  message: string;
  highlight: Array<string | number>;
  snapshot: Record<string, unknown>;
  result?: string;
  evicted?: string;
};

export type OperationResult = {
  state: Record<string, unknown>;
  trace: TraceStep[];
  metrics: Record<string, number>;
  [key: string]: unknown;
};

export type AvlNode = {
  key: number;
  height: number;
  balance: number;
  left: AvlNode | null;
  right: AvlNode | null;
};

export type AvlState = {
  kind: "avl";
  size: number;
  height: number;
  inorder: number[];
  root: AvlNode | null;
};

export type HeapNode = {
  key: number;
  index: number;
  left: HeapNode | null;
  right: HeapNode | null;
};

export type HeapState = {
  kind: "heap";
  size: number;
  array: number[];
  root: HeapNode | null;
};

export type GraphNode = { id: string; x: number; y: number };
export type GraphEdge = { source: string; target: string; weight: number };

export type GraphState = {
  kind: "graph";
  nodes: GraphNode[];
  edges: GraphEdge[];
  algorithm?: string;
  start?: string;
  goal?: string;
  current?: string | null;
  visited?: string[];
  distances?: Record<string, number | null>;
  path?: string[];
  activeEdge?: { source: string; target: string } | null;
};

export type HashBucket = {
  index: number;
  state: "empty" | "tombstone" | "occupied";
  key: string | null;
  value: string | null;
};

export type HashState = {
  kind: "hashmap";
  capacity: number;
  size: number;
  loadFactor: number;
  collisions: number;
  buckets: HashBucket[];
};

export type LruState = {
  kind: "lru";
  capacity: number;
  size: number;
  hits: number;
  misses: number;
  evictions: number;
  order: Array<{ key: string; value: string }>;
  mapKeys: string[];
};

export type LabState = {
  avl: AvlState;
  heap: HeapState;
  graph: GraphState;
  hashmap: HashState;
  lru: LruState;
};

export type BenchmarkPoint = {
  n: number;
  timeMs: number;
  ops: number;
  theoreticalMs: number;
};

export type BenchmarkSeries = {
  id: string;
  label: string;
  theoretical: string;
  complexity: string;
  color: string;
  points: BenchmarkPoint[];
  rSquared: number;
};

export type ComplexityRow = {
  structure: string;
  operation: string;
  average: string;
  worst: string;
  space: string;
  notes: string;
};

export type BenchmarkResult = {
  sizes: number[];
  series: BenchmarkSeries[];
  complexity: ComplexityRow[];
  generatedAt: string;
};

export type LabTab = "avl" | "heap" | "graph" | "lru" | "benchmarks";
