"""Build the bilingual pickleball site into ../site.
SITE_URL: set your domain (e.g. https://pickle-lab.kr) to add canonical, hreflang and sitemap.xml."""
import json, os, re, shutil, html
from en_data import EN, EN_REGION, REVIEW_KO, REVIEW_EN, CLUB_EN, CLUB_PROG_EN, EXTRA_EN

SITE_URL = 'https://playpickleballkorea.com'   # <- 도메인을 사면 여기를 바꾸세요 (끝에 / 없이)
UPDATED_KO = '2026년 12월 9일'
UPDATED_EN = 'December 9, 2026'
ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = ROOT
OUT = os.path.dirname(ROOT)

L = json.load(open(os.path.join(BASE, 'data.json')))
PLACES = [d for d in L if d['kind'] != 'club']
assert set(d['id'] for d in PLACES) == set(EN), set(d['id'] for d in PLACES) ^ set(EN)
EXTRA = ('foreign', 'surface', 'space')
for d in L:  # every visitor/surface/space note needs its English line
    ks = {k for k in EXTRA if d.get(k)}
    assert ks == set(EXTRA_EN.get(d['id'], {})), (d['id'], ks)
GUEST_CLUBS = [d for d in L if d['kind'] == 'club' and d.get('guest')]
assert {d['id'] for d in GUEST_CLUBS} == set(CLUB_PROG_EN) and set(CLUB_PROG_EN) <= set(CLUB_EN), {d['id'] for d in GUEST_CLUBS} ^ set(CLUB_PROG_EN)
assert all(d['region'] in EN_REGION for d in GUEST_CLUBS)
e = html.escape

def split_price(p):
    if '1인:' in p and '/ 코트:' in p:
        a, b = p.split('/ 코트:', 1)
        return a.replace('1인:', '').strip(), b.strip()
    return '', p.strip()

def naver(d):
    return d.get('naver') or 'https://map.naver.com/p/search/' + __import__('urllib.parse').parse.quote(re.sub(r'\(.*?\)', '', d['name']).strip())

def gmap(d):
    # clubs: main venue pin. courts: road address only (drops floor, building and notes)
    if d['kind'] == 'club':
        q = f"{d['lat']},{d['lng']}"
    else:
        m = re.match(r'^(.*?(?:로|길)\s\d+(?:-\d+)?)', d['addr'])
        q = m.group(1) if m else re.sub(r'\s*\(.*?\)', '', d['addr']).strip()
    return 'https://www.google.com/maps/search/?api=1&query=' + __import__('urllib.parse').parse.quote(q)

