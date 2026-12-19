"use client";

import type { GraphState } from "@/lib/types";

export function GraphCanvas({
  graph,
  highlight,
}: {
  graph: GraphState;
  highlight: Array<string | number>;
}) {
  const width = 760;
  const height = 340;
  const nodes = graph.nodes ?? [];
  const edges = graph.edges ?? [];
  const path = graph.path ?? [];
  const visited = new Set(graph.visited ?? []);
  const highlightSet = new Set(highlight.map(String));
  const pathEdges = new Set<string>();
  for (let i = 0; i < path.length - 1; i += 1) {
    pathEdges.add([path[i], path[i + 1]].sort().join("|"));
  }

  const xs = nodes.map((node) => node.x);
  const ys = nodes.map((node) => node.y);
  const minX = Math.min(...xs, 0);
  const maxX = Math.max(...xs, 1);
  const minY = Math.min(...ys, 0);
  const maxY = Math.max(...ys, 1);
  const pad = 48;
  const scaleX = (width - pad * 2) / Math.max(maxX - minX, 1);
  const scaleY = (height - pad * 2) / Math.max(maxY - minY, 1);
  const project = (node: { x: number; y: number }) => ({
    x: pad + (node.x - minX) * scaleX,
    y: pad + (node.y - minY) * scaleY,
  });
  const byId = Object.fromEntries(nodes.map((node) => [node.id, { ...node, ...project(node) }]));

  return (
    <div className="rounded-2xl border border-slate-700/70 bg-slate-950/50 p-3">
      <svg viewBox={`0 0 ${width} ${height}`} className="h-[340px] w-full">
        {edges.map((edge) => {
          const source = byId[edge.source];
          const target = byId[edge.target];
          if (!source || !target) return null;
          const key = [edge.source, edge.target].sort().join("|");
          const onPath = pathEdges.has(key);
          const active =
            graph.activeEdge &&
            ((graph.activeEdge.source === edge.source && graph.activeEdge.target === edge.target) ||
              (graph.activeEdge.source === edge.target && graph.activeEdge.target === edge.source));
          return (
            <g key={key}>
              <line
                x1={source.x}
                y1={source.y}
                x2={target.x}
                y2={target.y}
                stroke={onPath ? "#34d399" : active ? "#fbbf24" : "#334155"}
                strokeWidth={onPath || active ? 4 : 2}
              />
              <text
                x={(source.x + target.x) / 2}
                y={(source.y + target.y) / 2 - 6}
                fill="#94a3b8"
                fontSize="11"
                textAnchor="middle"
              >
                {edge.weight}
              </text>
            </g>
          );
        })}
        {nodes.map((node) => {
          const onPath = path.includes(node.id);
          const isCurrent = graph.current === node.id;
          const isVisited = visited.has(node.id);
          const active = highlightSet.has(node.id) || isCurrent;
          const fill = onPath ? "#065f46" : active ? "#0ea5e9" : isVisited ? "#1e3a5f" : "#12263f";
          return (
            <g key={node.id}>
              <circle
                cx={node.x}
                cy={node.y}
                r={24}
                fill={fill}
                stroke={onPath ? "#6ee7b7" : "#38bdf8"}
                strokeWidth={2}
              />
              <text
                x={node.x}
                y={node.y + 4}
                textAnchor="middle"
                fill="#f8fafc"
                fontSize="10"
                fontWeight={700}
              >
                {node.id}
              </text>
              {graph.distances && graph.distances[node.id] != null ? (
                <text x={node.x} y={node.y + 38} textAnchor="middle" fill="#7dd3fc" fontSize="10">
                  d={graph.distances[node.id]}
                </text>
              ) : null}
            </g>
          );
        })}
      </svg>
    </div>
  );
}
