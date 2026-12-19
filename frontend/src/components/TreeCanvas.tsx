"use client";

type TreeLike = {
  key: number;
  left: TreeLike | null;
  right: TreeLike | null;
  height?: number;
  balance?: number;
  index?: number;
};

type Positioned = {
  key: number;
  x: number;
  y: number;
  height?: number;
  balance?: number;
  index?: number;
  left?: Positioned;
  right?: Positioned;
};

function layout(node: TreeLike | null, depth: number, cursor: { x: number }): Positioned | null {
  if (!node) return null;
  const left = layout(node.left, depth + 1, cursor);
  const x = cursor.x;
  cursor.x += 1;
  const right = layout(node.right, depth + 1, cursor);
  return {
    key: node.key,
    x,
    y: depth,
    height: node.height,
    balance: node.balance,
    index: node.index,
    left: left ?? undefined,
    right: right ?? undefined,
  };
}

function collect(node: Positioned | undefined, nodes: Positioned[], edges: Array<[Positioned, Positioned]>) {
  if (!node) return;
  nodes.push(node);
  if (node.left) {
    edges.push([node, node.left]);
    collect(node.left, nodes, edges);
  }
  if (node.right) {
    edges.push([node, node.right]);
    collect(node.right, nodes, edges);
  }
}

export function TreeCanvas({
  root,
  highlight,
  subtitle,
}: {
  root: TreeLike | null;
  highlight: Array<string | number>;
  subtitle?: string;
}) {
  const width = 760;
  const height = 280;
  if (!root) {
    return (
      <div className="flex h-[280px] items-center justify-center rounded-2xl border border-slate-700/70 bg-slate-950/40 text-slate-400">
        Empty structure. Insert a value to begin.
      </div>
    );
  }

  const positioned = layout(root, 0, { x: 0 });
  const nodes: Positioned[] = [];
  const edges: Array<[Positioned, Positioned]> = [];
  collect(positioned ?? undefined, nodes, edges);
  const maxX = Math.max(...nodes.map((node) => node.x), 1);
  const maxY = Math.max(...nodes.map((node) => node.y), 1);
  const padX = 48;
  const padY = 36;
  const scaleX = Math.min(72, (width - padX * 2) / Math.max(maxX, 1));
  const scaleY = Math.min(68, (height - padY * 2) / Math.max(maxY, 1));
  const usedWidth = maxX * scaleX;
  const offsetX = (width - usedWidth) / 2;
  const highlightSet = new Set(highlight.map(String));

  const project = (node: Positioned) => ({
    cx: offsetX + node.x * scaleX,
    cy: padY + node.y * scaleY,
  });

  return (
    <div className="rounded-2xl border border-slate-700/70 bg-slate-950/50 p-3">
      {subtitle ? <p className="mb-2 px-2 text-xs uppercase tracking-[0.2em] text-slate-400">{subtitle}</p> : null}
      <svg viewBox={`0 0 ${width} ${height}`} className="h-[280px] w-full">
        {edges.map(([from, to], index) => {
          const a = project(from);
          const b = project(to);
          return (
            <line
              key={`${from.key}-${to.key}-${index}`}
              x1={a.cx}
              y1={a.cy}
              x2={b.cx}
              y2={b.cy}
              stroke="#334155"
              strokeWidth={2}
            />
          );
        })}
        {nodes.map((node) => {
          const { cx, cy } = project(node);
          const active = highlightSet.has(String(node.key)) || highlightSet.has(String(node.index));
          return (
            <g key={`${node.key}-${node.x}-${node.y}`}>
              <circle
                cx={cx}
                cy={cy}
                r={20}
                fill={active ? "#0ea5e9" : "#12263f"}
                stroke={active ? "#7dd3fc" : "#38bdf8"}
                strokeWidth={2}
              />
              <text x={cx} y={cy + 5} textAnchor="middle" fill="#f8fafc" fontSize="13" fontWeight={700}>
                {node.key}
              </text>
              {typeof node.balance === "number" ? (
                <text x={cx} y={cy + 36} textAnchor="middle" fill="#94a3b8" fontSize="10">
                  bf {node.balance}
                </text>
              ) : null}
            </g>
          );
        })}
      </svg>
    </div>
  );
}
