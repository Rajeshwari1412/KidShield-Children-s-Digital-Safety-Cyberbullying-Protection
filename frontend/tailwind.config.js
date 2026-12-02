/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        shield: {
          50: "#eff8ff",
          100: "#dbeffe",
          200: "#bfe3fe",
          500: "#2b7de9",
          600: "#1d63c7",
          700: "#184fa1",
          900: "#173c73",
        },
        calm: {
          50: "#f2fbf7",
          100: "#dcf5ea",
          500: "#1c9c6c",
          600: "#147d56",
        },
        warm: {
          50: "#fff9ed",
          100: "#ffefd4",
          500: "#d97706",
          600: "#b45309",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "sans-serif"],
      },
    },
  },
  plugins: [],
};
