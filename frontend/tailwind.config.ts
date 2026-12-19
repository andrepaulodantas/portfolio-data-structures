import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["var(--font-geist)", "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },
      colors: {
        lab: {
          bg: "#07111f",
          panel: "#0d1b2e",
          line: "#1e3350",
          accent: "#38bdf8",
        },
      },
    },
  },
  plugins: [],
};

export default config;
