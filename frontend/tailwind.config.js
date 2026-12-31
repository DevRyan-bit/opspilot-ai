/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        bg: { DEFAULT: "#0b0f1a", card: "#111827", muted: "#1f2937" },
        accent: { DEFAULT: "#3b82f6", green: "#22c55e", red: "#ef4444", amber: "#f59e0b" },
      },
    },
  },
  plugins: [],
};
