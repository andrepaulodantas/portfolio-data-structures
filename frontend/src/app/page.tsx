"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { BenchmarkChart } from "@/components/BenchmarkChart";
import { GraphCanvas } from "@/components/GraphCanvas";
import { LruCanvas } from "@/components/LruCanvas";
import { TreeCanvas } from "@/components/TreeCanvas";
import { api } from "@/lib/api";
import type {
  AvlState,
  BenchmarkResult,
  GraphState,
  HashState,
  HeapState,
  LabTab,
  LruState,
  OperationResult,
  TraceStep,
} from "@/lib/types";

const TABS: Array<{ id: LabTab; label: string }> = [
  { id: "avl", label: "AVL Tree" },
  { id: "heap", label: "Min-Heap" },
  { id: "graph", label: "Weighted Graph" },
  { id: "lru", label: "Hash Map & LRU" },
  { id: "benchmarks", label: "Benchmarks" },
];

export default function HomePage() {
  const [tab, setTab] = useState<LabTab>("avl");
  const [status, setStatus] = useState("Connecting to StructLab API…");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [avl, setAvl] = useState<AvlState | null>(null);
  const [heap, setHeap] = useState<HeapState | null>(null);
  const [graph, setGraph] = useState<GraphState | null>(null);
  const [hashmap, setHashmap] = useState<HashState | null>(null);
  const [lru, setLru] = useState<LruState | null>(null);
  const [trace, setTrace] = useState<TraceStep[]>([]);
  const [stepIndex, setStepIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [metrics, setMetrics] = useState<Record<string, number>>({});
  const [benchmarks, setBenchmarks] = useState<BenchmarkResult | null>(null);

  const [avlKey, setAvlKey] = useState("45");
  const [heapValue, setHeapValue] = useState("2");
  const [heapifyText, setHeapifyText] = useState("18, 4, 11, 7, 3, 9, 20");
  const [startNode, setStartNode] = useState("Library");
  const [goalNode, setGoalNode] = useState("Studio");
  const [hashKey, setHashKey] = useState("delta");
  const [hashValue, setHashValue] = useState("4");
  const [lruKey, setLruKey] = useState("D");
  const [lruValue, setLruValue] = useState("gold");

  const currentStep = trace[stepIndex] ?? null;
  const highlight = currentStep?.highlight ?? [];

  const applyLab = useCallback(async () => {
    const state = await api.labState();
    setAvl(state.avl);
    setHeap(state.heap);
    setGraph(state.graph);
    setHashmap(state.hashmap);
    setLru(state.lru);
  }, []);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        await api.health();
        if (cancelled) return;
        await applyLab();
        const complexity = await api.complexity();
        if (cancelled) return;
        setBenchmarks({
          sizes: [],
          series: [],
          complexity: complexity.complexity,
          generatedAt: "",
        });
        setStatus("API connected");
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Unable to reach the API");
          setStatus("API offline");
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [applyLab]);

  useEffect(() => {
    if (!playing || trace.length === 0) return;
    if (stepIndex >= trace.length - 1) {
      setPlaying(false);
      return;
    }
    const timer = window.setTimeout(() => setStepIndex((value) => value + 1), 420);
    return () => window.clearTimeout(timer);
  }, [playing, stepIndex, trace.length]);

  const visualAvl = useMemo(() => {
    if (tab === "avl" && currentStep?.snapshot && "root" in currentStep.snapshot) {
      return currentStep.snapshot as unknown as AvlState;
    }
    return avl;
  }, [avl, currentStep, tab]);

  const visualHeap = useMemo(() => {
    if (tab === "heap" && currentStep?.snapshot && "array" in currentStep.snapshot) {
      return currentStep.snapshot as unknown as HeapState;
    }
    return heap;
  }, [heap, currentStep, tab]);

  const visualGraph = useMemo(() => {
    if (tab === "graph" && currentStep?.snapshot && "nodes" in currentStep.snapshot) {
      return currentStep.snapshot as unknown as GraphState;
    }
    return graph;
  }, [graph, currentStep, tab]);

  const visualLru = useMemo(() => {
    if (tab === "lru" && currentStep?.snapshot && "order" in currentStep.snapshot) {
      return currentStep.snapshot as unknown as LruState;
    }
    return lru;
  }, [lru, currentStep, tab]);

  const visualHash = useMemo(() => {
    if (tab === "lru" && currentStep?.snapshot && "buckets" in currentStep.snapshot) {
      return currentStep.snapshot as unknown as HashState;
    }
    return hashmap;
  }, [hashmap, currentStep, tab]);

  async function runOperation(work: () => Promise<OperationResult>, nextTab?: LabTab) {
    setBusy(true);
    setError(null);
    setPlaying(false);
    try {
      const result = await work();
      setTrace(result.trace ?? []);
      setMetrics(result.metrics ?? {});
      setStepIndex(0);
      if ((result.trace ?? []).length > 1) setPlaying(true);
      await applyLab();
      if (result.state) {
        if ("root" in result.state && "inorder" in result.state) setAvl(result.state as unknown as AvlState);
        if ("array" in result.state) setHeap(result.state as unknown as HeapState);
        if ("nodes" in result.state) setGraph(result.state as unknown as GraphState);
        if ("buckets" in result.state) setHashmap(result.state as unknown as HashState);
        if ("order" in result.state) setLru(result.state as unknown as LruState);
      }
      if (nextTab) setTab(nextTab);
      setStatus(result.trace?.at(-1)?.message ?? "Operation complete");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Operation failed");
    } finally {
      setBusy(false);
    }
  }

  async function runBenchmarks() {
    setBusy(true);
    setError(null);
    setStatus("Running empirical benchmarks…");
    try {
      const result = await api.runBenchmarks();
      setBenchmarks(result);
      setTab("benchmarks");
      setStatus(`Benchmarks completed at ${result.generatedAt}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Benchmark failed");
    } finally {
      setBusy(false);
    }
  }

  const nodeOptions = graph?.nodes.map((node) => node.id) ?? [];

  return (
    <main className="mx-auto min-h-screen max-w-[1440px] px-5 py-3">
      <header className="mb-3 flex flex-wrap items-end justify-between gap-3 border-b border-slate-800 pb-3">
        <div>
          <p className="text-xs uppercase tracking-[0.28em] text-sky-300">André Paulo Dantas de Araújo</p>
          <h1 className="text-2xl font-semibold text-white">StructLab</h1>
          <p className="text-sm text-slate-400">
            Interactive data structures and algorithms visualizer with empirical Big-O benchmarks.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="rounded-full border border-slate-700 px-3 py-1 text-xs text-slate-300">{status}</span>
          <button
            className="rounded-lg bg-sky-500 px-3 py-2 text-sm font-medium text-slate-950"
            onClick={() => runOperation(async () => {
              const state = await api.resetLab();
              setAvl(state.avl);
              setHeap(state.heap);
              setGraph(state.graph);
              setHashmap(state.hashmap);
              setLru(state.lru);
              return { state: {}, trace: [], metrics: {} };
            })}
            disabled={busy}
          >
            Reset lab
          </button>
        </div>
      </header>

      <nav className="mb-3 flex flex-wrap gap-2">
        {TABS.map((item) => (
          <button
            key={item.id}
            onClick={() => setTab(item.id)}
            className={`rounded-full px-4 py-2 text-sm ${
              tab === item.id ? "bg-sky-400 text-slate-950" : "border border-slate-700 text-slate-300"
            }`}
          >
            {item.label}
          </button>
        ))}
      </nav>

      {error ? (
        <div className="mb-4 rounded-xl border border-rose-700 bg-rose-950/40 px-4 py-3 text-sm text-rose-200">{error}</div>
      ) : null}

      {tab !== "benchmarks" ? (
        <section className="grid gap-4 lg:grid-cols-[280px_minmax(0,1fr)_300px]">
          <aside className="rounded-2xl border border-slate-800 bg-[#0d1b2e] p-4">
            <h2 className="mb-3 text-sm font-semibold uppercase tracking-[0.18em] text-slate-400">Operations</h2>
            {tab === "avl" ? (
              <div className="space-y-3">
                <label className="block text-xs text-slate-400">
                  Key
                  <input
                    className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                    value={avlKey}
                    onChange={(event) => setAvlKey(event.target.value)}
                  />
                </label>
                <div className="grid grid-cols-2 gap-2">
                  <ActionButton disabled={busy} onClick={() => runOperation(() => api.avlInsert(Number(avlKey)))}>
                    Insert
                  </ActionButton>
                  <ActionButton disabled={busy} onClick={() => runOperation(() => api.avlDelete(Number(avlKey)))}>
                    Delete
                  </ActionButton>
                  <ActionButton disabled={busy} onClick={() => runOperation(() => api.avlSearch(Number(avlKey)))}>
                    Search
                  </ActionButton>
                  <ActionButton
                    disabled={busy}
                    onClick={() => runOperation(() => api.avlLoad([50, 25, 75, 10, 30, 60, 80, 5, 27, 65]))}
                  >
                    Load sample
                  </ActionButton>
                </div>
                <p className="text-xs leading-5 text-slate-400">
                  Inserts and deletes rebalance with LL, RR, LR, and RL rotations. Each comparison is captured in the trace.
                </p>
              </div>
            ) : null}

            {tab === "heap" ? (
              <div className="space-y-3">
                <label className="block text-xs text-slate-400">
                  Value
                  <input
                    className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                    value={heapValue}
                    onChange={(event) => setHeapValue(event.target.value)}
                  />
                </label>
                <div className="grid grid-cols-2 gap-2">
                  <ActionButton disabled={busy} onClick={() => runOperation(() => api.heapPush(Number(heapValue)))}>
                    Push
                  </ActionButton>
                  <ActionButton disabled={busy} onClick={() => runOperation(() => api.heapPop())}>
                    Pop min
                  </ActionButton>
                </div>
                <label className="block text-xs text-slate-400">
                  Heapify values
                  <input
                    className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                    value={heapifyText}
                    onChange={(event) => setHeapifyText(event.target.value)}
                  />
                </label>
                <ActionButton
                  disabled={busy}
                  onClick={() =>
                    runOperation(() =>
                      api.heapify(
                        heapifyText
                          .split(",")
                          .map((part) => Number(part.trim()))
                          .filter((value) => Number.isFinite(value)),
                      ),
                    )
                  }
                >
                  Heapify
                </ActionButton>
              </div>
            ) : null}

            {tab === "graph" ? (
              <div className="space-y-3">
                <label className="block text-xs text-slate-400">
                  Start
                  <select
                    className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                    value={startNode}
                    onChange={(event) => setStartNode(event.target.value)}
                  >
                    {nodeOptions.map((id) => (
                      <option key={id}>{id}</option>
                    ))}
                  </select>
                </label>
                <label className="block text-xs text-slate-400">
                  Goal
                  <select
                    className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                    value={goalNode}
                    onChange={(event) => setGoalNode(event.target.value)}
                  >
                    {nodeOptions.map((id) => (
                      <option key={id}>{id}</option>
                    ))}
                  </select>
                </label>
                <ActionButton disabled={busy} onClick={() => runOperation(() => api.dijkstra(startNode, goalNode))}>
                  Run Dijkstra
                </ActionButton>
                <ActionButton disabled={busy} onClick={() => runOperation(() => api.astar(startNode, goalNode))}>
                  Run A*
                </ActionButton>
                <ActionButton disabled={busy} onClick={() => runOperation(() => api.graphSample())}>
                  Reload sample map
                </ActionButton>
              </div>
            ) : null}

            {tab === "lru" ? (
              <div className="space-y-3">
                <label className="block text-xs text-slate-400">
                  LRU key
                  <input
                    className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                    value={lruKey}
                    onChange={(event) => setLruKey(event.target.value)}
                  />
                </label>
                <label className="block text-xs text-slate-400">
                  LRU value
                  <input
                    className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                    value={lruValue}
                    onChange={(event) => setLruValue(event.target.value)}
                  />
                </label>
                <div className="grid grid-cols-2 gap-2">
                  <ActionButton disabled={busy} onClick={() => runOperation(() => api.lruPut(lruKey, lruValue))}>
                    Cache put
                  </ActionButton>
                  <ActionButton disabled={busy} onClick={() => runOperation(() => api.lruGet(lruKey))}>
                    Cache get
                  </ActionButton>
                </div>
                <label className="block text-xs text-slate-400">
                  Hash key
                  <input
                    className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                    value={hashKey}
                    onChange={(event) => setHashKey(event.target.value)}
                  />
                </label>
                <label className="block text-xs text-slate-400">
                  Hash value
                  <input
                    className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-white"
                    value={hashValue}
                    onChange={(event) => setHashValue(event.target.value)}
                  />
                </label>
                <div className="grid grid-cols-2 gap-2">
                  <ActionButton disabled={busy} onClick={() => runOperation(() => api.hashPut(hashKey, hashValue))}>
                    Hash put
                  </ActionButton>
                  <ActionButton disabled={busy} onClick={() => runOperation(() => api.hashGet(hashKey))}>
                    Hash get
                  </ActionButton>
                </div>
              </div>
            ) : null}
          </aside>

          <section className="space-y-3">
            {tab === "avl" && visualAvl ? (
              <>
                <MetricRow
                  items={[
                    ["Nodes", visualAvl.size],
                    ["Height", visualAvl.height],
                    ["In-order", visualAvl.inorder.join(" ") || "—"],
                  ]}
                />
                <TreeCanvas root={visualAvl.root} highlight={highlight} subtitle="AVL tree · balance factors shown under each node" />
              </>
            ) : null}
            {tab === "heap" && visualHeap ? (
              <>
                <MetricRow items={[["Size", visualHeap.size], ["Minimum", visualHeap.array[0] ?? "—"]]} />
                <TreeCanvas root={visualHeap.root} highlight={highlight} subtitle="Binary heap tree" />
                <div className="flex flex-wrap gap-2">
                  {visualHeap.array.map((value, index) => (
                    <div
                      key={`${value}-${index}`}
                      className={`rounded-lg border px-3 py-2 text-center ${
                        highlight.map(String).includes(String(index))
                          ? "border-sky-300 bg-sky-500/20"
                          : "border-slate-700 bg-slate-900"
                      }`}
                    >
                      <p className="text-[10px] text-slate-500">[{index}]</p>
                      <p className="font-semibold text-white">{value}</p>
                    </div>
                  ))}
                </div>
              </>
            ) : null}
            {tab === "graph" && visualGraph ? (
              <>
                <MetricRow
                  items={[
                    ["Algorithm", visualGraph.algorithm ?? "idle"],
                    ["Path", visualGraph.path?.join(" → ") || "—"],
                  ]}
                />
                <GraphCanvas graph={visualGraph} highlight={highlight} />
              </>
            ) : null}
            {tab === "lru" && visualLru && visualHash ? (
              <LruCanvas lru={visualLru} hashmap={visualHash} highlight={highlight} />
            ) : null}
          </section>

          <aside className="rounded-2xl border border-slate-800 bg-[#0d1b2e] p-4">
            <h2 className="mb-3 text-sm font-semibold uppercase tracking-[0.18em] text-slate-400">Step trace</h2>
            <div className="mb-3 flex gap-2">
              <ActionButton disabled={stepIndex <= 0} onClick={() => setStepIndex((value) => Math.max(0, value - 1))}>
                Prev
              </ActionButton>
              <ActionButton disabled={trace.length === 0} onClick={() => setPlaying((value) => !value)}>
                {playing ? "Pause" : "Play"}
              </ActionButton>
              <ActionButton
                disabled={stepIndex >= trace.length - 1}
                onClick={() => setStepIndex((value) => Math.min(trace.length - 1, value + 1))}
              >
                Next
              </ActionButton>
            </div>
            <p className="mb-2 text-xs text-slate-400">
              Step {trace.length ? stepIndex + 1 : 0} / {trace.length}
            </p>
            <p className="min-h-[72px] rounded-xl border border-slate-700 bg-slate-950/60 p-3 text-sm text-slate-200">
              {currentStep?.message ?? "Run an operation to populate the step-by-step trace."}
            </p>
            <dl className="mt-4 grid grid-cols-2 gap-2 text-xs">
              {Object.entries(metrics).map(([key, value]) => (
                <div key={key} className="rounded-lg border border-slate-700 px-2 py-2">
                  <dt className="uppercase tracking-wide text-slate-500">{key}</dt>
                  <dd className="text-sm text-white">{value}</dd>
                </div>
              ))}
            </dl>
            <div className="mt-3 max-h-[140px] space-y-1 overflow-auto text-xs text-slate-400">
              {trace.map((step) => (
                <button
                  key={step.index}
                  className={`block w-full rounded px-2 py-1 text-left ${
                    step.index === stepIndex ? "bg-sky-500/20 text-sky-100" : "hover:bg-slate-800"
                  }`}
                  onClick={() => {
                    setPlaying(false);
                    setStepIndex(step.index);
                  }}
                >
                  {step.index + 1}. {step.action}
                </button>
              ))}
            </div>
          </aside>
        </section>
      ) : (
        <BenchmarkView result={benchmarks} busy={busy} onRun={runBenchmarks} />
      )}

      <section className="mt-3 rounded-2xl border border-slate-800 bg-[#0d1b2e] p-3">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-400">Benchmark metrics</h2>
            <p className="text-xs text-slate-500">
              Wall-clock measurements from N = 100 to 10,000, fitted against theoretical growth curves.
            </p>
          </div>
          <button
            className="rounded-lg border border-sky-400 px-3 py-2 text-sm text-sky-200"
            onClick={runBenchmarks}
            disabled={busy}
          >
            {busy ? "Working…" : "Run live benchmarks"}
          </button>
        </div>
        {benchmarks?.series.length ? (
          <div className="grid gap-3 md:grid-cols-4">
            {benchmarks.series.slice(0, 4).map((series) => {
              const last = series.points.at(-1);
              return (
                <div key={series.id} className="rounded-xl border border-slate-700 bg-slate-950/50 p-3">
                  <p className="text-xs text-slate-400">{series.label}</p>
                  <p className="text-lg font-semibold text-white">{last ? `${last.timeMs.toFixed(2)} ms` : "—"}</p>
                  <p className="text-xs text-slate-500">
                    n={last?.n ?? "—"} · {series.complexity} · R² {series.rSquared.toFixed(2)}
                  </p>
                </div>
              );
            })}
          </div>
        ) : (
          <p className="text-sm text-slate-400">Run the suite to populate live timing cards and Big-O overlays.</p>
        )}
      </section>
    </main>
  );
}

function ActionButton({
  children,
  onClick,
  disabled,
}: {
  children: React.ReactNode;
  onClick: () => void;
  disabled?: boolean;
}) {
  return (
    <button
      className="rounded-lg bg-slate-100 px-3 py-2 text-sm font-medium text-slate-950"
      onClick={onClick}
      disabled={disabled}
    >
      {children}
    </button>
  );
}

function MetricRow({ items }: { items: Array<[string, string | number]> }) {
  return (
    <div className="flex flex-wrap gap-2">
      {items.map(([label, value]) => (
        <div key={label} className="rounded-xl border border-slate-800 bg-slate-950/40 px-3 py-2">
          <p className="text-[10px] uppercase tracking-wide text-slate-500">{label}</p>
          <p className="text-sm text-white">{value}</p>
        </div>
      ))}
    </div>
  );
}

function BenchmarkView({
  result,
  busy,
  onRun,
}: {
  result: BenchmarkResult | null;
  busy: boolean;
  onRun: () => void;
}) {
  return (
    <section className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold text-white">Empirical benchmark suite</h2>
          <p className="text-sm text-slate-400">
            Each series reports measured runtime and a least-squares overlay of the predicted Big-O curve.
          </p>
        </div>
        <button className="rounded-lg bg-sky-400 px-4 py-2 text-sm font-medium text-slate-950" onClick={onRun} disabled={busy}>
          {busy ? "Running…" : "Run benchmarks"}
        </button>
      </div>
      {result?.series.length ? (
        <div className="grid gap-4 lg:grid-cols-2">
          {result.series.map((series) => (
            <BenchmarkChart key={series.id} series={series} />
          ))}
        </div>
      ) : (
        <div className="rounded-2xl border border-dashed border-slate-700 p-8 text-slate-400">
          No measurements yet. Run the suite to compare AVL, heap, hash map, LRU, and baseline curves.
        </div>
      )}
      <div className="overflow-hidden rounded-2xl border border-slate-800">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-900 text-xs uppercase tracking-wide text-slate-400">
            <tr>
              <th className="px-3 py-2">Structure</th>
              <th className="px-3 py-2">Operation</th>
              <th className="px-3 py-2">Average</th>
              <th className="px-3 py-2">Worst</th>
              <th className="px-3 py-2">Space</th>
              <th className="px-3 py-2">Notes</th>
            </tr>
          </thead>
          <tbody>
            {(result?.complexity ?? []).map((row) => (
              <tr key={`${row.structure}-${row.operation}`} className="border-t border-slate-800">
                <td className="px-3 py-2 text-white">{row.structure}</td>
                <td className="px-3 py-2">{row.operation}</td>
                <td className="px-3 py-2 text-sky-300">{row.average}</td>
                <td className="px-3 py-2">{row.worst}</td>
                <td className="px-3 py-2">{row.space}</td>
                <td className="px-3 py-2 text-slate-400">{row.notes}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