def wfile(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    assert '·' not in text, rel
    open(p, 'w').write(text)

PAGES = []  # (rel path, alt rel path) for sitemap

KO_NAV = [('', '지도'), ('courts/', '코트 목록'), ('guide/solo.html', '혼자 치는 법'), ('guide/paddle.html', '패들 대여')]
EN_NAV = [('en/', 'Map'), ('en/courts/', 'Courts'), ('en/guide/visitors.html', 'Visitor guide')]

def rel(depth, target):
    return '../' * depth + target if target else ('../' * depth or './')

VIS = {'ko': '누적 방문자 <b></b>명', 'en': '<b></b> visitors so far'}
IG_URL = 'https://www.instagram.com/pickle.lab.korea/'
IG = '<a href="' + IG_URL + '" rel="noopener">@pickle.lab.korea</a>'
# FOOT holds HTML (the Instagram link), so it is inserted without escaping
FOOT = {'ko': '정보 기준일 ' + UPDATED_KO + '. 요금과 운영 시간은 바뀔 수 있어요. 방문 전에 예약 페이지를 꼭 확인하세요. 빠진 곳이나 바뀐 정보는 인스타그램 ' + IG + '로 알려 주세요.',
        'en': 'Information as of ' + UPDATED_EN + '. Prices and hours change often, so check the booking page before you go. Spotted a missing court or a change? Tell us on Instagram ' + IG + '.'}

def topbar(lang, depth, path, alt):
    nav = KO_NAV if lang == 'ko' else EN_NAV
    links = ''.join(f'<a href="{rel(depth, t)}"{" aria-current=page" if t == path else ""}>{e(n)}</a>' for t, n in nav)
    other = '<a class="lang" href="%s" hreflang="%s">%s</a>' % (rel(depth, alt), 'en' if lang == 'ko' else 'ko', 'English' if lang == 'ko' else '한국어')
    return f'<header class="bar"><a class="brand" href="{rel(depth, nav[0][0])}">pickle_lab</a><nav>{links}{other}</nav></header>'

def head_links(lang, path, alt, pair=True):
    h = ''
    if SITE_URL:
        h += f'<link rel="canonical" href="{SITE_URL}/{path}">'
        ko_p, en_p = (path, alt) if lang == 'ko' else (alt, path)
        if pair: h += f'<link rel="alternate" hreflang="ko" href="{SITE_URL}/{ko_p}"><link rel="alternate" hreflang="en" href="{SITE_URL}/{en_p}">'
        h += f'<meta property="og:url" content="{SITE_URL}/{path}">'
    return h

def shell(lang, depth, path, alt, title, desc, body, jsonld=None, pair=True):
    head_extra = head_links(lang, path, alt, pair)
    if jsonld:
        head_extra += '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + '</script>'
    foot = FOOT[lang]
    PAGES.append((path, alt))
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="google-site-verification" content="FRLkRJIcq67wMaHWDtt4MD71DZ3Ggm_lXDJ4Hkw3MSA" />
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website">
{head_extra}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@500;700&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel(depth, 'assets/site.css')}">
<script data-goatcounter="https://picklelab.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<!-- AdSense: 승인 받은 뒤 애드센스 head 코드를 여기에 넣으세요 -->
</head>
<body>
{topbar(lang, depth, path, alt)}
<main class="page">
{body}
<!-- AD SLOT: 광고 단위 코드를 여기에 -->
</main>
<footer class="foot"><p>{foot}</p></footer>
</body>
</html>'''

# ---------- court pages ----------
def facts_ko(d):
    solo, court = split_price(d['price'])
    rows = [('지역', d['region'] + ' ' + d['gu']), ('주소', d['addr']), ('실내/실외', d['inout']), ('코트', d['courts']),
            ('바닥', d.get('surface') or '확인 필요'), ('층고, 여유 공간', d.get('space') or '확인 필요')]
    if solo: rows.append(('1인 요금', solo))
    rows.append(('코트 대관' if d['kind'] == 'court' else '이용료', court))
    rows += [('패들', d['paddle'] + (' (' + d['paddle_note'] + ')' if d.get('paddle_note') else '')), ('운영', d.get('program') or ''), ('예약, 참여', d['join'])]
    if d.get('parking'): rows.append(('주차', d['parking']))
    rows.append(('외국인 예약 참고', d.get('foreign') or '확인 필요'))
    return rows

def facts_en(d):
    n, area, addr, io, courts, solo, court, paddle, prog, join = EN[d['id']]
    x = EXTRA_EN.get(d['id'], {})
    rows = [('Area', area), ('Address', addr), ('Indoor / outdoor', io), ('Courts', courts),
            ('Surface', x.get('surface') or 'Not confirmed'), ('Ceiling and space', x.get('space') or 'Not confirmed')]
    if d['kind'] == 'court': rows.append(('Solo (per person)', solo))
    rows += [('Court rental' if d['kind'] == 'court' else 'Fee', court), ('Paddles', paddle), ('Program', prog), ('How to book', join),
             ('Booking as a visitor', x.get('foreign') or 'Not confirmed')]
    return rows

def table(rows):
    def cell(v):
        cls = ' class="unk"' if ('확인 필요' in v or 'not confirmed' in v.lower()) else ''
        return f'<td{cls}>{e(v)}</td>'
    return '<table class="facts">' + ''.join(f'<tr><th scope="row">{e(k)}</th>{cell(v)}</tr>' for k, v in rows if v) + '</table>'

def review(lang, i):
    R = (REVIEW_KO if lang == 'ko' else REVIEW_EN).get(i)
    if not R: return ''
    h = '내 후기' if lang == 'ko' else "Our review"
    note = 'pickle_lab이 직접 다녀와서 쓴 개인 후기예요.' if lang == 'ko' else 'Personal review from a visit by pickle_lab.'
    return f'<section class="review"><h2>{h} <span class="stars">{R[0]}</span></h2><ul>' + ''.join(f'<li>{e(x)}</li>' for x in R[1]) + f'</ul><p class="small">{note}</p></section>'

def nearby(lang, d, depth_prefix):
    same = [x for x in PLACES if x['region'] == d['region'] and x['id'] != d['id']][:6]
    if not same: return ''
    h = '같은 지역 다른 코트' if lang == 'ko' else 'Other courts nearby'
    name = (lambda x: x['name']) if lang == 'ko' else (lambda x: EN[x['id']][0])
    return f'<section><h2>{h}</h2><ul class="cards">' + ''.join(f'<li><a href="{x["id"]}.html">{e(name(x))}</a></li>' for x in same) + '</ul></section>'

def jsonld(d, lang):
    n = d['name'] if lang == 'ko' else EN[d['id']][0]
    addr = d['addr'] if lang == 'ko' else EN[d['id']][2]
    j = {"@context": "https://schema.org", "@type": "SportsActivityLocation", "name": n, "address": addr,
         "geo": {"@type": "GeoCoordinates", "latitude": d['lat'], "longitude": d['lng']}, "hasMap": gmap(d), "sport": "Pickleball"}
    if SITE_URL: j['url'] = f"{SITE_URL}/{'' if lang == 'ko' else 'en/'}courts/{d['id']}.html"
    return j

for d in PLACES:
    i = d['id']
    warn_ko = '<p class="warn">이 곳은 상세 주소나 일부 정보가 아직 확인되지 않았어요. 지도 핀은 동네 기준 대략 위치예요.</p>' if d.get('approx') else ''
    warn_en = '<p class="warn">Some details for this place are not confirmed yet. The map pin shows the neighborhood only.</p>' if d.get('approx') else ''
    kind_ko = '피클볼장' if d['kind'] == 'court' else '공공 코트'
    body = f'''<p class="crumb"><a href="../">지도</a> / <a href="./">코트 목록</a> / {e(d['region'])}</p>
<h1>{e(d['name'])}</h1>
<p class="lede">{e(d['region'] + ' ' + d['gu'])} | {kind_ko} | {e(d['inout'])}</p>
{warn_ko}
{table(facts_ko(d))}
<p class="btns"><a class="btn" href="{naver(d)}" target="_blank" rel="noopener">네이버 지도에서 보기</a><a class="btn" href="{gmap(d)}" target="_blank" rel="noopener">구글 지도에서 보기</a><a class="btn ghost" href="../">전국 지도로 돌아가기</a></p>
{review('ko', i)}
{nearby('ko', d, '')}
<p class="small">출처: {e(', '.join(d['src']))}</p>'''
    solo, court = split_price(d['price'])
    desc = f"{d['name']} {('1인 ' + solo + ', ') if solo else ''}코트 {court}. 패들 {d['paddle']}, 예약 방법까지 정리했어요."[:150]
    wfile(f'courts/{i}.html', shell('ko', 1, f'courts/{i}.html', f'en/courts/{i}.html', f"{re.sub(r'\s*\(.*?\)', '', d['name'])} 요금, 패들 대여, 예약 방법 | 피클볼 지도", desc, body, jsonld(d, 'ko')))

    n = EN[i]
    body = f'''<p class="crumb"><a href="../">Map</a> / <a href="./">Courts</a> / {e(EN_REGION[d['region']])}</p>
