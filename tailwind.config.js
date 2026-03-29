/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Sora", "ui-sans-serif", "system-ui", "sans-serif"],
        display: ["Clash Display", "Sora", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      colors: {
        obsidian: "#07030f",
        panel: "#120a24",
        ink: "#f7f1ff",
        muted: "#b8adce",
        neon: "#8b5cf6",
        cyan: "#2dd4bf",
        magenta: "#ec4899",
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(168, 85, 247, 0.18), 0 30px 80px rgba(15, 7, 33, 0.45)",
      },
      backgroundImage: {
        grid: "linear-gradient(rgba(255,255,255,0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.05) 1px, transparent 1px)",
      },
      animation: {
        float: "float 10s ease-in-out infinite",
      },
      keyframes: {
        float: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%": { transform: "translateY(-10px)" },
        },
      },
    },
  },
  plugins: [],
};
