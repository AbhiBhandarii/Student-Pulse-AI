/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      fontFamily: {
        display: ['"Space Grotesk"', 'system-ui', 'sans-serif'],
        sans: ['"Plus Jakarta Sans"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      colors: {
        cobalt: {
          50: '#EEF2FF',
          100: '#DCE3FF',
          500: '#2B4BFF',
          600: '#1D3AE0',
          700: '#142CB8',
        },
        limepulse: {
          300: '#D9FC72',
          400: '#C8FA3C',
          500: '#B1E619',
        },
        coral: {
          100: '#FFE5DE',
          500: '#FF5A36',
          600: '#E6421F',
        },
        iris: {
          100: '#EDE6FF',
          500: '#7B4DFF',
          600: '#6433E8',
        },
        mint: {
          100: '#D8FAF1',
          500: '#00B894',
          600: '#009678',
        },
        paper: {
          DEFAULT: '#F5F2EA',
          soft: '#ECE7DA',
          card: '#FFFFFF',
        },
        ink: {
          DEFAULT: '#111318',
          muted: '#525766',
          dark: '#0B0D12',
          panel: '#131620',
          line: '#2A3042',
        }
      }
    },
  },
  plugins: [],
}