<h1>{e(n[0])}</h1>
<p class="lede">{e(n[1])} | {'Private court' if d['kind'] == 'court' else 'Public court'} | {e(n[3])}</p>
<p class="ko-name">Korean name: <span lang="ko">{e(d['name'])}</span> (show this to a taxi driver or search it in Naver Map)</p>
{warn_en}
{table(facts_en(d))}
<p class="btns"><a class="btn" href="{gmap(d)}" target="_blank" rel="noopener">Open in Google Maps</a><a class="btn" href="{naver(d)}" target="_blank" rel="noopener">Open in Naver Map</a><a class="btn ghost" href="../">Back to the map</a></p>
{review('en', i)}
{nearby('en', d, '')}
<p class="small">Sources (Korean): {e(', '.join(d['src']))}</p>'''
    desc = f"{n[0]}: {n[5] + '. ' if d['kind'] == 'court' and n[5] else ''}Court {n[6]}. Paddles: {n[7]}. How to book, in English."[:155]
    wfile(f'en/courts/{i}.html', shell('en', 2, f'en/courts/{i}.html', f'courts/{i}.html', f"{n[0]}: pickleball prices, paddle rental, booking | Pickleball in Korea", desc, body, jsonld(d, 'en')))

# ---------- court list pages ----------
order = ['서울', '경기', '인천', '전북']
def court_list(lang):
    out = []
    for r in order:
        items = [x for x in PLACES if x['region'] == r]
        if not items: continue
        h = r if lang == 'ko' else EN_REGION[r]
        lis = []
        for x in items:
            if lang == 'ko':
                solo, court = split_price(x['price'])
                sub = (('1인 ' + solo) if solo and '확인 필요' not in solo and '없음' not in solo else court)
                tag = '공공' if x['kind'] == 'public' else ''
                lis.append(f'<li><a href="{x["id"]}.html"><b>{e(x["name"])}</b>{" <span class=pill>공공</span>" if tag else ""}<span>{e(x["gu"])} | {e(x["inout"])} | 패들 {e(x["paddle"])}</span><span>{e(sub)}</span></a></li>')
            else:
                n = EN[x['id']]
                sub = n[5] if x['kind'] == 'court' and n[5] not in ('Not confirmed',) and not n[5].startswith('No ') else n[6]
                lis.append(f'<li><a href="{x["id"]}.html"><b>{e(n[0])}</b>{" <span class=pill>Public</span>" if x["kind"] == "public" else ""}<span>{e(n[1])} | {e(n[3])} | Paddles: {e(n[7])}</span><span>{e(sub)}</span></a></li>')
        out.append(f'<section><h2>{e(h)} ({len(items)})</h2><ul class="list">' + ''.join(lis) + '</ul></section>')
    return ''.join(out)

wfile('courts/index.html', shell('ko', 1, 'courts/', 'en/courts/', '전국 피클볼 코트 목록: 요금, 패들 대여, 예약 방법 | 피클볼 지도',
      f'서울, 경기, 인천, 전주의 피클볼 코트 {len(PLACES)}곳. 1인 오픈플레이 요금, 코트 대관료, 패들 대여 여부를 코트별로 정리했어요.',
      f'<p class="crumb"><a href="../">지도</a> / 코트 목록</p><h1>전국 피클볼 코트 목록</h1><p class="lede">피클볼장과 공공 코트 {len(PLACES)}곳이에요. 이름을 누르면 요금, 패들, 예약 방법이 나와요.</p>' + court_list('ko')))
wfile('en/courts/index.html', shell('en', 2, 'en/courts/', 'courts/', 'Pickleball courts in Seoul and Korea: prices, paddle rental, booking',
      f'{len(PLACES)} pickleball courts in Seoul, Gyeonggi, Incheon and Jeonju with drop-in open play prices, court rental fees and paddle rental, in English.',
      f'<p class="crumb"><a href="../">Map</a> / Courts</p><h1>Pickleball courts in Korea</h1><p class="lede">{len(PLACES)} private and public courts. Tap a name for prices, paddle rental and how to book. Also see <a href="../guide/seoul.html">Seoul by neighborhood</a> and <a href="../guide/outside-seoul.html">courts and clubs outside Seoul</a>.</p>' + court_list('en')))

# ---------- guides ----------
def solo_items(lang):
    ids = ['plab_morerally', 'picklezone', 'spomotive', 'happickle', 'picklehere', 'picklist']
    out = []
    for i in ids:
        d = next(x for x in PLACES if x['id'] == i)
        if lang == 'ko':
            solo, _ = split_price(d['price'])
            out.append(f'<li><a href="../courts/{i}.html"><b>{e(d["name"])}</b></a><span>{e(d["region"] + " " + d["gu"])} | {e(solo)}</span><span>예약: {e(d["join"])}</span></li>')
        else:
            n = EN[i]
            out.append(f'<li><a href="../courts/{i}.html"><b>{e(n[0])}</b></a><span>{e(n[1])} | {e(n[5])}</span><span>Book: {e(n[9])}</span></li>')
    return '<ul class="list plain">' + ''.join(out) + '</ul>'

def paddle_items(lang, code):
    out = []
    for d in PLACES:
        if d['paddle'] != code: continue
        if lang == 'ko':
            out.append(f'<li><a href="../courts/{d["id"]}.html"><b>{e(d["name"])}</b></a><span>{e(d["region"] + " " + d["gu"])} | {e(d.get("paddle_note") or "")}</span></li>')
        else:
            n = EN[d['id']]
            out.append(f'<li><a href="../courts/{d["id"]}.html"><b>{e(n[0])}</b></a><span>{e(n[1])} | {e(n[7])}</span></li>')
    return '<ul class="list plain">' + ''.join(out) + '</ul>'

clubs_free = [d for d in L if d['kind'] == 'club' and d['paddle'] == '무료대여']

body = f'''<p class="crumb"><a href="../">지도</a> / 혼자 치는 법</p>
<h1>혼자서 피클볼 치는 법: 오픈플레이 되는 코트</h1>
<p class="lede">같이 칠 사람이 없어도 괜찮아요. 오픈플레이는 1인 요금만 내고 신청하면 코트에서 레벨 맞춰 게임을 붙여 주는 방식이에요.</p>
<h2>오픈플레이 되는 코트</h2>
{solo_items('ko')}
<h2>처음 갈 때 알아두면 좋은 것</h2>
<ul>
<li>피클볼은 복식이 기본이라 처음 보는 사람과 섞여 치는 게 자연스러워요.</li>
<li>실내 코트는 실내화를 따로 챙겨 오라는 곳이 많아요.</li>
<li>패들이 없으면 <a href="paddle.html">패들 대여 되는 곳</a>을 먼저 보세요.</li>
<li>당일 취소는 환불이 안 되는 곳이 많아요. 예약 페이지의 취소 규정을 확인하세요.</li>
<li>4명이 모이면 코트를 통째로 빌리는 게 더 쌀 때도 있어요. <a href="../courts/">코트 목록</a>에서 대관료를 비교해 보세요.</li>
</ul>'''
wfile('guide/solo.html', shell('ko', 1, 'guide/solo.html', 'en/guide/visitors.html', '혼자 피클볼 치는 법: 오픈플레이 되는 코트와 요금 | 피클볼 지도',
      '같이 칠 사람이 없을 때 1인 요금만 내고 게임에 들어가는 오픈플레이. 서울, 경기, 인천에서 오픈플레이 되는 코트와 요금, 예약 방법을 정리했어요.', body))

body = f'''<p class="crumb"><a href="../">지도</a> / 패들 대여</p>
<h1>패들 없이 피클볼 치기: 패들 대여 되는 곳</h1>
<p class="lede">패들부터 사기엔 부담스럽죠. 몇 번 빌려서 쳐 보고 사도 늦지 않아요. 시설 안내나 예약 화면에 대여가 적혀 있는 곳만 모았어요.</p>
<h2>패들 무료 대여 코트</h2>
{paddle_items('ko', '무료대여')}
<h2>패들 빌려주는 동호회</h2>
<ul class="list plain">{''.join(f'<li><b>{e(c["name"])}</b><span>{e(c["region"] + " " + c["gu"])} | {e(c.get("paddle_note") or "")}</span></li>' for c in clubs_free)}</ul>
<h2>돈 내고 빌리는 곳</h2>
{paddle_items('ko', '유료대여')}{paddle_items('ko', '대여가능')}
<h2>패들 살 때 알아두면 좋은 것</h2>
<ul>
<li>처음엔 대여로 여러 개 쳐 보고, 손에 맞는 무게와 손잡이 굵기를 정한 뒤 사는 게 좋아요.</li>
<li>공은 실내용과 실외용이 따로 있어요. 가는 코트에 맞춰 챙기세요.</li>
<li>파주 산내체육관, 구민체육센터 강좌처럼 패들을 꼭 챙겨 가야 하는 곳도 있어요.</li>
</ul>
<section class="aff" hidden>
<p class="disclosure">이 글에는 쿠팡 파트너스 링크가 있으며, 이를 통해 일정액의 수수료를 제공받습니다.</p>
<!-- 쿠팡 파트너스 상품 링크를 여기에 넣고, 위 section의 hidden을 지우세요 -->
</section>'''
wfile('guide/paddle.html', shell('ko', 1, 'guide/paddle.html', 'en/guide/visitors.html', '패들 없이 피클볼 치기: 패들 무료 대여 코트 | 피클볼 지도',
      '피클볼 패들을 무료나 유료로 빌려주는 코트와 동호회를 모았어요. 서울, 경기, 인천, 전주. 처음 패들 살 때 팁까지.', body))

body = f'''<p class="crumb"><a href="../">Map</a> / Visitor guide</p>
<h1>Playing pickleball in Korea as a visitor</h1>
<p class="lede">Visiting Seoul and want to play? You don't need a partner or your own paddle. Here is where to drop in, where to rent a paddle, and how booking works.</p>
<h2>Drop in alone: open play courts</h2>
<p>Open play means you pay a per-person fee and the venue matches you into games by level. This is the easiest way in if you are traveling solo.</p>
{solo_items('en')}
<p>Looking for a court near your hotel? See <a href="seoul.html">Seoul by neighborhood</a>. Traveling beyond Seoul? See <a href="outside-seoul.html">Busan, Jeju, Incheon and other cities</a>.</p>
<h2>Handy locations for visitors</h2>
<ul>
<li><a href="../courts/plab_morerally.html">PLAB More Rally Hongdae</a> is in Hongdae, a popular area for visitors. You sign up alone and play in a rotation.</li>
<li><a href="../courts/picklehere.html">Pickle Here Yeongjong</a> is on Yeongjong Island, the same island as Incheon International Airport.</li>
<li><a href="../courts/gwangnaru.html">Gwangnaru Hangang Park</a> has 14 outdoor public courts by the Han River for a few dollars an hour, but you need to book in advance and bring your own gear.</li>
</ul>
<h2>No paddle? Rent one</h2>
<h3>Free paddle rental</h3>
{paddle_items('en', '무료대여')}
<h3>Paid rental</h3>
{paddle_items('en', '유료대여')}{paddle_items('en', '대여가능')}
<h2>How booking works</h2>
<ul>
<li>Most courts take bookings through Naver Booking, KakaoTalk or Korean apps such as Racketime and Baseline. These pages are usually in Korean.</li>
<li>Since June 2026, Naver lets foreign visitors verify their Naver account with a passport, which opens Naver Booking without a Korean phone number. Some venues may still ask for a Korean number. Each court page has a "Booking as a visitor" line with what we know.</li>
<li>Some courts are self-service with no staff on site, and some booking systems need a Korean phone number. The map marks these where a source says so.</li>
<li>Instagram DMs and KakaoTalk channels are often the easiest way to ask in English. Some courts list them on their court page here.</li>
<li>Each court page shows the Korean name. Copy it into Naver Map or show it to a taxi driver.</li>
<li>Same-day cancellations are often non-refundable. Check the policy before paying.</li>
</ul>
<h2>Before you go</h2>
<ul>
<li>Bring clean indoor shoes for indoor courts. Some venues do not allow outdoor shoes.</li>
<li>In winter, choose an indoor court. Wind makes outdoor play tough.</li>
<li>Prices on this site are in Korean won (₩) as of {UPDATED_EN}.</li>
</ul>
<h2>Useful Korean phrases</h2>
<table class="facts">
<tr><th scope="row">I'd like to join open play.</th><td lang="ko">오픈플레이 참여하고 싶어요.</td></tr>
<tr><th scope="row">Can I rent a paddle?</th><td lang="ko">패들 빌릴 수 있나요?</td></tr>
<tr><th scope="row">I'm a beginner.</th><td lang="ko">초보예요.</td></tr>
<tr><th scope="row">How much is it per person?</th><td lang="ko">1인당 얼마예요?</td></tr>
</table>'''
wfile('en/guide/visitors.html', shell('en', 2, 'en/guide/visitors.html', 'guide/solo.html', 'Pickleball in Seoul for visitors: open play, paddle rental, booking tips',
      'Where to play pickleball in Seoul as a traveler: drop-in open play courts, free paddle rental, booking tips and useful Korean phrases.', body))

# ---------- extra English guides (search landing pages) ----------
def en_item(i, depth=''):
    n = EN[i]; d = next(x for x in PLACES if x['id'] == i)
    rows = [n[1] + ' | ' + n[3]]
    if d['kind'] == 'court': rows.append('Drop-in: ' + n[5])
    rows += ['Court: ' + n[6], 'Paddles: ' + n[7]]
    return f'<li><a href="{depth}../courts/{i}.html"><b>{e(n[0])}</b></a>' + ''.join(f'<span>{e(r)}</span>' for r in rows) + '</li>'

SEOUL_AREAS = [
    ('Gangnam and Seocho (Banpo, Bangbae, Yeoksam, Seolleung)', ['spomotive', 'pickles_seoul', 'dufox', 'landmark', 'team_charles']),
    ('Jamsil and Songpa (Lotte World Mall, Seokchon Lake)', ['fila', 'happickle']),
    ('Hongdae, Sinchon and Yeonhui', ['plab_morerally', 'ytennis', 'yonsei']),
    ('Yongsan', ['mmove_ys', 'secondrally']),
    ('Seoul Forest, Gwangjin and Gangdong (east Seoul)', ['picklebox', 'gongteo', 'gwangnaru', 'gangdong_pickleball']),
    ('Yeongdeungpo', ['picklezone']),
    ('Dongdaemun (Dapsimni)', ['hill']),
]
_seoul = {d['id'] for d in PLACES if d['region'] == '서울'}
_listed = {i for _, ids in SEOUL_AREAS for i in ids}
assert _seoul == _listed, _seoul ^ _listed

drop_in = [i for i in _seoul if PLACES and next(x for x in PLACES if x['id'] == i)['kind'] == 'court' and EN[i][5].startswith('Open play ₩')]
free_pad = [i for i in _seoul if EN[i][7].startswith('Free')]
def names(ids): return ', '.join(f'<a href="../courts/{i}.html">{e(EN[i][0])}</a>' for i in sorted(ids, key=lambda i: EN[i][0]))

body = f'''<p class="crumb"><a href="../">Map</a> / <a href="visitors.html">Visitor guide</a> / Seoul by neighborhood</p>
<h1>Where to play pickleball in Seoul, by neighborhood</h1>
<p class="lede">{len(_seoul)} pickleball courts in Seoul grouped by area, so you can find one near your hotel. Each entry shows the drop-in (open play) price, the court rental fee and whether you can borrow a paddle.</p>
<h2>Quick picks</h2>
<ul>
<li><b>Traveling solo:</b> open play with a listed per-person price at {names(drop_in)}.</li>
<li><b>No paddle:</b> free paddles at {names(free_pad)}. Check each page for the conditions.</li>
<li><b>On a budget:</b> <a href="../courts/gwangnaru.html">Gwangnaru Hangang Park</a> has public outdoor courts from ₩4,000 per hour, booked through the Seoul public reservation site. Bring your own gear.</li>
<li><b>Winter or rain:</b> pick an indoor court. Almost every private court in Seoul is indoors.</li>
</ul>
''' + ''.join(f'<h2>{e(h)}</h2><ul class="list plain">' + ''.join(en_item(i) for i in ids) + '</ul>' for h, ids in SEOUL_AREAS) + f'''
<h2>Before you book</h2>
<ul>
<li>Most booking pages are in Korean. The <a href="visitors.html">visitor guide</a> explains how booking works and has a few Korean phrases.</li>
<li>Each court page shows the Korean name. Paste it into Naver Map, which usually works better in Korea than Google Maps for directions.</li>
<li>Prices are in Korean won as of {UPDATED_EN} and change often.</li>
</ul>
<p>Outside Seoul? See <a href="outside-seoul.html">pickleball in Busan, Jeju, Incheon and other cities</a>.</p>'''
wfile('en/guide/seoul.html', shell('en', 2, 'en/guide/seoul.html', 'courts/', 'Pickleball in Seoul by neighborhood: Gangnam, Hongdae, Jamsil, Yongsan',
      f'Find a pickleball court near you in Seoul: {len(_seoul)} courts in Gangnam, Hongdae, Jamsil, Yongsan and more, with drop-in prices and paddle rental.', body, pair=False))

def club_item(cid):
    n, area, io, fee, pad, join = CLUB_EN[cid]
    return f'<li><b>{e(n)}</b><span>{e(area)} | {e(io)}</span><span>Fee: {e(fee)}</span><span>Paddles: {e(pad)}</span><span>How to join: {e(join)}</span></li>'

_clubs = {d['id'] for d in L if d['kind'] == 'club' and d['region'] not in ('서울',) and d['id'] not in ('c_gwangmyeong_nova', 'c_gspc', 'c_paju', 'c_goyang', 'c_yongin')}
assert _clubs <= set(CLUB_EN), _clubs - set(CLUB_EN)
gg = [d['id'] for d in PLACES if d['region'] == '경기']
CITY = [('Busan', ['c_busan']), ('Jeju', ['c_jeju']), ('Daegu', ['c_daegu']), ('Daejeon', ['c_daejeon']), ('Gwangju', ['c_gwangju']),
        ('Other cities', ['c_ulsan', 'c_cheongju', 'c_chuncheon', 'c_jinju', 'c_yecheon'])]
assert sorted(sum((c for _, c in CITY), []) + ['c_songdo', 'c_seongnam']) == sorted(_clubs)

body = f'''<p class="crumb"><a href="../">Map</a> / <a href="visitors.html">Visitor guide</a> / Outside Seoul</p>
<h1>Pickleball outside Seoul: Busan, Jeju, Incheon and more</h1>
<p class="lede">Outside the Seoul area, pickleball in Korea mostly happens in local clubs rather than private courts. Here is what we found city by city, from courts near Incheon Airport to clubs in Busan and Jeju.</p>
<h2>How local clubs work</h2>
<ul>
<li>Clubs often play in school or public gyms at set times. Several listed below charge a small guest fee.</li>
<li>They organize in Korean through Daangn (Karrot) groups, Naver Cafe, Band and KakaoTalk open chats. Send a short message before you go and ask whether guests are welcome that day.</li>
<li>Details below were found online and many are not confirmed. Treat them as a starting point.</li>
</ul>
<h2>Near Incheon Airport and Incheon</h2>
<ul class="list plain">{en_item('picklehere')}{en_item('jfield1977')}{club_item('c_songdo')}</ul>
<h2>Gyeonggi (day trips from Seoul)</h2>
<ul class="list plain">{''.join(en_item(i) for i in gg)}{club_item('c_seongnam')}</ul>
<h2>Jeonju</h2>
<ul class="list plain">{en_item('sportsbox')}</ul>
''' + ''.join(f'<h2>{e(h)}</h2><ul class="list plain">' + ''.join(club_item(c) for c in cs) + '</ul>' for h, cs in CITY) + f'''
<p>Staying in Seoul? See <a href="seoul.html">pickleball in Seoul by neighborhood</a>.</p>
<p class="small">Club information as of {UPDATED_EN}. Know a club that welcomes visitors? Tell us on Instagram {IG}.</p>'''
wfile('en/guide/outside-seoul.html', shell('en', 2, 'en/guide/outside-seoul.html', '', 'Pickleball in Busan, Jeju, Incheon and other Korean cities',
      'Where to play pickleball outside Seoul: clubs in Busan, Jeju, Daegu, Daejeon and Gwangju, courts near Incheon Airport and day trips in Gyeonggi.', body, pair=False))

# ---------- map pages ----------
from urllib.parse import quote
TPL = open(os.path.join(BASE, 'template.html')).read()
PROV = open(os.path.join(BASE, 'geo/prov_s.json')).read()
SEOUL = open(os.path.join(BASE, 'geo/seoul_s.json')).read()
# subway lines, stations and the Han River from OpenStreetMap (made by tools/osm_rail.py)
HAN = open(os.path.join(BASE, 'geo/han.json')).read()
_sub = json.load(open(os.path.join(BASE, 'geo/subway.json')))
def subway_js(lang):
    i = 0 if lang == 'ko' else 1
    return json.dumps({'lines': [{'n': l['ko'] if lang == 'ko' else l['en'], 'c': l['c'], 'g': l['g']} for l in _sub['lines']],
                       'st': [[a, b, (ko, en)[i]] for a, b, ko, en in _sub['st']]}, ensure_ascii=False, separators=(',', ':'))
GU_EN = {'강동구': 'Gangdong-gu', '송파구': 'Songpa-gu', '강남구': 'Gangnam-gu', '서초구': 'Seocho-gu', '관악구': 'Gwanak-gu',
         '동작구': 'Dongjak-gu', '영등포구': 'Yeongdeungpo-gu', '금천구': 'Geumcheon-gu', '구로구': 'Guro-gu', '강서구': 'Gangseo-gu',
         '양천구': 'Yangcheon-gu', '마포구': 'Mapo-gu', '서대문구': 'Seodaemun-gu', '은평구': 'Eunpyeong-gu', '노원구': 'Nowon-gu',
         '도봉구': 'Dobong-gu', '강북구': 'Gangbuk-gu', '성북구': 'Seongbuk-gu', '중랑구': 'Jungnang-gu', '동대문구': 'Dongdaemun-gu',
         '광진구': 'Gwangjin-gu', '성동구': 'Seongdong-gu', '용산구': 'Yongsan-gu', '중구': 'Jung-gu', '종로구': 'Jongno-gu'}
_sg = json.loads(SEOUL)
assert {f['properties']['n'] for f in _sg['features']} == set(GU_EN)
for f in _sg['features']: f['properties']['n'] = GU_EN[f['properties']['n']]
SEOUL_EN = json.dumps(_sg, ensure_ascii=False, separators=(',', ':'))  # district labels on the English map
KO_ORDER = ['서울', '경기', '인천', '부산', '대구', '대전', '광주', '울산', '강원', '충북', '충남', '전북', '경북', '경남', '제주']

def open_play(d):
    # private courts whose English drop-in line lists open play (fee may be unconfirmed)
    s = EN[d['id']][5].lower() if d['kind'] == 'court' else ''
    return 'open play' in s and not s.startswith('no ') and 'open play not confirmed' not in s

def map_rows(lang):
    rows = []
    for d in (L if lang == 'ko' else PLACES + GUEST_CLUBS):
        nv = naver(d) if d['kind'] != 'club' else (d.get('naver') or 'https://map.naver.com/p/search/' + quote(d['name']))
        r = dict(id=d['id'], k=d['kind'], lat=d['lat'], lng=d['lng'], io=d['inout'], pad=d['paddle'], op=open_play(d),
                 ap=bool(d.get('approx')), stale=bool(d.get('stale')), nv=nv, gm=gmap(d),
                 days=d.get('days', ''), ls=bool(d.get('lesson')), gs=bool(d.get('guest')), kp=bool(d.get('kphone')), um=bool(d.get('unmanned')))
        if lang == 'ko':
            solo, court = split_price(d['price'])
            if d['kind'] == 'court' and solo: pr = [['1인', solo], ['대관', court]]
            else: pr = [['이용료' if d['kind'] == 'public' else '요금', d['price']]]
            r.update(name=d['name'], ko='', rg=d['region'], pr=pr,
                     where=d['addr'] if d['addr'].startswith(d['region']) else d['region'] + ' ' + d['gu'] + ' | ' + d['addr'],
                     iot='실내/실외 확인 필요' if d['inout'] == '확인 필요' else d['inout'],
                     cts='' if d['courts'] == '확인 필요' else d['courts'],
                     padt=d['paddle'] + (' - ' + d['paddle_note'] if d.get('paddle_note') else ''),
                     prog=d.get('program') or '', join=d['join'], park=d.get('parking') or '', src=', '.join(d['src']),
                     ch=bool(re.search(r'오픈채팅|open\.kakao|당근 모임', d['join'])))
            r['s'] = ' '.join([d['name'], d['addr'], d['gu'], d['region'], r['prog'], d['join']]).lower()
        elif d['kind'] == 'club':
            n, area, io, fee, pad, join = CLUB_EN[d['id']]
            r.update(name=n, ko=d['name'], rg=EN_REGION[d['region']], pr=[['Fee', fee]], where=area,
                     iot='Indoor/outdoor not confirmed' if d['inout'] == '확인 필요' else io,
                     cts={'3면': '3 courts', '5면 (카펫)': '5 courts (carpet)'}.get(d['courts'], ''),  # new guest clubs with courts need a line here
                     padt=pad, prog=CLUB_PROG_EN[d['id']], join=join, park='', src='',
                     ch=bool(re.search(r'open chat|open\.kakao', join, re.I)))
            r['s'] = ' '.join([n, d['name'], area, r['rg'], r['prog'], join]).lower()
        else:
            n = EN[d['id']]
            pr = [['Drop-in', n[5]], ['Court', n[6]]] if d['kind'] == 'court' else [['Fee', n[6]]]
            r.update(name=n[0], ko=d['name'], rg=EN_REGION[d['region']], pr=pr, where=n[2],
                     iot='Indoor/outdoor not confirmed' if d['inout'] == '확인 필요' else n[3],
                     cts='' if n[4] == 'Not confirmed' else n[4], padt=n[7], prog=n[8], join=n[9], park='', src='',
                     ch=bool(re.search(r'open chat|open\.kakao', n[9], re.I)))
            r['s'] = ' '.join([n[0], d['name'], n[2], n[1], r['rg'], n[8], n[9]]).lower()
        rows.append(r)
    # places within about 60 m of each other get a pixel offset slot so pins do not hide each other
    near = lambda a, b: abs(a['lat'] - b['lat']) < 0.0006 and abs(a['lng'] - b['lng']) < 0.0007
    for i, r in enumerate(rows):
        r['off'] = sum(1 for x in rows[:i] if near(x, r))
    return rows

TX = {
 'ko': dict(kinds={'court': '피클볼장', 'public': '공공 코트', 'club': '동호회/모임'}, kind1={'court': '피클볼장', 'public': '공공 코트', 'club': '동호회/모임'}, regions=KO_ORDER,
            region='지역', allRegions='전체 지역', indoor='실내', outdoor='실외', free='무료 패들', open='오픈플레이', chat='오픈채팅',
            tagFree='패들 무료대여', tagPaid='패들 유료대여', tagRent='패들 대여', tagOpen='오픈플레이', tagChat='오픈채팅/모임',
            tagApprox='대략 위치', tagStale='정보 오래됨', paddle='패들', program='운영', join='참여', parking='주차', src='출처',
            details='자세히 보기', naver='네이버 지도', google='구글 지도', naverS='네이버 지도', googleS='구글 지도', googleFirst=False,
            copy='', copied='', count='{n}곳 표시 중 (전체 {t}곳)', countNear='{n}곳, 가까운 순',
            empty='조건에 맞는 곳이 없어요. 필터를 줄여 보세요.', reset='필터 초기화',
            near='가까운 순', nearOff='가까운 순 해제', locating='위치 확인 중',
            locErr='위치를 가져오지 못했어요. 브라우저의 위치 권한을 확인해 주세요.',
            start='all', mstart='sudo', attrib='경계: southkorea-maps (통계청 2013) | 지하철, 한강: <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a> 기여자',
            day='요일', anyDay='모든 요일', today='오늘', dayNames=list('월화수목금토일'), lesson='레슨',
            tagLesson='레슨', tagGuest='게스트 참여', tagKphone='한국 번호 필요', tagUnmanned='무인 운영'),
 'en': dict(kinds={'court': 'Private courts', 'public': 'Public courts', 'club': 'Clubs'}, kind1={'court': 'Private court', 'public': 'Public court', 'club': 'Club'}, regions=[EN_REGION[r] for r in KO_ORDER if r in EN_REGION],
            region='Area', allRegions='All areas', indoor='Indoor', outdoor='Outdoor', free='Free paddles', open='Open play', chat='Open chat',
            tagFree='Free paddles', tagPaid='Paid paddle rental', tagRent='Paddle rental', tagOpen='Open play', tagChat='Open chat',
            tagApprox='Approx. location', tagStale='May be outdated', paddle='Paddles', program='Program', join='Book', parking='Parking', src='',
            details='Details', naver='Naver Map', google='Google Maps', naverS='Naver Map', googleS='Google Maps', googleFirst=True,
            copy='Copy', copied='Copied', count='Showing {n} of {t}', countNear='{n} places, nearest first',
            empty='No matches. Try fewer filters.', reset='Reset filters',
            near='Nearest first', nearOff='Clear distance sort', locating='Finding you',
            locErr='Could not get your location. Check the location permission in your browser.',
            start='sudo', mstart='sudo', attrib='Boundaries: southkorea-maps (Statistics Korea 2013) | Subway, Han River: <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a> contributors',
            day='Day', anyDay='Any day', today='Today', dayNames=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], lesson='Lessons',
            tagLesson='Lessons', tagGuest='Guests OK', tagKphone='Korean phone needed', tagUnmanned='Self-service (no staff)'),
}

NOTES = {
 'ko': f'''<div><h2>이 지도 읽는 법</h2><ul>
