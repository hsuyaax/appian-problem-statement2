/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Appian-inspired color palette
        'appian-blue': '#1a56db',
        'appian-light': '#e8f0fe',
        'appian-dark': '#1e293b',
      },
    },
  },
  plugins: [],
}
