/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'f1-red': '#E10600',
        'f1-dark': '#15151E',
        'f1-black': '#000000',
        'f1-white': '#FFFFFF',
        'f1-yellow': '#FFD700',
        'f1-orange': '#FF6600',
        'f1-blue': '#0066CC',
        'f1-gray': '#1F1F2E',
        'f1-light-gray': '#2A2A3E',
        'f1-accent': '#FF1801',
      },
      fontFamily: {
        'f1': ['Inter', 'system-ui', 'sans-serif'],
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'slide-up': 'slideUp 0.3s ease-out',
      },
      keyframes: {
        slideUp: {
          '0%': { transform: 'translateY(10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        }
      }
    },
  },
  plugins: [],
}

