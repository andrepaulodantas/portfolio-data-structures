import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "StructLab | Data Structures Visualizer",
  description:
    "Interactive AVL trees, heaps, graphs, hash maps, and LRU caches with empirical Big-O benchmarks.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  );
}
