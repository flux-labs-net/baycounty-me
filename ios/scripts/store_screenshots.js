// Frames raw app screenshots for the App Store and Google Play in the Civic Ledger look (store/brand.js): limestone
// page, mono eyebrow, serif headline with the accent words in terracotta, a short line, then the phone.
// Usage (repo root): node ios/scripts/store_screenshots.js spec.json
// spec: {out, w, h, crop_top?, shots:[{name, img, eyebrow, title, accent, sub, dark?}]}
//   1320x2868 = App Store 6.9" iPhone (raw shots from the iPhone Pro Max simulator)
//   1080x1920 = Google Play phone (raw shots from the Pixel emulator; crop_top trims its status bar if wanted)
// Captions for both stores live in ios/store/captions.json. Raw shots come from .github/workflows/store-screenshots.yml.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const { fonts, C, png, rule } = require('../../store/brand.js');
const spec = JSON.parse(fs.readFileSync(process.argv[2]));
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: spec.w, height: spec.h } });
  fs.mkdirSync(spec.out, { recursive: true });
  const W = spec.w, H = spec.h, u = W / 1320; // every size scales from the 1320-wide design
  for (const [i, s] of spec.shots.entries()) {
    const dark = !!s.dark;
    const bg = dark ? C.night : C.bg, ink = dark ? C.nightInk : C.ink, muted = dark ? C.nightMuted : C.muted;
    const accent = dark ? C.salmon : C.terra;
    const title = s.accent ? s.title.replace(s.accent, `<em>${s.accent}</em>`) : s.title;
    const html = `<html><head><style>${fonts}
      *{margin:0;box-sizing:border-box}
      body{width:${W}px;height:${H}px;overflow:hidden;background:${bg};color:${ink};position:relative;display:flex;flex-direction:column;align-items:center;padding:${120 * u}px ${96 * u}px ${92 * u}px}
      .eb{font:600 ${32 * u}px Mono;letter-spacing:.14em;text-transform:uppercase;color:${dark ? C.salmon : C.terraInk};display:flex;align-items:center;gap:${18 * u}px}
      .eb b{width:${54 * u}px;height:${3 * u}px;background:currentColor;opacity:.55}
      h1{margin-top:${38 * u}px;text-align:center;font:700 ${108 * u}px/1.04 Serif;letter-spacing:-.018em;text-wrap:balance;height:${2 * 1.04 * 108 * u}px;width:100%;display:flex;align-items:center;justify-content:center}
      h1 span{display:block;width:100%;text-wrap:balance}
      h1 em{font-style:normal;color:${accent}}
      p{margin-top:${30 * u}px;text-align:center;font:500 ${44 * u}px/1.34 Sans;color:${muted};max-width:${1080 * u}px;text-wrap:balance;height:${2 * 1.34 * 44 * u}px}
      .slot{flex:1;min-height:0;margin-top:${72 * u}px;display:flex;justify-content:center;width:100%}
      .phone{height:100%;border-radius:${92 * u}px;background:${C.ink};padding:${20 * u}px;box-shadow:0 ${36 * u}px ${90 * u}px rgba(17,34,54,${dark ? '.6' : '.22'}),0 0 0 ${2 * u}px rgba(255,255,255,${dark ? '.16' : '0'})}
      .scr{height:100%;border-radius:${74 * u}px;overflow:hidden;background:#fff}
      .scr img{display:block;height:calc(100% + ${s.crop_top ?? spec.crop_top ?? 0}px);width:auto;margin-top:-${s.crop_top ?? spec.crop_top ?? 0}px}
    </style></head><body>
      <div class="eb"><b></b>${s.eyebrow || 'Civic Ledger'}<b></b></div>
      <h1><span>${title}</span></h1><p>${s.sub}</p>
      <div class="slot"><div class="phone"><div class="scr"><img src="${png(s.img)}"></div></div></div>
    </body></html>`;
    await page.setContent(html, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    const name = String(i + 1).padStart(2, '0') + '-' + s.name + '.png';
    await page.screenshot({ path: path.join(spec.out, name) });
    console.log(name);
  }
  await browser.close();
})();
