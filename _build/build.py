"""Build the bilingual pickleball site into ../site.
SITE_URL: set your domain (e.g. https://pickle-lab.kr) to add canonical, hreflang and sitemap.xml."""
import json, os, re, shutil, html
from en_data import EN, EN_REGION, REVIEW_KO, REVIEW_EN, CLUB_EN

SITE_URL = 'https://dwsy2359-byte.github.io/pickleball_korea'   # <- 도메인을 사면 여기를 바꾸세요 (끝에 / 없이)
UPDATED_KO = '2026년 12월 8일'
UPDATED_EN = 'December 8, 2026'
ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = ROOT
OUT = os.path.dirname(ROOT)

L = json.load(open(os.path.join(BASE, 'data.json')))
PLACES = [d for d in L if d['kind'] != 'club']
assert set(d['id'] for d in PLACES) == set(EN), set(d['id'] for d in PLACES) ^ set(EN)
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

def shell(lang, depth, path, alt, title, desc, body, jsonld=None, pair=True):
    nav = KO_NAV if lang == 'ko' else EN_NAV
    links = ''.join(f'<a href="{rel(depth, t)}"{" aria-current=page" if t == path else ""}>{e(n)}</a>' for t, n in nav)
    other = '<a class="lang" href="%s" hreflang="%s">%s</a>' % (rel(depth, alt), 'en' if lang == 'ko' else 'ko', 'English' if lang == 'ko' else '한국어')
    head_extra = ''
    if SITE_URL:
        head_extra += f'<link rel="canonical" href="{SITE_URL}/{path}">'
        ko_p, en_p = (path, alt) if lang == 'ko' else (alt, path)
        if pair: head_extra += f'<link rel="alternate" hreflang="ko" href="{SITE_URL}/{ko_p}"><link rel="alternate" hreflang="en" href="{SITE_URL}/{en_p}">'
        head_extra += f'<meta property="og:url" content="{SITE_URL}/{path}">'
    if jsonld:
        head_extra += '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + '</script>'
    foot = ('정보 기준일 ' + UPDATED_KO + '. 요금과 운영 시간은 바뀔 수 있어요. 방문 전에 예약 페이지를 꼭 확인하세요. 빠진 곳이나 바뀐 정보는 인스타그램 @pickle_lab으로 알려 주세요.') if lang == 'ko' else \
           ('Information as of ' + UPDATED_EN + '. Prices and hours change often, so check the booking page before you go. Spotted a missing court or a change? Tell us on Instagram @pickle_lab.')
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
<!-- AdSense: 승인 받은 뒤 애드센스 head 코드를 여기에 넣으세요 -->
</head>
<body>
<header class="bar"><a class="brand" href="{rel(depth, nav[0][0])}">pickle_lab</a><nav>{links}{other}</nav></header>
<main class="page">
{body}
<!-- AD SLOT: 광고 단위 코드를 여기에 -->
</main>
<footer class="foot"><p>{e(foot)}</p></footer>
</body>
</html>'''

# ---------- court pages ----------
def facts_ko(d):
    solo, court = split_price(d['price'])
    rows = [('지역', d['region'] + ' ' + d['gu']), ('주소', d['addr']), ('실내/실외', d['inout']), ('코트', d['courts'])]
    if solo: rows.append(('1인 요금', solo))
    rows.append(('코트 대관' if d['kind'] == 'court' else '이용료', court))
    rows += [('패들', d['paddle'] + (' (' + d['paddle_note'] + ')' if d.get('paddle_note') else '')), ('운영', d.get('program') or ''), ('예약, 참여', d['join'])]
    if d.get('parking'): rows.append(('주차', d['parking']))
    return rows

def facts_en(d):
    n, area, addr, io, courts, solo, court, paddle, prog, join = EN[d['id']]
    rows = [('Area', area), ('Address', addr), ('Indoor / outdoor', io), ('Courts', courts)]
    if d['kind'] == 'court': rows.append(('Solo (per person)', solo))
    rows += [('Court rental' if d['kind'] == 'court' else 'Fee', court), ('Paddles', paddle), ('Program', prog), ('How to book', join)]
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
    ('Gangnam and Seocho (Banpo, Bangbae)', ['spomotive', 'pickles_seoul', 'dufox']),
    ('Jamsil and Songpa (Lotte World Mall, Seokchon Lake)', ['fila', 'happickle']),
    ('Hongdae, Sinchon and Yeonhui', ['plab_morerally', 'ytennis', 'yonsei']),
    ('Yongsan', ['mmove_ys', 'secondrally']),
    ('Seoul Forest, Gwangjin and the east Han River', ['picklebox', 'gongteo', 'gwangnaru']),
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
assert _clubs == set(CLUB_EN), _clubs ^ set(CLUB_EN)
gg = [d['id'] for d in PLACES if d['region'] == '경기']
CITY = [('Busan', ['c_busan']), ('Jeju', ['c_jeju']), ('Daegu', ['c_daegu']), ('Daejeon', ['c_daejeon']), ('Gwangju', ['c_gwangju']),
        ('Other cities', ['c_ulsan', 'c_cheongju', 'c_chuncheon', 'c_jinju', 'c_yecheon'])]
assert sorted(sum((c for _, c in CITY), []) + ['c_songdo', 'c_seongnam']) == sorted(CLUB_EN)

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
<ul class="list plain">{en_item('picklehere')}{club_item('c_songdo')}</ul>
<h2>Gyeonggi (day trips from Seoul)</h2>
<ul class="list plain">{''.join(en_item(i) for i in gg)}{club_item('c_seongnam')}</ul>
<h2>Jeonju</h2>
<ul class="list plain">{en_item('sportsbox')}</ul>
''' + ''.join(f'<h2>{e(h)}</h2><ul class="list plain">' + ''.join(club_item(c) for c in cs) + '</ul>' for h, cs in CITY) + f'''
<p>Staying in Seoul? See <a href="seoul.html">pickleball in Seoul by neighborhood</a>.</p>
<p class="small">Club information as of {UPDATED_EN}. Know a club that welcomes visitors? Tell us on Instagram @pickle_lab.</p>'''
wfile('en/guide/outside-seoul.html', shell('en', 2, 'en/guide/outside-seoul.html', '', 'Pickleball in Busan, Jeju, Incheon and other Korean cities',
      'Where to play pickleball outside Seoul: clubs in Busan, Jeju, Daegu, Daejeon and Gwangju, courts near Incheon Airport and day trips in Gyeonggi.', body, pair=False))

