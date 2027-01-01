// Civic Ledger look for store and launch art: the app's own fonts (Source Serif 4, Public Sans, IBM Plex Mono, all
// SIL OFL, in store/fonts) and colours (site/tokens.css: limestone, Gulf ink, terracotta, marsh teal).
const fs = require('fs'), path = require('path');
const F = path.join(__dirname, 'fonts');
const face = (fam, file, w) =>
  `@font-face{font-family:${fam};font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(F, file)).toString('base64')}) format('woff2')}`;
const fonts = [
  face('Serif', 'source-serif-4-latin-600.woff2', 600), face('Serif', 'source-serif-4-latin-700.woff2', 700),
  face('Sans', 'public-sans-latin-500.woff2', 500), face('Sans', 'public-sans-latin-600.woff2', 600),
  face('Mono', 'ibm-plex-mono-latin-500.woff2', 500), face('Mono', 'ibm-plex-mono-latin-600.woff2', 600),
].join('');
const C = {
  bg: '#F5F2EB', paper: '#FCFBF7', sunken: '#ECE7DC', ink: '#112236', muted: '#52606F', line: '#DAD4C6',
  terra: '#BE4334', terraInk: '#A63528', teal: '#27675C', tealBright: '#38C6B4', blue: '#24527A', amber: '#D99126',
  night: '#0B1118', nightSurface: '#111A25', nightInk: '#EAF0F7', nightMuted: '#93A4B8', salmon: '#F07B6E',
};
const b64 = f => fs.readFileSync(f).toString('base64');
const png = f => `data:image/png;base64,${b64(f)}`;
// The app icon's two-bar rule (terracotta + teal), drawn at width w.
const rule = (w, dark) => `<div style="display:flex;gap:${w * 0.06}px;width:${w}px"><i style="flex:3.6;height:${w * 0.1}px;border-radius:99px;background:${dark ? C.salmon : C.terra}"></i><i style="flex:1.1;height:${w * 0.1}px;border-radius:99px;background:${C.tealBright}"></i></div>`;
module.exports = { fonts, C, png, rule };
