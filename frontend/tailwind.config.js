/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: '#FF5722',
          soft: 'rgba(255, 87, 34, 0.12)',
        },
        ink: {
          900: '#0A0A0A',
          800: '#111111',
          700: '#141414',
          600: '#1C1C1C',
        },
      },
      fontFamily: {
        mono: ['"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
    },
  },
  plugins: [],
}
