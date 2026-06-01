import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: {
          base: "#0b0d12",
          elev: "#11141b",
          panel: "#161a23",
        },
        border: { DEFAULT: "#222837" },
        fg: { DEFAULT: "#e6e8ee", muted: "#8b91a3", dim: "#5d6473" },
        accent: { DEFAULT: "#6ea8fe", strong: "#3d82ff" },
        ok: "#3ddc97",
        warn: "#f5b041",
        err: "#ff6b6b",
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "monospace"],
      },
      boxShadow: {
        floating: "0 8px 28px rgba(0,0,0,0.45)",
      },
    },
  },
  plugins: [],
};

export default config;
