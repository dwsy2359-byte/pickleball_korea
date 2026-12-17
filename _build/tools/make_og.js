// KakaoTalk / social preview images (1200x630), one per page type, in the site style (2026-12-17, design H1).
// Run from _build: node tools/make_og.js  (needs Playwright and network access to Google Fonts). Writes og/*.png; build.py copies them to assets/og/.
const { chromium } = require('playwright');
const path = require('path');
const OUT = path.join(__dirname, '..', 'og');
// titles are the h1 of each page type (| marks the line break)
const IMGS = {
  home: ['ko', '어디서 피클볼 치지?|전국 코트와 모임 지도', [110, 112]],
  openplay: ['ko', '피클볼 오픈플레이:|혼자 가도 게임 되는 코트', [1090, 518]],
  events: ['ko', '피클볼 대회 일정', [110, 518]],
  courts: ['ko', '전국 피클볼 코트 목록', [1090, 112]],
  clubs: ['ko', '전국 피클볼 클럽 목록', [1090, 518]],
  lessons: ['ko', '피클볼 레슨,|원데이 클래스 되는 곳', [110, 518]],
  en: ['en', 'Where to play|pickleball in Korea', [1090, 112]],
};
const page = (lang, title, ball) => `<!DOCTYPE html><html lang="${lang}"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@700&family=Noto+Sans+KR:wght@700&display=block" rel="stylesheet">
<style>
*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;overflow:hidden;background:#b5d334;font-family:"IBM Plex Sans KR","Noto Sans KR",sans-serif;position:relative}
svg{position:absolute;inset:0}
.card{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:840px;background:#f7f8f2;padding:44px 56px 46px;box-shadow:0 18px 40px rgba(20,33,61,.35)}
.brand{display:flex;align-items:center;gap:12px;font-size:30px;font-weight:700;color:#14213d}
.brand i{width:24px;height:24px;border-radius:50%;background:#e4f03c;box-shadow:0 0 0 3px #24478f}
h1{margin-top:26px;font-size:${lang === 'en' ? 70 : 64}px;line-height:1.2;letter-spacing:-.02em;color:#14213d;word-break:keep-all}
h1 span{display:block}
.bar{margin-top:30px;height:10px;width:120px;background:#24478f}
.url{position:absolute;right:56px;bottom:46px;font-size:24px;color:#24478f;font-weight:700}
</style></head><body>
<svg width="1200" height="630" viewBox="0 0 1200 630"><rect x="34" y="34" width="1132" height="562" fill="#2d56a8"/>
<rect x="430" y="34" width="340" height="562" fill="#3c69c2"/>
<g fill="none" stroke="#fff" stroke-width="6"><rect x="34" y="34" width="1132" height="562"/><path d="M430 34v562M770 34v562M34 315h396M770 315h396"/></g>
<path d="M600 20v590" stroke="#eef2f7" stroke-width="10"/><circle cx="${ball[0]}" cy="${ball[1]}" r="26" fill="#e4f03c" stroke="#14213d" stroke-width="3"/></svg>
<div class="card"><div class="brand"><i></i>pickle_lab</div><h1>${title.split('|').map(s => `<span>${s}</span>`).join('')}</h1><div class="bar"></div><div class="url">playpickleballkorea.com</div></div>
</body></html>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  for (const [name, [lang, title, ball]] of Object.entries(IMGS)) {
    await p.setContent(page(lang, title, ball), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(OUT, name + '.png') });
    console.log('og/' + name + '.png');
  }
  await b.close();
})();
