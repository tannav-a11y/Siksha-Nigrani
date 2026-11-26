import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          800: "#132D50",
          900: "#0F294A",
          950: "#0A1D35",
        },
        civic: {
          blue: "#2B6CB0",
          green: "#2F855A",
          amber: "#D69E2E",
          red: "#C53030",
          grey: "#718096",
          bg: "#F7FAFC",
        }
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
      }
    },
  },
  plugins: [],
};
export default config;
