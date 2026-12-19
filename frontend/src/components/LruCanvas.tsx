"use client";

import type { HashState, LruState } from "@/lib/types";

export function LruCanvas({
  lru,
  hashmap,
  highlight,
}: {
  lru: LruState;
  hashmap: HashState;
  highlight: Array<string | number>;
}) {
  const highlightSet = new Set(highlight.map(String));
  return (
    <div className="space-y-4">
      <div className="rounded-2xl border border-slate-700/70 bg-slate-950/50 p-4">
        <div className="mb-3 flex items-center justify-between">
          <p className="text-xs uppercase tracking-[0.2em] text-slate-400">LRU order · MRU to LRU</p>
          <p className="text-xs text-slate-400">
            hits {lru.hits} · misses {lru.misses} · evictions {lru.evictions}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <span className="rounded-full border border-sky-500/40 px-3 py-1 text-xs text-sky-300">HEAD</span>
          {lru.order.map((entry, index) => {
            const active = highlightSet.has(entry.key);
            return (
              <div key={entry.key} className="flex items-center gap-3">
                <div
                  className={`min-w-[92px] rounded-xl border px-3 py-2 ${
                    active ? "border-sky-300 bg-sky-500/20" : "border-slate-600 bg-slate-900"
                  }`}
                >
                  <p className="text-sm font-semibold text-white">{entry.key}</p>
                  <p className="text-xs text-slate-400">{entry.value}</p>
                  <p className="mt-1 text-[10px] uppercase tracking-wide text-slate-500">
                    {index === 0 ? "MRU" : index === lru.order.length - 1 ? "LRU" : "cached"}
                  </p>
                </div>
                <span className="text-slate-500">↔</span>
              </div>
            );
          })}
          <span className="rounded-full border border-violet-500/40 px-3 py-1 text-xs text-violet-300">TAIL</span>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-700/70 bg-slate-950/50 p-4">
        <div className="mb-3 flex items-center justify-between">
          <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Open-addressing hash map</p>
          <p className="text-xs text-slate-400">
            size {hashmap.size}/{hashmap.capacity} · load {hashmap.loadFactor} · collisions {hashmap.collisions}
          </p>
        </div>
        <div className="grid grid-cols-4 gap-2 md:grid-cols-8">
          {hashmap.buckets.map((bucket) => {
            const active = bucket.key
              ? highlightSet.has(bucket.key)
              : highlightSet.has(String(bucket.index));
            return (
              <div
                key={bucket.index}
                className={`rounded-lg border p-2 text-center ${
                  active
                    ? "border-amber-300 bg-amber-400/10"
                    : bucket.state === "occupied"
                      ? "border-cyan-700 bg-cyan-950/40"
                      : bucket.state === "tombstone"
                        ? "border-rose-800 bg-rose-950/30"
                        : "border-slate-700 bg-slate-900"
                }`}
              >
                <p className="text-[10px] text-slate-500">#{bucket.index}</p>
                <p className="truncate text-xs font-semibold text-slate-100">
                  {bucket.state === "occupied" ? bucket.key : bucket.state}
                </p>
                <p className="truncate text-[11px] text-slate-400">{bucket.value ?? "—"}</p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
