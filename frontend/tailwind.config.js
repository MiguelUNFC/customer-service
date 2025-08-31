/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./app/**/*.{ts,tsx,js,jsx}"],
  theme: {
    extend: {
      colors: {
        hh: {
          teal: "#27C2B5",
          dark: "#0F1112",
          gray: "#6B7280",
          light: "#F7F9FA",
        },
      },
      fontFamily: { display: ['"Plus Jakarta Sans"', "ui-sans-serif", "system-ui"] },
      borderRadius: { "2xl": "1rem" },
    },
  },
  plugins: [],
};
