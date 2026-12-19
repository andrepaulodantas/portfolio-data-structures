"use client";

import type { BenchmarkSeries } from "@/lib/types";

export function BenchmarkChart({ series }: { series: BenchmarkSeries }) {
  const width = 520;
  const height = 220;
  const pad = 36;
  const points = series.points;
  const maxN = Math.max(...points.map((point) => point.n), 1);
  const maxY = Math.max(
    ...points.map((point) => Math.max(point.timeMs, point.theoreticalMs)),
    0.001,
  );

  const toX = (n: number) => pad + (n / maxN) * (width - pad * 2);
  const toY = (value: number) => height - pad - (value / maxY) * (height - pad * 2);

  const empirical = points.map((point) => `${toX(point.n)},${toY(point.timeMs)}`).join(" ");
  const theoretical = points.map((point) => `${toX(point.n)},${toY(point.theoreticalMs)}`).join(" ");

  return (
    <div className="rounded-2xl border border-slate-700/70 bg-slate-950/50 p-4">
      <div className="mb-2 flex items-start justify-between gap-3">
        <div>
          <h3 className="text-sm font-semibold text-white">{series.label}</h3>
          <p className="text-xs text-slate-400">
            Empirical vs {series.complexity} · R² {series.rSquared.toFixed(3)}
          </p>
        </div>
        <span className="rounded-full px-2 py-1 text-[10px] uppercase tracking-wide text-slate-200" style={{ background: series.color }}>
          {series.theoretical}
        </span>
      </div>
      <svg viewBox={`0 0 ${width} ${height}`} className="h-[220px] w-full">
        <line x1={pad} y1={height - pad} x2={width - pad} y2={height - pad} stroke="#334155" />
        <line x1={pad} y1={pad} x2={pad} y2={height - pad} stroke="#334155" />
        <polyline fill="none" stroke={series.color} strokeWidth={2.5} points={empirical} />
        <polyline fill="none" stroke="#94a3b8" strokeDasharray="5 4" strokeWidth={2} points={theoretical} />
        {points.map((point) => (
          <circle key={point.n} cx={toX(point.n)} cy={toY(point.timeMs)} r={3.5} fill={series.color} />
        ))}
      </svg>
      <div className="mt-1 flex gap-4 text-[11px] text-slate-400">
        <span className="flex items-center gap-1">
          <span className="inline-block h-2 w-4 rounded" style={{ background: series.color }} /> Empirical
        </span>
        <span className="flex items-center gap-1">
          <span className="inline-block h-0.5 w-4 bg-slate-400" /> Theoretical fit
        </span>
      </div>
    </div>
  );
}