<li>파란 원 + 노란 테두리: 피클볼장 (민간 운영: 대관, 오픈플레이, 레슨)</li>
<li>초록 원: 공공 코트 (구청, 시 운영)</li>
<li>주황 마름모: 동호회, 협회, 오픈채팅 모임 (주 활동 장소 기준)</li>
<li>노란 '패들 무료대여' 태그는 출처에 대여가 명시된 곳만 붙였어요.</li>
<li>'오픈플레이' 필터는 1인 참가가 안내된 피클볼장만 보여 줘요. 참가비가 확인 안 된 곳도 들어 있어요.</li>
<li>'요일' 필터는 출처에 운영 요일이나 모임 요일이 적힌 곳만 보여 줘요. 매일 여는 곳이라도 요일이 안 적혀 있으면 빠질 수 있어요.</li>
<li>'레슨' 필터는 레슨, 강습, 원데이 클래스, 클리닉이 안내된 곳이에요.</li>
<li>'게스트 참여' 태그는 게스트비나 게스트 신청 방법이 나와 있는 동호회예요.</li>
<li>수도권 지하철 노선과 한강은 위치를 가늠하는 용도예요. 지도를 확대하면 역 이름이 보이고, 노선을 누르면 노선 이름이 나와요. 노선 모양은 단순하게 줄였어요.</li>
</ul></div>
<div><h2>꼭 확인하세요</h2><p>{UPDATED_KO} 기준으로 모은 정보예요. 핀은 주소 기준 대략 위치이고, '대략 위치' 표시는 동네 단위로만 찍었어요. 요금과 시간은 자주 바뀌니 네이버 지도나 예약 페이지에서 최신 정보를 확인한 뒤 방문하세요.</p>
<p>'가까운 순'은 내 위치를 이 브라우저 안에서만 써요. 이 사이트는 위치를 서버로 보내거나 저장하지 않아요.</p></div>
<div><h2>더 찾아보기</h2><p>동호회 목록은 토픽(totalpickleball.kr), 코트 목록은 피클볼피플(pickleballpeople.co.kr)과 Pickleheads에 더 있어요. 카카오톡 오픈채팅에서 '지역명 피클볼'로 검색하면 번개 모임도 많이 나와요.</p>
<p><a href="courts/">코트 목록</a>, <a href="guide/solo.html">혼자 치는 법</a>, <a href="guide/paddle.html">패들 대여 되는 곳</a>도 정리해 뒀어요.</p></div>''',
 'en': f'''<div><h2>How to read this map</h2><ul>