# ---------- map pages ----------
TPL = open(os.path.join(BASE, 'template.html')).read()
PROV = open(os.path.join(BASE, 'geo/prov_s.json')).read()
SEOUL = open(os.path.join(BASE, 'geo/seoul_s.json')).read()

def must(t, a, b):
    assert a in t, a[:60]
    return t.replace(a, b)

NAVCSS = '''<style>.mnav{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:10px;font-size:14px}.mnav a{color:#fff;text-decoration:none;border-bottom:2px solid var(--ball);padding-bottom:1px}.mnav a.lang{border:1px solid #fff;border-radius:999px;padding:2px 10px}</style>'''

# Korean map
t = TPL
t = must(t, '<title>전국 피클볼 코트 지도</title>', '<title>전국 피클볼 코트 지도: 오픈플레이, 패들 대여, 요금 | pickle_lab</title>\n<meta name="description" content="서울, 경기, 인천, 지방 피클볼장, 공공 코트, 동호회 %d곳을 한 지도에. 실내/실외, 패들 대여, 1인 요금까지 필터로 찾아보세요.">' % len(L))
t = must(t, '</header>', '</header>'.replace('</header>', '') + '</header>')
t = must(t, '<p>피클볼장, 공공 코트, 동호회와 오픈채팅을 한 지도에 모았어요. 실내/실외, 패들 대여, 요금까지 필터로 바로 걸러 보세요.</p>',
         '<p>피클볼장, 공공 코트, 동호회와 오픈채팅을 한 지도에 모았어요. 실내/실외, 패들 대여, 요금까지 필터로 바로 걸러 보세요.</p>' + NAVCSS +
         '<nav class="mnav"><a href="courts/">코트 목록</a><a href="guide/solo.html">혼자 치는 법</a><a href="guide/paddle.html">패들 대여</a><a class="lang" href="en/" hreflang="en">English</a></nav>')
t = must(t, '<div class="links"><a href="${naver(d)}"',
         '<div class="links">${d.kind!==\'club\'?`<a href="courts/${esc(d.id)}.html">자세히 보기</a>`:\'\'}<a href="${naver(d)}"')
