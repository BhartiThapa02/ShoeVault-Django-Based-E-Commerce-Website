/** The whole colour palette of the shop. Change a colour here, then run: npm run build */
module.exports = {
  content: ['./shop/templates/shop/**/*.html', './shop/static/js/*.js'],
  theme: {
    colors: {
      transparent: 'transparent',
      current: 'currentColor',
      white: '#ffffff',
      black: '#000000',
      mist: '#f2f2f2',
      line: '#d6d6d6',
      stone: '#595959',
      orange: '#ff9500',
      red: '#b3150c',
    },
    fontFamily: { sans: ['Archivo', 'Helvetica Neue', 'Arial', 'sans-serif'] },
    extend: { maxWidth: { page: '88rem' } },
  },
};