<li>Blue pins with a yellow ring are private courts (rental, open play, lessons).</li>
<li>Green pins are public courts run by the city or district.</li>
<li>"Free paddles" is shown only where the venue says so.</li>
<li>Orange diamonds are local clubs that list a guest fee or a way for guests to sign up. They organize in Korean, so message them before you go.</li>
<li>The "Open play" filter shows private courts that list drop-in play for individuals. Some have not published the fee.</li>
<li>The "Day" filter shows only places whose source lists opening days or club days. A place that opens daily can be missing if no source says so.</li>
<li>"Korean phone needed" and "Self-service (no staff)" are shown only where a source says so. Other places may have the same rules.</li>
<li>Subway lines and the Han River in the Seoul area help you get your bearings. Zoom in to see station names, and tap a line to see its name. Line shapes are simplified.</li>
</ul></div>
<div><h2>Please check before you go</h2><p>Information as of {UPDATED_EN}. Pins are approximate. Prices and hours change often, so open the court page or the booking page before visiting.</p>
<p>The Google Maps button searches the street address. The Naver Map button opens the venue on Naver Map. "Copy" puts the Korean name on your clipboard so you can paste it into a map app or show it to a taxi driver.</p>
<p>"Nearest first" uses your location only in this browser. This site does not send or store it.</p></div>
<div><h2>New to playing in Korea?</h2><p>Read the <a href="guide/visitors.html">visitor guide</a> for open play, paddle rental, booking tips and useful Korean phrases. Staying in Seoul? See <a href="guide/seoul.html">Seoul by neighborhood</a>. Traveling further? See <a href="guide/outside-seoul.html">Busan, Jeju, Incheon and other cities</a>.</p></div>''',
}

def js(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def map_page(lang):
    rows = map_rows(lang)
    tx = TX[lang]
    zoom = [('all', '전국'), ('seoul', '서울'), ('sudo', '수도권')] if lang == 'ko' else [('all', 'All Korea'), ('seoul', 'Seoul'), ('sudo', 'Seoul area')]
    if lang == 'ko':
        path, alt, depth = '', 'en/', 0
        f = dict(title='전국 피클볼 코트 지도: 오픈플레이, 패들 대여, 요금 | pickle_lab',
                 desc='서울, 경기, 인천, 지방 피클볼장, 공공 코트, 동호회 %d곳을 한 지도에. 실내/실외, 패들 대여, 1인 요금까지 필터로 찾아보세요.' % len(rows),
                 h1='어디서 피클볼 치지? 전국 코트와 모임 지도',
                 lede='피클볼장, 공공 코트, 동호회와 오픈채팅을 한 지도에 모았어요. 요일, 실내/실외, 패들 대여, 오픈플레이, 레슨으로 거르고, 내 위치에서 가까운 순으로도 볼 수 있어요.',
                 search_ph='이름, 동네 검색', search_label='검색', view_label='보기 전환', list='목록', map='지도',
                 filter_label='필터', panel_label='장소 목록', map_label='피클볼 장소 지도')
    else:
        path, alt, depth = 'en/', '', 1
        f = dict(title='Pickleball courts in Seoul and Korea: map, open play, paddle rental',
                 desc='Map of %d pickleball courts and guest-friendly clubs in Seoul and Korea with drop-in open play prices, paddle rental and booking info in English.' % len(rows),
                 h1='Where to play pickleball in Korea',
                 lede='Private and public pickleball courts, plus local clubs that take guests, on one map with drop-in prices and paddle rental. Filter by area, day, indoor or outdoor, open play, lessons and free paddles, or sort by distance from you.',
                 search_ph='Search name or area', search_label='Search', view_label='Switch view', list='List', map='Map',
                 filter_label='Filters', panel_label='Places', map_label='Pickleball map')
    f = {k: e(v) for k, v in f.items()}
    ask = ('빠진 곳, 바뀐 요금, 궁금한 점은 인스타그램 ' + IG + ' DM으로 보내 주세요.') if lang == 'ko' else ('Questions, or spotted a missing court or a price change? Send a DM on Instagram ' + IG + '.')
    f.update(lang=lang, ask=ask, near=e(tx['near']), reset=e(tx['reset']), foot=FOOT[lang], vis=VIS[lang], notes=NOTES[lang],
             bar=topbar(lang, depth, path, alt), head_extra=head_links(lang, path, alt),
             zoom=''.join(f'<button type="button" data-v="{v}">{e(t)}</button>' for v, t in zoom))
    t = TPL
    for k, v in f.items():
        assert '{{%s}}' % k in t, k
        t = t.replace('{{%s}}' % k, v)
    assert '{{' not in t, t[t.index('{{'):t.index('{{') + 40]
    t = t.replace('__DATA__', js(rows)).replace('__T__', js(tx)).replace('__PROV__', PROV).replace('__HAN__', HAN).replace('__SUB__', subway_js(lang)).replace('__SEOUL__', SEOUL if lang == 'ko' else SEOUL_EN)
    wfile(path + 'index.html', t); PAGES.append((path, alt))

map_page('ko')
map_page('en')

# ---------- assets, seo files ----------
os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
shutil.copy(os.path.join(ROOT, 'site.css'), os.path.join(OUT, 'assets/site.css'))
# .nojekyll은 만들지 않는다: Jekyll이 _build, _drafts와 _config.yml의 exclude를 사이트에서 뺀다
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\n' + (f'Sitemap: {SITE_URL}/sitemap.xml\n' if SITE_URL else ''))
if SITE_URL:
    urls = sorted(set(p for p, _ in PAGES))
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE_URL}/{u}</loc><lastmod>2026-12-09</lastmod></url>\n' for u in urls) + '</urlset>\n')
print('pages', len(set(p for p, _ in PAGES)))
