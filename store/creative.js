// Store and launch art in the Civic Ledger look (store/brand.js).
// Usage (repo root): node store/creative.js <out dir> <shots dir>
//   <shots dir> holds raw iPhone screenshots named like the workflow's (home.png, tab_search.png, taxbill.png, beaches.png).
// Writes:
//   app-icon-1024.png       App Store icon (the app's own AppIcon, flattened, no alpha)
//   play-icon-512.png       Google Play icon (512 x 512, full square; Play rounds the corners)
//   feature-graphic.png     Google Play feature graphic (1024 x 500)
//   share-1200x630.png      launch post / link preview size (Facebook, LinkedIn, X)
//   share-1080x1080.png     square feed post (Instagram, Facebook)
//   share-1080x1920.png     story (Instagram, Facebook)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const { fonts, C, png, rule } = require('./brand.js');
const OUT = process.argv[2], SHOTS = process.argv[3];
const ICON = path.join(__dirname, '..', 'ios/BayCountyMe/Resources/Assets.xcassets/AppIcon.appiconset/icon-1024.png');
const shot = n => png(path.join(SHOTS, n + '.png'));
// A phone: ink bezel around one raw screenshot, sized by its width.
const phone = (n, w, style = '') =>
  `<div style="position:absolute;width:${w}px;border-radius:${w * 0.13}px;background:${C.ink};padding:${w * 0.028}px;box-shadow:0 ${w * 0.06}px ${w * 0.16}px rgba(5,10,18,.35);${style}">
     <img src="${shot(n)}" style="display:block;width:100%;border-radius:${w * 0.105}px"></div>`;
const page = (W, H, bg, body) => `<html><head><style>${fonts}
  *{margin:0;box-sizing:border-box}body{width:${W}px;height:${H}px;overflow:hidden;position:relative;background:${bg}}
  .eb{font:600 1em Mono;letter-spacing:.14em;text-transform:uppercase}
  .h{font-family:Serif;font-weight:700;letter-spacing:-.018em;line-height:1.04}
  .h em{font-style:normal}
  .s{font-family:Sans;font-weight:500;line-height:1.35}
</style></head><body>${body}</body></html>`;
const ink = `radial-gradient(120% 120% at 0% 0%, #1A3150 0%, ${C.ink} 55%, #0C1828 100%)`;
const icon = (size, style) => `<img src="${png(ICON)}" style="position:absolute;width:${size}px;border-radius:${size * 0.225}px;box-shadow:0 ${size * 0.08}px ${size * 0.2}px rgba(0,0,0,.35);${style}">`;
const jobs = [
  // Icons: re-render the app's own icon so the files are flat RGB (stores refuse alpha).
  ['app-icon-1024.png', 1024, 1024, () => `<img src="${png(ICON)}" style="width:1024px;display:block">`, C.ink],
  ['play-icon-512.png', 512, 512, () => `<img src="${png(ICON)}" style="width:512px;display:block">`, C.ink],
  // Play feature graphic: words on the left, the home screen rising from the bottom right. Play may lay its own
  // install button over the lower middle, so nothing important sits there.
  ['feature-graphic.png', 1024, 500, () => `
    ${icon(96, 'left:72px;top:92px')}
    <div style="position:absolute;left:72px;top:218px;color:${C.paper}">
      <div class="h" style="font-size:62px">Civic Ledger</div>
      <div class="s" style="font-size:25px;margin-top:14px;color:#C9D4E1;width:520px">Bay County, Florida public records,<br>in plain English.</div>
      <div style="margin-top:28px">${rule(150, true)}</div></div>
    ${phone('home', 300, 'right:96px;top:46px;transform:rotate(4deg)')}`, ink],
  // Launch posts.
  ['share-1200x630.png', 1200, 630, () => `
    ${icon(84, 'left:80px;top:78px')}
    <div style="position:absolute;left:80px;top:196px;color:${C.paper};width:640px">
      <div class="eb" style="font-size:18px;color:${C.salmon}">Now on iPhone and Android</div>
      <div class="h" style="font-size:66px;margin-top:18px">Bay County,<br>in <em style="color:${C.salmon}">plain English</em></div>
      <div class="s" style="font-size:25px;margin-top:22px;color:#C9D4E1">Your tax bill, the beach flag, trash day, meetings and restaurant inspections. Free, no ads.</div>
      <div class="eb" style="font-size:16px;margin-top:30px;color:#93A4B8">Search “Civic Ledger” in your app store</div></div>
    ${phone('taxbill', 250, 'right:250px;top:120px;transform:rotate(-5deg)')}
    ${phone('home', 270, 'right:56px;top:64px;transform:rotate(4deg)')}`, ink],
  ['share-1080x1080.png', 1080, 1080, () => `
    <div style="position:absolute;left:0;right:0;top:92px;text-align:center;color:${C.ink}">
      <div class="eb" style="font-size:22px;color:${C.terraInk}">Now on iPhone and Android</div>
      <div class="h" style="font-size:84px;margin-top:22px">Bay County, in<br><em style="color:${C.terra}">plain English</em></div></div>
    ${phone('tab_search', 320, 'left:150px;top:440px;transform:rotate(-5deg)')}
    ${phone('home', 360, 'left:360px;top:372px;z-index:2')}
    ${phone('beaches', 320, 'left:610px;top:440px;transform:rotate(5deg)')}
    <div style="position:absolute;left:0;right:0;bottom:0;height:150px;background:${C.ink};display:flex;align-items:center;justify-content:center;gap:26px;z-index:3">
      <img src="${png(ICON)}" style="width:78px;border-radius:18px">
      <div><div class="h" style="font-size:40px;color:${C.paper}">Civic Ledger</div>
      <div class="s" style="font-size:22px;color:#C9D4E1">Free on the App Store and Google Play</div></div></div>`, C.bg],
  ['share-1080x1920.png', 1080, 1920, () => `
    <div style="position:absolute;left:0;right:0;top:230px;text-align:center;color:${C.ink}">
      <div class="eb" style="font-size:26px;color:${C.terraInk}">Now on iPhone and Android</div>
      <div class="h" style="font-size:104px;margin-top:28px">Bay County,<br>in <em style="color:${C.terra}">plain English</em></div>
      <div class="s" style="font-size:36px;margin:30px auto 0;color:${C.muted};width:820px">Your tax bill, the beach flag, trash day, meetings and restaurant inspections.</div></div>
    ${phone('home', 560, 'left:260px;top:820px')}
    <div style="position:absolute;left:0;right:0;bottom:0;height:250px;background:${C.ink};display:flex;align-items:center;justify-content:center;gap:34px;z-index:3">
      <img src="${png(ICON)}" style="width:120px;border-radius:27px">
      <div><div class="h" style="font-size:58px;color:${C.paper}">Civic Ledger</div>
      <div class="s" style="font-size:30px;color:#C9D4E1">Free on the App Store and Google Play</div></div></div>`, C.bg],
];
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  for (const [name, W, H, body, bg] of jobs) {
    const p = await b.newPage({ viewport: { width: W, height: H } });
    await p.setContent(page(W, H, bg, body()), { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(OUT, name), omitBackground: false });
    await p.close();
    console.log(name);
  }
  await b.close();
})();
