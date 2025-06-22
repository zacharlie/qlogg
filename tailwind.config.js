/** @type {import('tailwindcss').Config} */
import withMT from '@material-tailwind/html/utils/withMT';

/** @type {import('tailwindcss').Config} */
module.exports = withMT({
  content: ['./app/templates/**/*.{html,js,ts,jsx,tsx,mdx}'],
  theme: {
    extend: {
      colors: {
        sky: {
          50: '#f0f9ff',
          100: '#e0f2fe',
          200: '#bae6fd',
          300: '#7dd3fc',
          400: '#38bdf8',
          500: '#0ea5e9',
          600: '#0284c7',
          700: '#0369a1',
          800: '#075985',
          900: '#0c4a6e',
        },
      },
    },
  },
  darkMode: ['selector'],
  plugins: [],
  /* use safelist with * pattern to include all classes for autocomplete.
   * note this may result in conflicts when rendering the frontend, so using
   * task watch-css or referencing tailwind.full.min.css is recommended when
   * working in development mode on frontend intensive tasks.
   */
  // safelist: [
  //   {
  //     pattern: /.*/,
  //   },
  // ],
});