t = must(t, '2026년 12월 7일 웹 검색으로 모은 정보예요.', UPDATED_KO + ' 기준으로 모은 정보예요.')
t = must(t, '</section>\n\n<script src', '</section>\n<!-- AD SLOT: 광고 단위 코드를 여기에 -->\n\n<script src')
t = t.replace('__DATA__', json.dumps([dict(d, gmap=gmap(d)) for d in L], ensure_ascii=False, separators=(',', ':'))).replace('__PROV__', PROV).replace('__SEOUL__', SEOUL)
wfile('index.html', t); PAGES.append(('', 'en/'))

# English map (courts and public courts only)
ED = []
for d in PLACES:
    n = EN[d['id']]
    solo, court = n[5], n[6]
    price = (('Solo: ' + solo + ' / Court: ' + court) if d['kind'] == 'court' else court)
    ED.append(dict(id=d['id'], kind=d['kind'], lat=d['lat'], lng=d['lng'], region=EN_REGION[d['region']], gu=n[1], name=n[0], name_ko=d['name'],
                   addr=n[2], inout=d['inout'], inout_t=n[3], courts=n[4] if n[4] != 'Not confirmed' else '확인 필요', price=price, paddle=d['paddle'], paddle_t=n[7], paddle_note='',
                   program=n[8], join=n[9], naver=d.get('naver'), gmap=gmap(d), approx=d.get('approx'), stale=d.get('stale'), src=d['src']))
