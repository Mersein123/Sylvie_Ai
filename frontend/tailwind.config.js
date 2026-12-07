/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        orange: {
          50: '#FFF7F0',
          100: '#FFE5CC',
          200: '#FFCC99',
          300: '#FFB266',
          400: '#FF9933',
          500: '#FF6B00',
          600: '#E55A00',
          700: '#CC4D00',
          800: '#B33F00',
          900: '#993300',
        },
        dark: {
          100: '#3D3D3D',
          200: '#2D2D2D',
          300: '#1A1A1A',
          400: '#0D0D0D',
        },
        light: {
          100: '#F5F5F5',
          200: '#E8E8E8',
          300: '#D4D4D4',
          400: '#B3B3B3',
          500: '#808080',
        }
      },
      fontFamily: {
        'inter': ['Inter', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        'orange': '0 4px 20px rgba(255, 107, 0, 0.3)',
        'orange-lg': '0 8px 32px rgba(255, 107, 0, 0.4)',
        'dark': '0 4px 20px rgba(0, 0, 0, 0.5)',
      },
      animation: {
        'fade-in': 'fadeIn 0.5s ease-out',
        'slide-in': 'slideIn 0.3s ease-out',
        'pulse-orange': 'pulseOrange 2s infinite',
        'typing': 'typing 1.4s infinite ease-in-out',
        'spin-slow': 'spin 3s linear infinite',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0', transform: 'translateY(20px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        slideIn: {
          '0%': { transform: 'translateX(-100%)' },
          '100%': { transform: 'translateX(0)' },
        },
        pulseOrange: {
          '0%': { boxShadow: '0 0 0 0 rgba(255, 107, 0, 0.4)' },
          '70%': { boxShadow: '0 0 0 10px rgba(255, 107, 0, 0)' },
          '100%': { boxShadow: '0 0 0 0 rgba(255, 107, 0, 0)' },
        },
        typing: {
          '0%, 60%, 100%': { transform: 'translateY(0)' },
          '30%': { transform: 'translateY(-8px)' },
        },
      },
    },
  },
  plugins: [],
}