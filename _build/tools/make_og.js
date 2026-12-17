// KakaoTalk / social preview images (1200x630), one per page type. Design B (owner 2026-12-17): light background and grey map
// with a lime strip at the bottom, lime number box (owner's pick), a map of Korea with the real place positions as dots (this page's places big and coloured), two text lines and a big number.
// Numbers and dots come from og_stats.json, which build.py writes on every build: after the data changes, run
//   python3 build.py && node tools/make_og.js && python3 build.py
// from _build (needs Playwright and network access to Google Fonts). Writes og/*.png; build.py copies them to assets/og/.
// Keep the important parts in the middle: the picture can be cropped at the sides.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const S = JSON.parse(fs.readFileSync(path.join(ROOT, 'og_stats.json'), 'utf8'));
const GEO = JSON.parse(fs.readFileSync(path.join(ROOT, 'geo', 'prov_s.json'), 'utf8'));
const OUT = path.join(ROOT, 'og');
const C = { navy: '#24478f', ink: '#14213d', lime: '#b5d334', ball: '#e4f03c', ev: '#7b3fb5', club: '#e0662f', pub: '#1f9e74', teal: '#0f7c8c' };
const KCOL = { court: C.navy, public: C.pub, club: C.club, event: C.ev };
const ICON = {
  pin: '<path d="M12 22s7-6.4 7-12a7 7 0 0 0-14 0c0 5.6 7 12 7 12Z"/><circle cx="12" cy="10" r="2.6"/>',
  people: '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.4"/><path d="M3.5 19c.6-3.2 2.8-5 5.5-5s4.9 1.8 5.5 5M15 14.3c2.6-.4 4.8 1.2 5.5 4.2"/>',
  trophy: '<path d="M8 4h8v5a4 4 0 0 1-8 0V4Z"/><path d="M8 6H5.5a2.5 2.5 0 0 0 2.6 4M16 6h2.5a2.5 2.5 0 0 1-2.6 4M12 13v4M8.5 20.5h7M9.5 17h5v3.5h-5z"/>',
  paddle: '<path d="M15.6 3.4a5.2 5.2 0 0 1 0 7.4l-3.3 3.3a5.2 5.2 0 0 1-7.4-7.4l3.3-3.3a5.2 5.2 0 0 1 7.4 0Z"/><path d="m8.3 15.7-4.6 4.6"/><circle cx="19" cy="18.5" r="2"/>',
  flag: '<path d="M5 21V4"/><path d="M5 4h12l-2.5 4.5L17 13H5"/>',
  cap: '<path d="M2 9.5 12 5l10 4.5-10 4.5Z"/><path d="M6.5 11.6V16c3 2.2 8 2.2 11 0v-4.4M22 9.5V15"/>',
};
// dots: [lat, lng, kind, open play, lesson, guest club]
const KO = ['전국 피클볼 지도', 'Play Pickleball Korea'];
const IMGS = {
  home: { t: KO, label: '코트와 클럽', n: S.home, u: '곳', icon: 'pin', col: C.navy, hi: d => d[2] !== 'event', kind: true },
  openplay: { t: KO, label: '오픈플레이', n: S.openplay, u: '곳', icon: 'people', col: C.lime, hi: d => d[3] },
  events: { t: KO, label: '다가오는 대회', n: S.events, u: '개', icon: 'trophy', col: C.ev, hi: d => d[2] === 'event' },
  courts: { t: KO, label: '피클볼 코트', n: S.courts, u: '곳', icon: 'paddle', col: C.pub, hi: d => d[2] === 'court' || d[2] === 'public', kind: true },
  clubs: { t: KO, label: '클럽', n: S.clubs, u: '곳', icon: 'flag', col: C.club, hi: d => d[2] === 'club' },
  lessons: { t: KO, label: '레슨, 클래스', n: S.lessons, u: '곳', icon: 'cap', col: C.teal, hi: d => d[4] },
  en: { t: ['Pickleball map of Korea', 'Play Pickleball Korea'], label: 'Courts and clubs', n: S.en, u: 'places', icon: 'pin', col: C.navy, lang: 'en',
        hi: d => d[2] === 'court' || d[2] === 'public' || (d[2] === 'club' && d[5]), kind: true },
};
const svg = (name, size, color, sw = 2.3) => `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="${color}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round">${ICON[name]}</svg>`;
const x = g => 880 + (g - 127.7) * 86, y = a => 318 - (a - 35.9) * 106;
const land = GEO.features.map(f => (f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates)
  .map(poly => poly.map(r => 'M' + r.map(([g, a]) => x(g).toFixed(1) + ' ' + y(a).toFixed(1)).join('L') + 'Z').join('')).join('')).join('');

function page(p) {
  const dots = S.dots.map(d => [x(d[1]), y(d[0]), d]).filter(([, Y]) => Y > 10 && Y < 620);
  const lo = dots.filter(([, , d]) => !p.hi(d)).map(([X, Y]) => `<circle cx="${X}" cy="${Y}" r="7" fill="#c3cad8"/>`).join('');
  const hi = dots.filter(([, , d]) => p.hi(d)).map(([X, Y, d]) => `<circle cx="${X}" cy="${Y}" r="${p.kind ? 10 : 16}" fill="${p.kind ? KCOL[d[2]] : p.col}" stroke="${p.col === C.lime ? C.ink : '#fff'}" stroke-width="3"/>`).join('');
  const nf = p.n < 100 ? 210 : 180, en = p.lang === 'en';
  return `<!DOCTYPE html><html lang="${p.lang || 'ko'}"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@700&family=Noto+Sans+KR:wght@700;900&display=block" rel="stylesheet">
<style>*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;overflow:hidden;position:relative;background:#f7f8f2;color:${C.ink};font-family:"IBM Plex Sans KR","Noto Sans KR",sans-serif;word-break:keep-all}
.t{position:absolute;left:130px;top:50%;transform:translateY(-50%)}
.l1{font-size:${en ? 50 : 68}px;line-height:1.1;white-space:nowrap}.l2{font-size:42px;line-height:1.2;color:${C.navy};margin-top:6px;white-space:nowrap}
.card{display:inline-flex;flex-direction:column;margin-top:30px;background:${C.lime};color:${C.ink};padding:20px 34px 14px 30px}
.lb{display:flex;align-items:center;gap:12px;font-size:42px;font-weight:700;line-height:1.2}
.n{font-family:"Noto Sans KR",sans-serif;font-weight:900;letter-spacing:-.04em;font-size:${nf}px;line-height:.95;color:${C.ink}}
.n small{font-size:${en ? 54 : 76}px;letter-spacing:0;margin-left:${en ? 16 : 6}px}
.band{position:absolute;left:0;right:0;bottom:0;height:16px;background:${C.lime}}</style></head><body>
<svg width="1200" height="630" style="position:absolute;inset:0"><path d="${land}" fill="#e6eadf" stroke="#d3d9cb" stroke-width="1.5"/>${lo}${hi}</svg>
<div class="t"><div class="l1">${p.t[0]}</div><div class="l2">${p.t[1]}</div>
<div class="card"><div class="lb">${svg(p.icon, 46, C.ink)}${p.label}</div><div class="n">${p.n}<small>${p.u}</small></div></div></div>
<div class="band"></div></body></html>`;
}

(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  for (const [name, p] of Object.entries(IMGS)) {
    await pg.setContent(page(p), { waitUntil: 'networkidle' });
    await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: path.join(OUT, name + '.png') });
    console.log('og/' + name + '.png', p.n);
  }
  await b.close();
})();