t = TPL
reps = [
 ('<html lang="ko">', '<html lang="en">'),
 ('aria-label="보기 전환"><button type="button" role="tab" data-view="list" aria-selected="true">목록</button><button type="button" role="tab" data-view="map" aria-selected="false">지도</button>', 'aria-label="Switch view"><button type="button" role="tab" data-view="list" aria-selected="true">List</button><button type="button" role="tab" data-view="map" aria-selected="false">Map</button>'),
 ('<a href="courts/${esc(d.id)}.html">자세히 보기</a>`:\'\'}<a href="${naver(d)}" target="_blank" rel="noopener">네이버 지도</a><a href="${esc(d.gmap)}" target="_blank" rel="noopener">구글 지도</a></div>',
  '<a href="courts/${esc(d.id)}.html">Details</a>`:\'\'}<a href="${esc(d.gmap)}" target="_blank" rel="noopener">Google Maps</a><a href="${naver(d)}" target="_blank" rel="noopener">Naver Map</a></div>'),
 ("const START='all';", "const START='sudo';"),
 ('<title>전국 피클볼 코트 지도</title>', '<title>Pickleball courts in Seoul and Korea: map, open play, paddle rental</title>\n<meta name="description" content="Map of %d pickleball courts in Seoul and Korea with drop-in open play prices, paddle rental and booking info in English.">' % len(ED)),
 ('<h1>어디서 피클볼 치지? 전국 코트와 모임 지도</h1>', '<h1>Where to play pickleball in Korea</h1>'),
 ('<p>피클볼장, 공공 코트, 동호회와 오픈채팅을 한 지도에 모았어요. 실내/실외, 패들 대여, 요금까지 필터로 바로 걸러 보세요.</p>',
  '<p>Private and public pickleball courts on one map, with drop-in prices and paddle rental. Filter by indoor or outdoor, area and free paddles.</p>' + NAVCSS +
  '<nav class="mnav"><a href="courts/">Court list</a><a href="guide/visitors.html">Visitor guide</a><a class="lang" href="../" hreflang="ko">한국어</a></nav>'),
 ('aria-label="피클볼 장소 지도"', 'aria-label="Pickleball map"'),
 ('<button data-v="all">전국</button><button data-v="seoul">서울</button><button data-v="sudo">수도권</button>', '<button data-v="all">All Korea</button><button data-v="seoul">Seoul</button><button data-v="sudo">Seoul area</button>'),
 ('aria-label="지역"', 'aria-label="Area"'),
 ('aria-label="실내 실외"', 'aria-label="Indoor or outdoor"'),
 ('<option value="">실내/실외 전체</option><option value="실내">실내 있음</option><option value="실외">실외 있음</option>', '<option value="">Indoor/outdoor</option><option value="실내">Indoor</option><option value="실외">Outdoor</option>'),
 ('placeholder="이름, 동네, 오픈채팅 검색" aria-label="검색"', 'placeholder="Search name or area" aria-label="Search"'),
 ('필터 초기화', 'Reset filters'),
 ('''<section class="notes">''', '''<section class="notes" hidden data-ko>'''),
 ("const KIND={court:{t:'피클볼장',c:'#17457a'},public:{t:'공공 코트',c:'#1f9e74'},club:{t:'동호회/모임',c:'#e0662f'}};", "const KIND={court:{t:'Private courts',c:'#17457a'},public:{t:'Public courts',c:'#1f9e74'}};"),
 ("const st={kinds:new Set(['court','public','club'])", "const st={kinds:new Set(['court','public'])"),
 ('<span>패들 무료대여</span></button>`', '<span>Free paddle rental</span></button>`'),
 ('title="${v.t}만 보기"', 'title="Show ${v.t} only"'),
 ('title="패들 무료대여만 보기"', 'title="Show free paddle rental only"'),
 ('<span class="gl">유형</span>', '<span class="gl">Type</span>'),
 ('<span class="gl">조건</span>', '<span class="gl">Filter</span>'),
 ('<button class="chip" type="button" data-o="paddle" aria-pressed="false">패들 무료대여만</button><button class="chip" type="button" data-o="openchat" aria-pressed="false">오픈채팅 있는 곳</button>', '<button class="chip" type="button" data-o="paddle" aria-pressed="false">Free paddles only</button><button class="chip" type="button" data-o="openchat" aria-pressed="false">KakaoTalk open chat</button>'),
 ("const order=['서울','경기','인천','부산','대구','대전','광주','울산','강원','충북','충남','전북','경북','경남','제주'];", "const order=['Seoul','Gyeonggi','Incheon','Jeonbuk'];"),
 ('<option value="">전체 지역</option>', '<option value="">All areas</option>'),
 ("addAttribution('경계: southkorea-maps (통계청 2013)')", "addAttribution('Boundaries: southkorea-maps (Statistics Korea 2013)')"),
 ('<span><i class="pin court"></i>피클볼장</span><br><span><i class="pin public"></i>공공 코트</span><br><span><i class="pin club"></i>동호회/모임</span>', '<span><i class="pin court"></i>Private court</span><br><span><i class="pin public"></i>Public court</span>'),
 ("${esc(d.inout)}${d.courts&&d.courts!=='확인 필요'?' | '+esc(d.courts):''}<br>패들: ${esc(d.paddle)}", "${esc(d.inout_t)}${d.courts&&d.courts!=='확인 필요'?' | '+esc(d.courts):''}<br>Paddles: ${esc(d.paddle_t)}"),
 ("const hasChat=d=>/오픈채팅|open\\.kakao|당근 모임/.test(d.join);", "const hasChat=d=>/open chat|open\\.kakao/i.test(d.join);"),
 ("const t=(d.name+d.addr+d.gu+d.region+d.program+d.join).toLowerCase();", "const t=(d.name+d.name_ko+d.addr+d.gu+d.region+d.program+d.join).toLowerCase();"),
 ("const naver=d=>d.naver||'https://map.naver.com/p/search/'+encodeURIComponent(d.kind==='club'?d.name:d.name.replace(/\\(.*?\\)/g,'').trim());", "const naver=d=>d.naver||'https://map.naver.com/p/search/'+encodeURIComponent(d.name_ko.replace(/\\(.*?\\)/g,'').trim());"),
 ("const tags=[`<span class=\"tag\">${d.inout==='확인 필요'?'실내/실외 확인 필요':esc(d.inout)}</span>`];", "const tags=[`<span class=\"tag\">${esc(d.inout_t)}</span>`];"),
 ("tags.push('<span class=\"tag yes\">패들 무료대여</span>')", "tags.push('<span class=\"tag yes\">Free paddles</span>')"),
 ("tags.push('<span class=\"tag\">패들 유료대여</span>')", "tags.push('<span class=\"tag\">Paid paddle rental</span>')"),
 ("tags.push('<span class=\"tag\">패들 대여</span>')", "tags.push('<span class=\"tag\">Paddle rental</span>')"),
 ("tags.push('<span class=\"tag\">오픈채팅/모임</span>')", "tags.push('<span class=\"tag\">Open chat</span>')"),
 ("tags.push('<span class=\"tag warn\">대략 위치</span>')", "tags.push('<span class=\"tag warn\">Approx. location</span>')"),
 ("tags.push('<span class=\"tag warn\">정보 오래됨</span>')", "tags.push('<span class=\"tag warn\">May be outdated</span>')"),
 ("<div class=\"addr\">${d.addr.startsWith(d.region)?esc(d.addr):esc(d.region+' '+d.gu)+' | '+esc(d.addr)}</div>", "<div class=\"addr\">${esc(d.addr)}</div><div class=\"addr\" lang=\"ko\">${esc(d.name_ko)}</div>"),
 ("<dl><dt>요금</dt><dd>${esc(d.price)}</dd>\n  <dt>패들</dt><dd>${esc(d.paddle)}${d.paddle_note?' - '+esc(d.paddle_note):''}</dd>\n  ${d.program?`<dt>운영</dt><dd>${esc(d.program)}</dd>`:''}\n  <dt>참여</dt><dd>${esc(d.join)}</dd>",
  "<dl><dt>Price</dt><dd>${esc(d.price)}</dd>\n  <dt>Paddles</dt><dd>${esc(d.paddle_t)}</dd>\n  ${d.program?`<dt>Program</dt><dd>${esc(d.program)}</dd>`:''}\n  <dt>Book</dt><dd>${esc(d.join)}</dd>"),
 ('<div class="links"><a href="${naver(d)}" target="_blank" rel="noopener">네이버 지도에서 보기</a><a href="${esc(d.gmap)}" target="_blank" rel="noopener">구글 지도에서 보기</a></div>', '<div class="links"><a href="courts/${esc(d.id)}.html">Details</a><a href="${esc(d.gmap)}" target="_blank" rel="noopener">Open in Google Maps</a><a href="${naver(d)}" target="_blank" rel="noopener">Open in Naver Map</a></div>'),
 ('<div class="src">출처: ${d.src.map(esc).join(\', \')}</div>', ''),
 ("`${vis.length}곳 표시 중 (전체 ${DATA.length}곳)`", "`Showing ${vis.length} of ${DATA.length}`"),
 ("'<div class=\"empty\">조건에 맞는 곳이 없어요. 필터를 줄여 보세요.<br><button type=\"button\" id=\"reset2\">Reset filters</button></div>'", "'<div class=\"empty\">No matches. Try fewer filters.<br><button type=\"button\" id=\"reset2\">Reset filters</button></div>'"),
 ("d.region==='서울'?13:11", "d.region==='Seoul'?13:11"),
]
for a, b in reps: t = must(t, a, b)
t = t.replace('<section class="notes" hidden data-ko>', '<section class="notes"><div><h2>How to read this map</h2><ul><li>Blue pins with a yellow ring are private courts (rental, open play, lessons).</li><li>Green pins are public courts run by the city or district.</li><li>"Free paddles" is shown only where the venue says so.</li></ul></div><div><h2>Please check before you go</h2><p>Information as of ' + UPDATED_EN + '. Pins are approximate. Prices and hours change often, so open the court page or Naver Map before visiting.</p></div><div><h2>New to playing in Korea?</h2><p>Read the <a href="guide/visitors.html">visitor guide</a> for open play, paddle rental, booking tips and useful Korean phrases.</p></div></section><section hidden>', 1)
t = t.replace('__DATA__', json.dumps(ED, ensure_ascii=False, separators=(',', ':'))).replace('__PROV__', PROV).replace('__SEOUL__', SEOUL)
wfile('en/index.html', t); PAGES.append(('en/', ''))

# ---------- assets, seo files ----------
os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
shutil.copy(os.path.join(ROOT, 'site.css'), os.path.join(OUT, 'assets/site.css'))
open(os.path.join(OUT, '.nojekyll'), 'w').write('')
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\n' + (f'Sitemap: {SITE_URL}/sitemap.xml\n' if SITE_URL else ''))
if SITE_URL:
    urls = sorted(set(p for p, _ in PAGES))
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE_URL}/{u}</loc><lastmod>2026-12-08</lastmod></url>\n' for u in urls) + '</urlset>\n')
print('pages', len(set(p for p, _ in PAGES)))
