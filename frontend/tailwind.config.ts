import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#0a0e1a",
          900: "#0f1424",
          850: "#131a2e",
          800: "#171f36",
          700: "#212b47",
          600: "#2c3859",
        },
        accent: {
          500: "#4f7cff",
          400: "#6b91ff",
          300: "#93aeff",
        },
        risk: {
          low: "#22c55e",
          medium: "#eab308",
          high: "#f97316",
          critical: "#ef4444",
        },
      },
      fontFamily: {
        sans: ["var(--font-inter)", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(79,124,255,0.15), 0 8px 24px -8px rgba(79,124,255,0.25)",
      },
    },
  },
  plugins: [],
};
export default config;
