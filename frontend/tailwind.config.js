/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        void: "#0a0e14",       // page background
        panel: "#10151f",      // card background
        "panel-2": "#161d2b",  // raised panel / hover
        line: "#232c3d",       // hairline borders
        pulse: {
          DEFAULT: "#2dd98a",  // signature phosphor-green accent
          dim: "#1a7a52",
          glow: "#63ffb8",
        },
        ink: {
          DEFAULT: "#e6ecf5",  // primary text
          dim: "#8b96a8",      // secondary text
          faint: "#4c5568",    // tertiary / labels
        },
        sev: {
          critical: "#ff4d5e",
          high: "#ff9a3d",
          medium: "#f3c94b",
          low: "#2dd98a",
        },
      },
      fontFamily: {
        mono: ["'IBM Plex Mono'", "ui-monospace", "SFMono-Regular", "monospace"],
        sans: ["'Inter'", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(45,217,138,0.25), 0 0 24px -4px rgba(45,217,138,0.35)",
      },
      keyframes: {
        sweep: {
          "0%": { transform: "translateX(-100%)" },
          "100%": { transform: "translateX(100%)" },
        },
        blink: {
          "0%, 100%": { opacity: 1 },
          "50%": { opacity: 0.35 },
        },
      },
      animation: {
        sweep: "sweep 1.8s ease-in-out infinite",
        blink: "blink 1.4s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};
