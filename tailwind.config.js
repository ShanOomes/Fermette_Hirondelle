/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './404.html', './regio/**/*.html', './blog/**/*.html', './js/**/*.js'],
  theme: {
    extend: {
      colors: {
        cream:  '#FAF7F2',
        ink:    '#2B2420',
        muted:  '#6B5F58',
        border: '#E8DFD6',
        clay: {
          100: '#F0E2DE',
          300: '#D0B3AF',
          500: '#B98C82',
          700: '#A87567',
          900: '#6E4A40',
        },
        sage: '#7A8B6F',
      },
      fontFamily: {
        serif: ['"Cormorant Garamond"', 'Georgia', 'serif'],
        sans:  ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
      },
      letterSpacing: {
        'overline': '0.14em',
      },
    },
  },
  plugins: [],
};
