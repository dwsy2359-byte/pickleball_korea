"""Build the bilingual pickleball site into ../site.
SITE_URL: set your domain (e.g. https://pickle-lab.kr) to add canonical, hreflang and sitemap.xml."""
import json, os, re, shutil, html
from en_data import EN, EN_REGION, CLUB_EN, CLUB_PROG_EN, EXTRA_EN

SITE_URL = 'https://playpickleballkorea.com'   # <- 도메인을 사면 여기를 바꾸세요 (끝에 / 없이)
# 카카오맵 JavaScript 키 (공개용 키, Kakao Developers에 등록한 도메인에서만 동작). 비우면 예전 지도(Leaflet)로 돌아가요.
KAKAO_JS_KEY = 'fffe1fbdfbca12f4692c580c6760b1c7'
# 영어 지도도 카카오맵으로 (배경 글자는 한글, 지하철역 이름은 영어 라벨을 덧붙임). False면 영어 지도만 예전 지도로.
KAKAO_EN = True
NAVER_VERIFY = '4c1608b15309fc3f954081522a1dd95c2237c14c'   # 네이버 서치어드바이저 소유확인 (모든 페이지 head)
GA_ID = 'G-FFDBVMX7G6'   # Google 애널리틱스 4 측정 ID (G-로 시작). 비우면 GA 태그를 넣지 않는다
ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = ROOT
OUT = os.path.dirname(ROOT)

L = json.load(open(os.path.join(BASE, 'data.json')))
# 정보 기준일 = data.json에서 가장 최근 "checked" 날짜 (손으로 바꾸지 않아도 됨)
_y, _m, _dd = map(int, max(d['checked'] for d in L).split('-'))
UPDATED_KO = f'{_y}년 {_m}월 {_dd}일'
UPDATED_EN = f"{['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][_m - 1]} {_dd}, {_y}"
PLACES = [d for d in L if d['kind'] != 'club']
for _d in L:  # a club's venue must be a court or public place
    for _v in ([_d['venue']] if isinstance(_d.get('venue'), str) else _d.get('venue') or []):
        assert _d['kind'] == 'club' and any(x['id'] == _v and x['kind'] != 'club' for x in L), (_d['id'], _v)
assert set(d['id'] for d in PLACES) == set(EN), set(d['id'] for d in PLACES) ^ set(EN)
EXTRA = ('foreign', 'surface', 'space')
for d in L:  # every visitor/surface/space note needs its English line
    ks = {k for k in EXTRA if d.get(k)}
    assert ks == set(EXTRA_EN.get(d['id'], {})), (d['id'], ks)
GUEST_CLUBS = [d for d in L if d['kind'] == 'club' and d.get('guest')]
assert {d['id'] for d in GUEST_CLUBS} == set(CLUB_PROG_EN) and set(CLUB_PROG_EN) <= set(CLUB_EN), {d['id'] for d in GUEST_CLUBS} ^ set(CLUB_PROG_EN)
assert all(d['region'] in EN_REGION for d in GUEST_CLUBS)
e = html.escape
# last checked date (latest dated source) on every place, added date only on places added after launch
DATE = re.compile(r'\d{4}-\d\d-\d\d$')
for d in L:
    assert DATE.match(d.get('checked', '')), ('checked', d['id'])
    assert not d.get('added') or DATE.match(d['added']), ('added', d['id'])
BYID = {d['id']: d for d in L}
# change log shown on the updates page: newest first, every entry needs Korean and English text
CHANGES = sorted(json.load(open(os.path.join(BASE, 'changes.json'))), key=lambda c: c['date'], reverse=True)
for c in CHANGES:
    assert DATE.match(c['date']) and c['ko'] and c['en'] and all(i in BYID for i in c['ids']), c
# regular schedules (open play, tournaments, recruiting). Pages and calendar files are made only when this has entries
EVENTS = json.load(open(os.path.join(BASE, 'events.json')))
# 오픈플레이 모집판 설정 (supabase 주소와 publishable 키, 모집판 코트). OP_CONFIG 환경 변수로 다른 파일을 쓸 수 있다 (로컬 시험용)
OPC = json.load(open(os.environ.get('OP_CONFIG') or os.path.join(BASE, 'openplay.json')))
assert not re.search(r'secret|service_role', OPC.get('publishable_key', ''), re.I), 'publishable 키만 넣을 것'
assert OPC.get('publishable_key', '') == '' or OPC['publishable_key'].startswith('sb_publishable_') or OPC['publishable_key'].startswith('eyJ'), 'publishable 키 모양이 아님'
OP_COURTS = OPC.get('courts', {})
OP_URL, OP_KEY = OPC.get('supabase_url', '').rstrip('/'), OPC.get('publishable_key', '')
# live: true인 코트는 Supabase 주소와 키가 채워지면 sample(예시 화면)과 demo 표시를 끄고 실제 모집판이 된다.
# 비어 있는 동안은 sample 예시 화면을 그대로 보여 준다 (2026-12-16 피클존, 코치님 허락)
# 예시 관리 화면(openplay/admin-sample.html)은 live로 sample이 꺼진 코트도 예시 값을 쓰므로 미리 복사해 둔다
OP_SAMPLES = {i: {k: v for k, v in c['sample'].items() if not k.startswith('_')} for i, c in OP_COURTS.items() if c.get('sample')}
if OP_URL and OP_KEY:
    for _c in OP_COURTS.values():
        if _c.get('live'):
            _c.pop('sample', None); _c['demo'] = False
KO_REGIONS = ['서울', '경기', '인천', '부산', '대구', '대전', '광주', '울산', '세종', '강원', '충북', '충남', '전북', '전남', '경북', '경남', '제주']
EV_TYPES = {'tournament': ('대회', 'Tournaments'), 'openplay': ('오픈플레이', 'Open play'), 'class': ('레슨, 원데이 클래스', 'Lessons, one-day classes'), 'recruit': ('모집', 'Recruiting')}
_EVT = re.compile(r'\d{4}-\d\d-\d\d(T\d\d:\d\d)?$')  # date only = all-day event
for v in EVENTS:
    assert v['type'] in EV_TYPES and (not v.get('place') or v['place'] in BYID), v
    assert _EVT.match(v['start']) and _EVT.match(v['end']) and ('T' in v['start']) == ('T' in v['end']) and v['start'] <= v['end'], v
    assert v['ko'] and v['en'] and v.get('src') and v.get('url') and DATE.match(v.get('checked', '')), v
    assert re.match(r'\d{4}-\d\d-\d\dT\d\d:\d\d$', v['reg_start']) and re.match(r'\d{4}-\d\d-\d\dT\d\d:\d\d$', v['reg_end']), v
    # a place from data.json, or its own pin (lat, lng, region, where_ko/where_en and where the coordinates came from)
    assert v.get('place') or (v.get('lat') and v.get('lng') and v.get('region') in KO_REGIONS and v.get('where_ko') and v.get('where_en') and v.get('geo_src')), v
assert len({v['id'] for v in EVENTS}) == len(EVENTS)
# update date = the build date (Korea time). Events that ended before it are dropped, and only events starting
# within one year of it are shown (schedule page, calendar files and map). The browser also hides events that end later on.
from datetime import datetime as _dt, timedelta as _td, timezone as _tz
TODAY_KST = (_dt.now(_tz.utc) + _td(hours=9)).strftime('%Y-%m-%d')
EV_UNTIL = (_dt.strptime(TODAY_KST, '%Y-%m-%d') + _td(days=365)).strftime('%Y-%m-%d')
EVENTS = sorted((v for v in EVENTS if v['end'][:10] >= TODAY_KST and v['start'][:10] <= EV_UNTIL), key=lambda v: v['start'])
# the schedule page, its month calendar and the .ics feeds are tournaments only; classes show only on the map under lessons
# (owner 2026-12-10: never put classes with tournaments)
SCHED = [v for v in EVENTS if v['type'] != 'class']
SITE_DATE = max([d['checked'] for d in L] + [d.get('added') or '' for d in L] + [c['date'] for c in CHANGES])
def kdate(s): y, m, d = s.split('-'); return f'{y}년 {int(m)}월 {int(d)}일'
def edate(s):
    y, m, d = s.split('-')
    return ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][int(m) - 1] + f' {int(d)}, {y}'
def ldate(lang, s): return kdate(s) if lang == 'ko' else edate(s)
def km(a, b):
    from math import radians, sin, cos, asin, sqrt
    p1, p2, dl, dn = radians(a['lat']), radians(b['lat']), radians(b['lat'] - a['lat']), radians(b['lng'] - a['lng'])
    return 2 * 6371 * asin(sqrt(sin(dl / 2) ** 2 + cos(p1) * cos(p2) * sin(dn / 2) ** 2))

def split_price(p):
    if '1인:' in p and '/ 코트:' in p:
        a, b = p.split('/ 코트:', 1)
        return a.replace('1인:', '').strip(), b.strip()
    return '', p.strip()

# phone numbers are never shown in club text (owner 2026-12-11: public channels only)
PHONE_RE = re.compile(r'\s*\([^()]*?(?:0\d{1,2}[-.\s]?\d{3,4}[-.\s]?\d{4})[^()]*\)|\s*0\d{1,2}[-.\s]?\d{3,4}[-.\s]?\d{4}')
def no_phone(s):
    s = PHONE_RE.sub('', s or '')
    return re.sub(r'\s{2,}', ' ', re.sub(r'\s+([,)])', r'\1', s)).strip(' ,/')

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
LASTMOD = {}  # rel path -> date for sitemap (court pages use their checked date)

KO_NAV = [('', '지도'), ('courts/', '코트 목록'), ('guide/solo.html', '오픈플레이'), ('updates.html', '새 소식'), ('contact.html', '제보/제휴')]
EN_NAV = [('en/', 'Map'), ('en/courts/', 'Courts'), ('en/guide/lessons.html', 'Lessons'), ('en/guide/visitors.html', 'Visitor guide'), ('en/updates.html', "What's new"), ('en/contact.html', 'Contact')]
if SCHED:
    KO_NAV.insert(2, ('schedule.html', '대회 일정')); EN_NAV.insert(2, ('en/schedule.html', 'Tournaments'))

def rel(depth, target):
    return '../' * depth + target if target else ('../' * depth or './')

VIS = {'ko': '누적 방문자 <b></b>명', 'en': '<b></b> visitors so far'}
IG_URL = 'https://www.instagram.com/pickle.lab.korea/'
IG = '<a href="' + IG_URL + '" rel="noopener">@pickle.lab.korea</a>'
KAKAO_URL = 'https://open.kakao.com/o/sFnSYM0i'
EMAIL = 'pickle_lab@naver.com'
KAKAO = {'ko': f'<a href="{KAKAO_URL}" target="_blank" rel="noopener">카카오톡 오픈채팅</a>', 'en': f'<a href="{KAKAO_URL}" target="_blank" rel="noopener">KakaoTalk open chat</a>'}
MAIL = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'
YEAR = SITE_DATE[:4]

IGDM = {'ko': f'<a href="{IG_URL}" target="_blank" rel="noopener">인스타그램 DM</a>', 'en': f'<a href="{IG_URL}" target="_blank" rel="noopener">Instagram DM</a>'}

def foot(lang, depth):
    # footer HTML for every page: date, contact, copyright, home screen button
    c = rel(depth, 'contact.html' if lang == 'ko' else 'en/contact.html')
    if lang == 'ko':
        return (f'<p>정보 기준일 {UPDATED_KO}. 요금과 운영 시간은 바뀔 수 있어요. 방문 전에 예약 페이지를 꼭 확인하세요.</p>'
                f'<p class="contact">제보와 문의: {KAKAO["ko"]} | 인스타그램 {IG} | <a href="{c}#partner">제휴 문의</a></p>'
                f'<p class="links">지역별: <a href="{rel(depth, "region/seoul.html")}">서울</a> | <a href="{rel(depth, "region/gyeonggi.html")}">경기</a> | <a href="{rel(depth, "region/incheon.html")}">인천</a></p>'
                f'<p class="install" id="install" hidden><button type="button" hidden>홈 화면에 추가</button><span class="ios" hidden>아이폰: 사파리 아래 공유 버튼을 누르고 \'홈 화면에 추가\'를 고르세요.</span></p>'
                f'<p class="rights">© {YEAR} pickle_lab. 직접 조사하고 정리한 정보예요. 출처를 밝힌 짧은 인용은 괜찮지만, 목록과 지도 정보를 통째로 옮기거나 자동으로 수집하는 것은 허락 없이 할 수 없어요.</p>'
                f'<p class="legal"><a href="{c}#rights">이용 안내</a> <a href="{rel(depth, "privacy.html")}">개인정보처리방침</a> <a href="{rel(depth, "about.html")}">소개</a></p>')
    return (f'<p>Information as of {UPDATED_EN}. Prices and hours change often, so check the booking page before you go.</p>'
            f'<p class="contact">Reports and questions: Instagram {IG} | {KAKAO["en"]} | <a href="{c}#partner">Partnerships</a></p>'
            f'<p class="links">New to playing in Korea? <a href="{rel(depth, "en/guide/visitors.html")}">Visitor guide</a> | <a href="{rel(depth, "en/guide/lessons.html")}">Lessons</a> | <a href="{rel(depth, "en/guide/seoul.html")}">Seoul by neighborhood</a> | <a href="{rel(depth, "en/guide/outside-seoul.html")}">Busan, Jeju and other cities</a></p>'
            f'<p class="install" id="install" hidden><button type="button" hidden>Add to home screen</button><span class="ios" hidden>iPhone: tap the Share button in Safari, then "Add to Home Screen".</span></p>'
            f'<p class="rights">© {YEAR} pickle_lab. We research and compile this information ourselves. Short quotes with a link back are welcome. Copying the lists or map data in bulk, or collecting them automatically, is not allowed without permission.</p>'
            f'<p class="legal"><a href="{c}#rights">Terms</a> <a href="{rel(depth, "en/privacy.html")}">Privacy</a> <a href="{rel(depth, "en/about.html")}">About</a></p>')

def ga_tag():
    # Google Analytics 4 (gtag.js). 지도 페이지와 일반 페이지 head에 head_common으로 들어간다
    if not GA_ID:
        return ''
    assert re.fullmatch(r'G-[A-Z0-9]+', GA_ID), GA_ID
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script>")

def head_common(lang, depth):
    # app manifest, icons and the shared script (favorites, install, offline cache)
    m = rel(depth, 'manifest.webmanifest' if lang == 'ko' else 'en/manifest.webmanifest')
    return ga_tag() + f'<meta name="naver-site-verification" content="{NAVER_VERIFY}">' + (f'<link rel="manifest" href="{m}"><meta name="theme-color" content="#24478f">'
            f'<link rel="icon" type="image/png" sizes="48x48" href="{rel(depth, "assets/icons/favicon-48.png")}">'
            f'<link rel="icon" type="image/png" sizes="192x192" href="{rel(depth, "assets/icons/icon-192.png")}">'
            f'<link rel="apple-touch-icon" href="{rel(depth, "assets/icons/apple-touch-icon.png")}">'
            f'<meta name="apple-mobile-web-app-title" content="pickle_lab">'
            f'<script src="{rel(depth, "assets/site.js")}" defer></script>')

def topbar(lang, depth, path, alt):
    nav = KO_NAV if lang == 'ko' else EN_NAV
    # the first menu item opens the map screen (#map), not the first screen: the logo goes to the first screen.
    # On the map page itself the script marks it current only while the map screen is shown (owner 2026-12-17)
    home = nav[0][0]
    links = ''.join(f'<a href="{rel(depth, t)}#map" data-mapnav>{e(n)}</a>' if t == home else
                    f'<a href="{rel(depth, t)}"{" aria-current=page" if t == path else ""}>{e(n)}</a>' for t, n in nav)
    other = '<a class="lang" href="%s" hreflang="%s">%s</a>' % (rel(depth, alt), 'en' if lang == 'ko' else 'ko', 'English' if lang == 'ko' else '한국어')
    return f'<header class="bar"><a class="brand" href="{rel(depth, nav[0][0])}">pickle_lab</a><nav>{links}</nav>{other}</header>'

# link preview picture (KakaoTalk and others, owner 2026-12-17): one 1200x630 image per page type, made by tools/make_og.js
def og_image(path):
    p = path
    if p.startswith('en/'): k = 'en'
    elif p == '': k = 'home'
    elif p == 'guide/solo.html' or p.startswith('openplay/'): k = 'openplay'
    elif p == 'schedule.html' or p.startswith('events/'): k = 'events'
    elif p.startswith('clubs/'): k = 'clubs'
    elif p == 'guide/lessons.html': k = 'lessons'
    elif p.startswith(('courts/', 'region/')) or p == 'guide/paddle.html': k = 'courts'
    else: k = 'home'
    assert os.path.exists(os.path.join(ROOT, 'og', k + '.png')), k
    return (f'<meta property="og:image" content="{SITE_URL}/assets/og/{k}.png">'
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">')

def head_links(lang, path, alt, pair=True):
    h = ''
    if SITE_URL:
        h += f'<link rel="canonical" href="{SITE_URL}/{path}">'
        ko_p, en_p = (path, alt) if lang == 'ko' else (alt, path)
        if pair: h += f'<link rel="alternate" hreflang="ko" href="{SITE_URL}/{ko_p}"><link rel="alternate" hreflang="en" href="{SITE_URL}/{en_p}"><link rel="alternate" hreflang="x-default" href="{SITE_URL}/{ko_p}">'
        h += f'<meta property="og:url" content="{SITE_URL}/{path}">' + og_image(path)
    return h

WARN = []  # printed at the end of the build: search result title/description limits (warnings, the build still runs)
def meta_check(path, title, desc):
    if len(title) > 60: WARN.append(f'title {len(title)}자 > 60: /{path}')
    if len(desc) > 155: WARN.append(f'description {len(desc)}자 > 155: /{path}')
    if '확인 필요' in desc or 'not confirmed' in desc.lower(): WARN.append(f'description에 확인 필요: /{path}')

NOINDEX = set()  # pages with robots noindex: left out of the sitemap
def shell(lang, depth, path, alt, title, desc, body, jsonld=None, pair=True, lastmod=None, noindex=False):
    meta_check(path, title, desc)
    head_extra = ('<meta name="robots" content="noindex">' if noindex else '') + head_links(lang, path, alt, pair) + head_common(lang, depth)
    if noindex: NOINDEX.add(path)
    LASTMOD[path] = lastmod or SITE_DATE
    if jsonld:
        head_extra += '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + '</script>'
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
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2866912670360412" crossorigin="anonymous"></script>
</head>
<body>
{topbar(lang, depth, path, alt)}
<main class="page">
{body}
<!-- AD SLOT: 광고 단위 코드를 여기에 -->
</main>
<footer class="foot">{foot(lang, depth)}</footer>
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
    rows.append(('마지막 확인일', kdate(d['checked']) + ' (출처를 마지막으로 확인한 날)'))
    return rows

def facts_en(d):
    n, area, addr, io, courts, solo, court, paddle, prog, join = EN[d['id']]
    x = EXTRA_EN.get(d['id'], {})
    rows = [('Area', area), ('Address', addr), ('Indoor / outdoor', io), ('Courts', courts),
            ('Surface', x.get('surface') or 'Not confirmed'), ('Ceiling and space', x.get('space') or 'Not confirmed')]
    if d['kind'] == 'court': rows.append(('Solo (per person)', solo))
    rows += [('Court rental' if d['kind'] == 'court' else 'Fee', court), ('Paddles', paddle), ('Program', prog), ('How to book', join),
             ('Booking as a visitor', x.get('foreign') or 'Not confirmed'), ('Last checked', edate(d['checked']) + ' (when we last checked the sources)')]
    return rows

def table(rows):
    def cell(v):
        cls = ' class="unk"' if ('확인 필요' in v or 'not confirmed' in v.lower()) else ''
        return f'<td{cls}>{e(v)}</td>'
    return '<table class="facts">' + ''.join(f'<tr><th scope="row">{e(k)}</th>{cell(v)}</tr>' for k, v in rows if v) + '</table>'

def nearby(lang, d, depth_prefix):
    # the six closest courts by straight-line distance, any region
    near = sorted((x for x in PLACES if x['id'] != d['id']), key=lambda x: km(d, x))[:6]
    h = '가까운 코트' if lang == 'ko' else 'Nearby courts'
    name = (lambda x: x['name']) if lang == 'ko' else (lambda x: EN[x['id']][0])
    kind = {'court': '피클볼장', 'public': '공공 코트'} if lang == 'ko' else {'court': 'Private court', 'public': 'Public court'}
    def dist(x):
        k = km(d, x); return (f'{k:.1f}' if k < 10 else f'{k:.0f}') + ' km'
    note = '직선거리 기준이에요.' if lang == 'ko' else 'Straight-line distance.'
    more = ''
    if lang == 'ko' and d['region'] in REGION_PAGES:
        more = f' <a href="../region/{REGION_PAGES[d["region"]]}.html">{e(d["region"])} 코트와 모임 전체 보기</a>'
    return (f'<section><h2>{h}</h2><ul class="cards">' + ''.join(f'<li><a href="{x["id"]}.html"><b>{e(name(x))}</b><span>{kind[x["kind"]]} | {dist(x)}</span></a></li>' for x in near)
            + f'</ul><p class="small">{note}{more}</p></section>')

REGION_PAGES = {'서울': 'seoul', '경기': 'gyeonggi', '인천': 'incheon'}

def page_date(d):  # sitemap date of a court page: last check, addition or logged change
    return max([d['checked'], d.get('added') or ''] + [c['date'] for c in CHANGES if d['id'] in c['ids']])

def fav_btn(lang, i):
    on, off = ('★ 자주 가는 곳에 저장됨', '☆ 자주 가는 곳에 저장') if lang == 'ko' else ('★ Saved to my courts', '☆ Save to my courts')
    return f'<button class="btn ghost fav" type="button" data-fav="{i}" data-on="{on}" data-off="{off}" aria-pressed="false" hidden>{off}</button>'

def report(lang, d):
    up = '../updates.html' if lang == 'ko' else '../updates.html'
    if lang == 'ko':
        return (f'<section class="report"><h2>정보가 바뀌었나요?</h2><p>요금, 운영 시간, 예약 방법이 달라졌거나 틀린 곳이 있으면 알려 주세요. 확인한 뒤 고치고 <a href="{up}">새 소식</a>에 반영 내역을 올려요.</p>'
                f'<p class="btns"><a class="btn" href="{KAKAO_URL}" target="_blank" rel="noopener">카카오톡 오픈채팅으로 제보</a><a class="btn ghost" href="{IG_URL}" target="_blank" rel="noopener">인스타그램 DM으로 제보</a></p></section>')
    return (f'<section class="report"><h2>Something changed?</h2><p>If a price, opening hours or the booking method is different, tell us. We check it, fix the page and list the change on <a href="{up}">What\'s new</a>.</p>'
            f'<p class="btns"><a class="btn" href="{IG_URL}" target="_blank" rel="noopener">Send an Instagram DM</a><a class="btn ghost" href="{KAKAO_URL}" target="_blank" rel="noopener">KakaoTalk open chat</a></p></section>')

def jsonld(d, lang):
    ko = lang == 'ko'; n = EN[d['id']]
    pre = '' if ko else 'en/'
    url = f"{SITE_URL}/{pre}courts/{d['id']}.html"
    addr = {"@type": "PostalAddress", "streetAddress": d['addr'] if ko else n[2], "addressRegion": d['region'] if ko else EN_REGION[d['region']], "addressCountry": "KR"}
    if ko: addr['addressLocality'] = d['gu']
    j = {"@context": "https://schema.org", "@type": "SportsActivityLocation", "name": d['name'] if ko else n[0], "address": addr,
         "geo": {"@type": "GeoCoordinates", "latitude": d['lat'], "longitude": d['lng']}, "hasMap": gmap(d), "sport": "Pickleball", "url": url}
    if ko: solo, court = split_price(d['price'])
    else: solo, court = (n[5] if d['kind'] == 'court' else ''), n[6]
    pr = ', '.join(v for v in (solo, court) if v and not unk_v(v))
    if pr and len(pr) <= 100: j['priceRange'] = pr
    b = book_link(d, lang)
    if b[3]: j['potentialAction'] = {"@type": "ReserveAction", "target": {"@type": "EntryPoint", "urlTemplate": b[0]}}
    crumbs = [('홈' if ko else 'Home', f"{SITE_URL}/{pre}"), ('코트 목록' if ko else 'Courts', f"{SITE_URL}/{pre}courts/"), (j['name'], url)]
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList",
          "itemListElement": [{"@type": "ListItem", "position": k + 1, "name": nm, "item": u} for k, (nm, u) in enumerate(crumbs)]}
    return [j, bc]

def venue_clubs(d, lang):  # clubs that list this place as their venue, or sit within about 60 m of it with no venue given
    def at(c):
        v = c.get('venue')
        if v: return d['id'] in ([v] if isinstance(v, str) else v)
        return abs(c['lat'] - d['lat']) < 0.0006 and abs(c['lng'] - d['lng']) < 0.0007
    cs = [c for c in L if c['kind'] == 'club' and at(c) and (lang == 'ko' or c.get('guest'))]
    if not cs: return ''
    if lang == 'ko':
        li = ''.join(f'<li><a href="../clubs/{c["id"]}.html"><b>{e(c["name"])}</b></a>{(" | " + e(no_phone(c["program"]))) if c.get("program") else ""}<br>참여: {e(no_phone(c["join"]))}</li>' for c in cs)
        return f'<section><h2>이 구장을 쓰는 클럽</h2><ul>{li}</ul></section>'
    li = ''.join(f'<li><a href="../clubs/{c["id"]}.html"><b>{e(CLUB_EN[c["id"]][0])}</b></a> | {e(no_phone(CLUB_PROG_EN[c["id"]]))}<br>How to join: {e(no_phone(CLUB_EN[c["id"]][5]))}</li>' for c in cs)
    return f'<section><h2>Clubs that play here</h2><ul>{li}</ul></section>'

# court page layout (2026-12-11): colour header, tags, price box, opening days, facility grid, how to book,
# how to get there, nearby courts in a row, and a fixed action bar on phones
ICON = {
 'door': '<path d="M4 21h16M6 21V4h12v17"/><circle cx="14.5" cy="12.5" r=".8"/>',
 'courts': '<rect x="3" y="5" width="18" height="14" rx="1.5"/><path d="M12 5v14M3 12h18"/>',
 'floor': '<path d="M3 17 9 7h12l-6 10H3ZM8 17l6-10"/>',
 'height': '<path d="M12 3v18M8 7l4-4 4 4M8 17l4 4 4-4"/>',
 'paddle': '<ellipse cx="10" cy="9" rx="6" ry="6.5"/><path d="m14 14 6 6"/>',
 'car': '<path d="M5 16h14M6 16l1.5-5h9L18 16M6 16v3M18 16v3"/><circle cx="8.5" cy="13.5" r=".6"/><circle cx="15.5" cy="13.5" r=".6"/>',
 'phone': '<rect x="7" y="3" width="10" height="18" rx="2.5"/><path d="M11 18h2"/>',
 'key': '<circle cx="8" cy="15" r="4"/><path d="m11 12 8-8M16 7l2 2"/>',
 'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.5 3.5 5.5 3.5 9s-1 6.5-3.5 9c-2.5-2.5-3.5-5.5-3.5-9S9.5 5.5 12 3Z"/>',
}
def ico(k): return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg>'
COURT_SVG = '<svg class="lines" viewBox="0 0 100 56" fill="none" stroke="#fff" stroke-width="2" aria-hidden="true"><rect x="2" y="2" width="96" height="52"/><path d="M50 2v52M35 2v52M65 2v52M2 28h33M65 28h33"/></svg>'
_DOMAIN = re.compile(r'(?:[a-z0-9-]+\.)+(?:com|co\.kr|kr|net|io|me|club)(?:/[^\s,()]*)?', re.I)
def unk_v(v): return (not v) or '확인 필요' in v or 'not confirmed' in v.lower()
# 오픈플레이 신청 화면 바로가기. 주소는 data.json의 join/naver에 적힌 것만 쓴다. None이면 data.json의 naver(없으면 네이버 지도 검색).
SOLO_LINK = {
    'plab_morerally': ('https://pickleball.plabfootball.com/', '플랩에서 신청하기', 'Sign up on PLAB'),
    'picklezone': (None, '네이버 지도에서 예약 보기', 'Book via Naver Map'),
    'spomotive': ('https://reserve.spomotive.com/', '예약 사이트에서 신청하기', 'Book on the SPOMOTIVE site'),
    'picklehere': ('https://picklenow.club', '피클나우에서 신청하기', 'Book on PickleNow'),
    'picklist': ('https://open.kakao.com/o/p8Oi7Lqi', '오픈채팅에서 신청하기', 'Join via KakaoTalk open chat'),
    'p316': ('https://open.kakao.com/o/gjo9nTNi', '오픈채팅에서 신청하기', 'Join via KakaoTalk open chat'),
}
def _op(d):  # 오픈플레이 판정은 여기 한 곳: 신청 방법이 확인되어 SOLO_LINK에 있는 코트만 (2026-12-18 소유자). 지도, 홈 숫자, 코트 페이지 태그, 오픈플레이 페이지가 모두 이걸 따른다
    return d['kind'] == 'court' and d['id'] in SOLO_LINK

def book_link(d, lang):
    """main button: a booking address written in the data, else Naver booking, else the how-to-book section.
    Returns (url, label, external, is_booking): is_booking is False for chat or phone-first websites."""
    T = (lambda a, b: a) if lang == 'ko' else (lambda a, b: b)
    m = _DOMAIN.search(d['join']); nvb = d['join'].find('네이버 예약')
    if m and (nvb < 0 or m.start() < nvb):
        u = m.group(0)
        if re.match(r'(open|pf)\.kakao\.com', u, re.I): return ('https://' + u, T('카카오톡으로 문의', 'Message on KakaoTalk'), True, False)
        if '전화' in d['join']: return ('https://' + u, T('홈페이지 열기', 'Open website'), True, False)
        return ('https://' + u, T('예약 페이지 열기', 'Open booking page'), True, True)
    if nvb >= 0: return (naver(d), T('네이버 지도에서 예약', 'Book on Naver Map'), True, True)
    return ('#join', T('참여 방법 보기', 'How to book'), False, False)

# nearest_station in data.json (optional): {name_ko, name_en, line, line_en, exit, walk_min, verified}
# shown only when verified is true; each missing value drops its part, no name hides the line
STATION_KEYS = {'name_ko', 'name_en', 'line', 'line_en', 'exit', 'walk_min', 'verified'}
for _d in L:
    if 'nearest_station' in _d:
        assert isinstance(_d['nearest_station'], dict) and set(_d['nearest_station']) <= STATION_KEYS, ('nearest_station', _d['id'])
def station_line(d, lang):
    st = d.get('nearest_station') or {}
    if st.get('verified') is not True: return ''
    ko = lang == 'ko'
    name = st.get('name_ko') if ko else st.get('name_en')
    if not name: return ''
    line = str(st.get('line') or '') if ko else str(st.get('line_en') or st.get('line') or '')
    if line.isdigit(): line = f'{line}호선' if ko else f'Line {line}'
    ex, wm = str(st.get('exit') or ''), st.get('walk_min')
    if ko:
        bits = [name + (f' ({line})' if line else '')] + ([f'{ex}번 출구'] if ex else []) + ([f'도보 {wm}분'] if wm else [])
        return f'<p class="stn"><b>가까운 역</b> {e(", ".join(bits))}</p>'
    bits = [name + (f' ({line})' if line else '')] + ([f'Exit {ex}'] if ex else []) + ([f'{wm} min walk'] if wm else [])
    return f'<p class="stn"><b>Nearest station</b> {e(", ".join(bits))}</p>'

def op_live(i):   # 실제 모집판이 열린 코트 (box 켜짐, 예시 아님, Supabase 설정 있음)
    return bool(OP_COURTS.get(i, {}).get('box') and not OP_COURTS[i].get('sample') and OP_URL and OP_KEY)

def op_note(lang, i):   # 코트별 한 줄 안내 (피클존: 네이버 직접 예약은 바로 반영 안 됨)
    n = OP_COURTS.get(i, {}).get('ext_note') or {}
    return n.get(lang, '')

def op_box(lang, i):
    # '이번 주 오픈플레이' 칸: 다음 3개 일정, 인원과 남/여 수, 신청 버튼 (닉네임과 계좌는 넣지 않음). site.js가 공개 view에서 채운다
    if not op_live(i): return ''
    ko = lang == 'ko'; nt = op_note(lang, i)
    return (f'<section class="opbox" data-op-box="{i}" data-op-url="{e(OP_URL)}" data-op-key="{e(OP_KEY)}" data-lang="{lang}" hidden>'
            f'<h2>{"이번 주 오픈플레이" if ko else "Open play this week"}</h2><ul class="opbox-l"></ul>'
            + (f'<p class="small">{e(nt)}</p>' if nt else '') +
            f'<a class="btn sm" href="../openplay/{i}.html">{"신청하기" if ko else "Sign up"}</a></section>')

# 코트 연락처 버튼 (전화, 카카오톡 오픈채팅/채널, 인스타그램), 2026-12-16 소유자 요청.
# 처음 값: data.json의 "contact" ({phone, kakao, instagram})가 있으면 그것, 없으면 참여 방법(join) 글에 적힌 값.
# 모집판이 열린 코트는 운영자가 관리 화면에서 고친 값(op_courts.contact_*, null이면 이 기본값)이 있으면 site.js와 op.js가 그 값으로 바꿔 그린다.
CT_KEYS = {'phone', 'kakao', 'instagram'}
CT_PHONE = re.compile(r'\b0\d{1,3}-\d{3,4}-\d{4}\b')
for _d in L:
    if 'contact' in _d:
        assert isinstance(_d['contact'], dict) and set(_d['contact']) <= CT_KEYS, ('contact', _d['id'])
# 광고(제휴) 핀: data.json 장소에 "promo": "YYYY-MM-DD" (광고 마지막 날, 한국 시간)를 넣으면 그날까지 지도 핀이 크고 금색 테두리가 되고,
# 이름표와 팝업에 '광고' 표시가 붙는다. 날짜가 지나면 페이지가 알아서 보통 핀으로 돌린다. 계약한 곳만 넣을 것.
for _d in L:
    if 'promo' in _d:
        assert isinstance(_d['promo'], str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', _d['promo']), ('promo', _d['id'])
def contact_of(i):
    d = BYID.get(i) or OP_COURTS.get(i) or {}
    if d.get('kind') == 'club': return {}   # 클럽 페이지는 공개 채널만, 전화번호 없음 (2026-12-11)
    if 'contact' in d: return {k: v for k, v in d['contact'].items() if v}
    j, c = d.get('join') or '', {}
    m = CT_PHONE.search(j)
    if m: c['phone'] = m.group(0)
    m = re.search(r'(?:open\.kakao\.com/o/|pf\.kakao\.com/)[A-Za-z0-9_]+', j)
    if m: c['kakao'] = 'https://' + m.group(0)
    m = re.search(r'@([A-Za-z0-9_.]{2,30})', j) if '인스타' in j else None
    if m: c['instagram'] = m.group(1).rstrip('.')
    return c
def ct_btns(lang, c):   # site.js, op.js의 ctBtns와 같은 모양
    ko = lang == 'ko'; out = []
    if c.get('phone'): out.append(f'<a class="btn sm ghost" href="tel:{re.sub(r"[^0-9]", "", c["phone"])}">{"전화" if ko else "Call"} {e(c["phone"])}</a>')
    if c.get('kakao'):
        lb = ('카카오톡 오픈채팅' if ko else 'KakaoTalk open chat') if 'open.kakao' in c['kakao'] else ('카카오톡 채널' if ko else 'KakaoTalk channel')
        out.append(f'<a class="btn sm ghost" href="{e(c["kakao"])}" target="_blank" rel="noopener">{lb}</a>')
    if c.get('instagram'): out.append(f'<a class="btn sm ghost" href="https://www.instagram.com/{e(c["instagram"])}/" target="_blank" rel="noopener">{"인스타그램" if ko else "Instagram"} @{e(c["instagram"])}</a>')
    return ''.join(out)
def contact_box(lang, i, live=None, keep=False):   # keep: 기본값이 없어도 빈 칸을 숨겨 둠 (신청 화면은 op.js가 채움)
    c = contact_of(i); b = ct_btns(lang, c)
    live = op_live(i) if live is None else live
    if not b and not live and not keep: return ''
    ds = ''.join(f' data-ct-{k}="{e(c.get(k, ""))}"' for k in ('phone', 'kakao', 'instagram'))
    src = f' data-op-url="{e(OP_URL)}" data-op-key="{e(OP_KEY)}"' if live else ''
    return (f'<div class="ct" data-ct="{i}" data-lang="{lang}"{ds}{src}{"" if b else " hidden"}>'
            f'<b>{"문의" if lang == "ko" else "Contact"}</b><span class="ct-b">{b}</span></div>')

def court_body(lang, d):
    ko = lang == 'ko'; i = d['id']; x = EXTRA_EN.get(i, {}); n = EN[i]
    T = (lambda a, b: a) if ko else (lambda a, b: b)
    kind = T('피클볼장', 'Private court') if d['kind'] == 'court' else T('공공 코트', 'Public court')
    if ko: solo, court = split_price(d['price'])
    else: solo, court = (n[5] if d['kind'] == 'court' else ''), n[6]
    io, cts, area, addr = (d['inout'], d['courts'], d['region'] + ' ' + d['gu'], d['addr']) if ko else (n[3], n[4], n[1], n[2])
    # tags: only what the data says
    tags = []
    if _op(d): tags.append(('yes', T('오픈플레이', 'Open play')))
    if d['paddle'] == '무료대여': tags.append(('yes', T('패들 무료대여', 'Free paddles')))
    elif d['paddle'] in ('유료대여', '대여가능'): tags.append(('', T('패들 대여', 'Paddle rental')))
    if d.get('lesson'): tags.append(('', T('레슨', 'Lessons')))
    if d.get('unmanned'): tags.append(('warn', T('무인 운영', 'Self-service (no staff)')))
    if d.get('kphone'): tags.append(('warn', T('한국 번호 필요', 'Korean phone needed')))
    if d.get('approx'): tags.append(('warn', T('대략 위치', 'Approx. location')))
    if d.get('added'): tags.append(('new', T(kdate(d['added']) + ' 추가', 'Added ' + edate(d['added']))))
    tag_html = ''.join(f'<span class="tag {c}">{e(t)}</span>' for c, t in tags)
    # price box
    rows = ([(T('1인 요금', 'Solo (per person)'), solo)] if solo else []) + [(T('코트 대관', 'Court rental') if d['kind'] == 'court' else T('이용료', 'Fee'), court)]
    price = '<dl class="pbox">' + ''.join(
        f'<div><dt>{e(k)}</dt><dd{" class=unk" if unk_v(v) else ""}>{e(v or T("확인 필요", "Not confirmed"))}</dd></div>' for k, v in rows) + '</dl>'
    # opening days (today is marked by site.js in Korea time)
    names = list('월화수목금토일') if ko else ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    days = d.get('days') or ''
    week = '<div class="week">' + ''.join(f'<span class="{"y" if c in days else ""}">{t}</span>' for c, t in zip('월화수목금토일', names)) + '</div>'
    wnote = (T('운영하거나 모이는 요일이에요. 시간은 예약 페이지에서 확인하세요.', 'Days it opens or meets. Check times on the booking page.') if days
             else T('운영 요일은 확인 필요예요. 예약 페이지에서 날짜별 일정을 확인하세요.', 'Opening days are not confirmed. Check the booking page for dates.'))
    week += f'<p class="small">{wnote}</p>'
    # facilities
    paddle = (d['paddle'] + (' (' + d['paddle_note'] + ')' if d.get('paddle_note') else '')) if ko else n[7]
    am = [('door', T('실내/실외', 'Indoor / outdoor'), io), ('courts', T('코트', 'Courts'), cts),
          ('floor', T('바닥', 'Surface'), d.get('surface') if ko else x.get('surface')),
          ('height', T('층고, 여유 공간', 'Ceiling and space'), d.get('space') if ko else x.get('space')),
          ('paddle', T('패들', 'Paddles'), paddle)]
    if ko and d.get('parking'): am.append(('car', '주차', d['parking']))
    am.append(('phone', T('한국 휴대폰 번호', 'Korean phone number'), T('필요', 'Needed') if d.get('kphone') else ''))
    if d.get('unmanned'): am.append(('key', T('운영 방식', 'Staffing'), T('무인 운영', 'Self-service, no staff')))
    am.append(('globe', T('외국인 예약 참고', 'Booking as a visitor'), d.get('foreign') if ko else x.get('foreign')))
    amen = '<div class="amen">' + ''.join(
        f'<div class="am{" unk" if unk_v(v) else ""}{" wide" if not unk_v(v) and len(v) > (28 if ko else 48) else ""}">{ico(k)}<div><b>{e(lbl)}</b><span>{e(T("확인 필요", "Not confirmed") if unk_v(v) else v)}</span></div></div>'
        for k, lbl, v in am) + '</div>'
    # how to book
    prog, join = (d.get('program') or '', d['join']) if ko else (n[8], n[9])
    if op_live(i): join = T('오픈플레이: 아래 신청하기 버튼. 그 외: ', 'Open play: Sign up button below. Other bookings: ') + join   # 실제 모집판이 열리면 오픈플레이 신청은 이 사이트에서만 (2026-12-16 소유자). 대관, 레슨은 원래 예약처 그대로
    joinbox = '<dl class="join">' + (f'<dt>{T("운영", "Program")}</dt><dd>{e(prog)}</dd>' if prog else '') + f'<dt>{T("예약, 참여", "How to book")}</dt><dd>{e(join)}</dd></dl>' + contact_box(lang, i)
    # how to get there
    nv = f'<a class="btn ghost" href="{naver(d)}" target="_blank" rel="noopener">{T("네이버 지도", "Naver Map")}</a>'
    gm = f'<a class="btn ghost" href="{gmap(d)}" target="_blank" rel="noopener">{T("구글 지도", "Google Maps")}</a>'
    copy = f'<button class="cpy" type="button" data-copy="{e(d["addr"])}" data-done="{T("복사됨", "Copied")}">{T("주소 복사", "Copy Korean address")}</button>'
    way = f'<div class="addr"><span>{e(addr)}</span>{copy}</div>' + station_line(d, lang)
    if not ko: way += f'<p class="small">In Korean: <span lang="ko">{e(d["addr"])}</span></p>'
    way += f'<p class="two">{nv + gm if ko else gm + nv}</p>'
    pri = book_link(d, lang)
    tgt = ' target="_blank" rel="noopener"' if pri[2] else ''
    favl = T('자주 가는 곳에 저장', 'Save to my courts')
    cta = (f'<div class="cta"><button class="sq" type="button" data-fav="{i}" data-on="★" data-off="☆" aria-pressed="false" aria-label="{favl}" title="{favl}" hidden>☆</button>'
           f'<a class="sec" href="#way">{T("길찾기", "Directions")}</a><a class="pri" href="{e(pri[0])}"{tgt}>{e(pri[1])}</a></div>')
    warn = ('<p class="warn">' + T('이 곳은 상세 주소나 일부 정보가 아직 확인되지 않았어요. 지도 핀은 동네 기준 대략 위치예요.',
                                   'Some details for this place are not confirmed yet. The map pin shows the neighborhood only.') + '</p>') if d.get('approx') else ''
    crumb = (f'<p class="crumb"><a href="../">홈</a> / <a href="./">코트 목록</a> / {e(d["region"])}</p>' if ko else
             f'<p class="crumb"><a href="../">Home</a> / <a href="./">Courts</a> / {e(EN_REGION[d["region"]])}</p>')
    checked = T(f'마지막 확인 {kdate(d["checked"])} (출처를 마지막으로 확인한 날)', f'Last checked {edate(d["checked"])} (when we last checked the sources)')
    meta = f'{e(area)} | {kind} | {e(io)}' + ('' if unk_v(cts) else ' | ' + e(T('코트 ' + cts, cts)))
    koname = '' if ko else f'<p class="ko-name">Korean name: <span lang="ko">{e(d["name"])}</span> (show this to a taxi driver or search it in Naver Map)</p>'
    parts = [f'<article class="cp" data-kind="{d["kind"]}">', crumb, f'<div class="hero">{COURT_SVG}<span class="kb">{kind}</span></div>',
             f'<h1>{e(d["name"] if ko else n[0])}</h1>', f'<p class="meta">{meta}</p>', koname, f'<div class="tags">{tag_html}</div>', warn, price, cta,
             f'<section><h2>{T("운영 요일", "Opening days")}</h2>{week}</section>',
             f'<section><h2>{T("시설 정보", "Facilities")}</h2>{amen}</section>',
             f'<section id="join"><h2>{T("참여 방법", "How to book")}</h2>{joinbox}</section>',
             op_box(lang, i),
             # ad space between booking and directions (house ad until AdSense is approved)
             '<!-- AD SLOT (코트 페이지): 애드센스 승인 뒤 아래 a.hbox 대신 광고 단위 코드를 넣으세요 -->'
             f'<a class="hbox" href="../contact.html#partner"><b>{T("이 자리에 소개해 보세요", "Your ad here")}</b><small>{T("피클볼 플레이어에게 코트, 용품, 레슨, 대회를 알려요", "For courts, gear, coaching and tournaments")}</small><em>{T("광고 문의 →", "Contact us →")}</em></a>',
             f'<section id="way"><h2>{T("찾아오는 길", "Getting there")}</h2>{way}</section>',
             venue_clubs(d, lang), nearby(lang, d, ''), report(lang, d), f'<p class="small chk">{checked}</p>', '</article>']
    return '\n'.join(p for p in parts if p)

def fit(sentences, limit=155):
    """join whole sentences while the total stays within limit (the first one always goes in)"""
    out = ''
    for t in sentences:
        if not t: continue
        t = t.strip()
        if not t.endswith(('.', '!', '?')): t += '.'
        if not out: out = t
        elif len(out) + 1 + len(t) <= limit: out += ' ' + t
    return out

def court_desc(d, lang):
    """search description: confirmed values only, whole sentences, 155 characters at most"""
    ok = lambda v: v and not unk_v(v)
    if lang == 'ko':
        solo, court = split_price(d['price'])
        bits = ([f'1인 {solo}'] if ok(solo) else []) + ([f'코트 {court}'] if ok(court) else [])
        where = f"{d['name']}: {d['region']} {d['gu']} {d['inout']} {'공공 코트' if d['kind'] == 'public' else '피클볼장'}"
        first = [f"{d['name']} {', '.join(bits[:k])}" for k in (2, 1) if len(bits) >= k] + [where]
        rest = [f"패들 {d['paddle']}" if ok(d['paddle']) else '', '예약 방법까지 정리했어요']
    else:
        # English searches (Search Console, 2026-12): name first, then where, then what you can do there
        # (open play, lessons, court booking), then prices; only values the data confirms
        n = EN[d['id']]
        solo, court = (n[5] if d['kind'] == 'court' else ''), n[6]
        io = re.sub(r'\s*\(.*?\)', '', n[3]).lower() if ok(n[3]) else ''
        what = (io + ' ' if io else '') + ('public pickleball court' if d['kind'] == 'public' else 'pickleball court')
        feats = [x.replace('court booking', 'court rental') for x in en_feats(d)]
        parts = n[1].split(', ')  # 'Gwangmyeong, Gyeonggi' after '316 Pickleball Gwangmyeong' -> just 'Gyeonggi'
        area = ', '.join(parts[1:]) if len(parts) > 1 and re.sub(r'\s*\(.*?\)', '', parts[0]).lower() in n[0].lower() else n[1]
        withf = f" with {', '.join(feats[:-1]) + ' and ' + feats[-1] if len(feats) > 1 else feats[0]}" if feats else ''
        first = [f"{n[0]}, {area}: {what}{withf}", f"{n[0]}, {area}: {what}", f"{n[0]}: {what} in {en_city(n[1])}"]
        where = first[-1]
        rest = ([solo] if ok(solo) else []) + ([('Court rental: ' if d['kind'] == 'court' else 'Fee: ') + court] if ok(court) else [])
        rest += [f"Paddles: {n[7]}" if ok(n[7]) else '', 'How to book, in English']
    head = next((f for f in first if len(fit([f])) <= 155), where)
    return fit([head] + rest)

METRO_EN = {'Seoul', 'Busan', 'Incheon', 'Daegu', 'Daejeon', 'Gwangju', 'Ulsan', 'Sejong'}
def en_city(area):
    """'Seocho-gu, Seoul' -> Seoul, 'Paju, Gyeonggi' -> Paju: the city people search for"""
    parts = [re.sub(r'\s*\(.*?\)', '', x).strip() for x in area.split(', ')]
    return parts[-1] if parts[-1] in METRO_EN or len(parts) == 1 else parts[0]

def en_feats(d):  # what you can do there, from the data only
    return (['open play'] if _op(d) else []) + (['lessons'] if d.get('lesson') else []) + (['court booking'] if d['kind'] == 'court' else [])

def court_title_en(d):
    """name first, then city, then open play / lessons / prices / booking (English searches, 2026-12); 60 characters at most.
    When it is too long, drop in this order: prices, booking, open play, then the city"""
    nm = EN[d['id']][0]; short = re.sub(r'\s*\(.*?\)', '', nm).strip()
    city = en_city(EN[d['id']][1])
    fs = [x for x in en_feats(d) if x != 'court booking'] + ['prices', 'booking']
    steps = [fs]
    for x in ('prices', 'booking', 'open play'):
        if x in steps[-1] and len(steps[-1]) > 1: steps.append([y for y in steps[-1] if y != x])
    for base in ((short, nm) if short != nm else (nm,)):
        pb = '' if 'pickleball' in base.lower() else 'pickleball '
        for loc in (('' if city.lower() in base.lower() else ', ' + city), ''):
            for t in steps:
                x = f"{base}{loc}: {pb}{', '.join(t)}"
                if len(x) <= 60: return x
    return short

for d in PLACES:
    i = d['id']
    body = court_body('ko', d)
    wfile(f'courts/{i}.html', shell('ko', 1, f'courts/{i}.html', f'en/courts/{i}.html', f"{re.sub(r'\s*\(.*?\)', '', d['name'])} 요금, 패들 대여, 예약 방법 | 피클볼 지도", court_desc(d, 'ko'), body, jsonld(d, 'ko'), lastmod=page_date(d)))
    body = court_body('en', d)
    wfile(f'en/courts/{i}.html', shell('en', 2, f'en/courts/{i}.html', f'courts/{i}.html', court_title_en(d), court_desc(d, 'en'), body, jsonld(d, 'en'), lastmod=page_date(d)))

# ---------- court list pages ----------
# regions come from data.json (in KO_REGIONS order), so a court in a new region can never drop off the list
order = [r for r in KO_REGIONS if any(x['region'] == r for x in PLACES)]
assert {x['region'] for x in PLACES} <= set(order), {x['region'] for x in PLACES} - set(order)
REG_KO = ', '.join(order)
REG_EN = ', '.join(EN_REGION[r] for r in order[:-1]) + ' and ' + EN_REGION[order[-1]]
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
      f'{REG_KO}의 피클볼 코트 {len(PLACES)}곳. 1인 오픈플레이 요금, 코트 대관료, 패들 대여 여부를 코트별로 정리했어요.',
      f'<p class="crumb"><a href="../">홈</a> / 코트 목록</p><h1>전국 피클볼 코트 목록</h1><p class="lede">피클볼장과 공공 코트 {len(PLACES)}곳. 이름을 누르면 요금과 예약 방법이 나와요.</p><p class="lede-links"><a href="../guide/lessons.html">레슨, 원데이 클래스</a>' + ''.join(f'<a href="../region/{v}.html">{k}</a>' for k, v in REGION_PAGES.items()) + '</p>' + court_list('ko')))
wfile('en/courts/index.html', shell('en', 2, 'en/courts/', 'courts/', 'Pickleball courts in Seoul and Korea: prices, paddle rental, booking',
      f'{len(PLACES)} pickleball courts in {REG_EN} with drop-in open play prices, court rental fees and paddle rental, in English.',
      f'<p class="crumb"><a href="../">Home</a> / Courts</p><h1>Pickleball courts in Korea</h1><p class="lede">{len(PLACES)} private and public courts. Tap a name for prices and booking.</p><p class="lede-links"><a href="../guide/lessons.html">Lessons and classes</a><a href="../guide/seoul.html">Seoul by neighborhood</a><a href="../guide/outside-seoul.html">Outside Seoul</a></p>' + court_list('en')))

# ---------- guides ----------

OP_CAL_SHOW = True   # False면 오픈플레이 달력 전체를 숨김. 코트 하나만 빼려면 openplay.json 그 코트에 "cal": false

def op_cal(lang):
    # 오픈플레이 달력 (2026-12-16 소유자 요청): 모집판이 열린 코트의 오늘부터 15일치 칸을 주 단위로, 화살표로 넘김.
    # 칸과 인원 숫자만 공개 view(op_session_counts)에서 받아 site.js가 그린다 (이름, 계좌 없음). 모집판 코트가 늘면 자동으로 같이 보임
    if not OP_CAL_SHOW: return ''
    ko = lang == 'ko'
    courts = [{'id': i, 'name': re.sub(r'\s*\(.*?\)', '', BYID[i]['name']) if ko else EN[i][0], 'url': f'../openplay/{i}.html'}   # guide/와 en/guide/ 모두 ../openplay/
              for i in OP_COURTS if i in BYID and op_live(i) and OP_COURTS[i].get('cal', True)]
    if not courts: return ''
    T = (lambda a, b: a) if ko else (lambda a, b: b)
    data = e(json.dumps(courts, ensure_ascii=False))
    return (f'<section class="opcal" data-opcal="{data}" data-op-url="{e(OP_URL)}" data-op-key="{e(OP_KEY)}" data-lang="{lang}">'
            f'<div class="opcal-h"><h2>{T("오픈플레이 달력", "Open play calendar")}</h2>'
            f'<div class="opcal-nav"><button type="button" class="opcal-p" aria-label="{T("이전 주", "Previous week")}" disabled>&lsaquo;</button>'
            f'<span class="opcal-w"></span><button type="button" class="opcal-n" aria-label="{T("다음 주", "Next week")}" disabled>&rsaquo;</button></div></div>'
            f'<p class="opcal-wip">{T("달력은 지금 업데이트 중이에요. 일정이 빠져 있거나 바뀔 수 있어요.", "This calendar is being updated. Some sessions may be missing or change.")}</p>'   # 2026-12-17 소유자 요청
            f'<div class="opcal-d" role="group" aria-label="{T("날짜", "Dates")}"></div><div class="opcal-l" aria-live="polite"><p class="small">{T("일정을 불러오는 중이에요...", "Loading the schedule...")}</p></div>'
            f'<p class="small opcal-note">{T("이 사이트에서 신청을 받는 코트의 일정이에요. 오늘부터 2주 뒤까지 보여요.", "Sessions at courts that take sign-ups on this site, from today to two weeks ahead.")}</p></section>')

def solo_items(lang):
    ids = [i for i in SOLO_LINK if _op(BYID[i])]   # SOLO_LINK 순서 그대로
    out = []
    for i in ids:
        d = next(x for x in PLACES if x['id'] == i)
        btn = ''
        if i in SOLO_LINK and not op_live(i):   # 실제 모집판이 열리면 바깥 예약 버튼 대신 아래 상자의 신청하기만
            url, ko, en = SOLO_LINK[i]
            btn = f'<span class="btns"><a class="btn sm" href="{e(url or naver(d))}" target="_blank" rel="noopener">{e(ko if lang == "ko" else en)}</a></span>'
        btn += op_box(lang, i)
        if lang == 'ko':
            solo, _ = split_price(d['price'])
            out.append(f'<li><a href="../courts/{i}.html"><b>{e(d["name"])}</b></a><span>{e(d["region"] + " " + d["gu"])} | {e(solo)}</span><span>예약: {e("아래 신청하기 버튼으로 신청" if op_live(i) else d["join"])}</span>{btn}</li>')
        else:
            n = EN[i]
            out.append(f'<li><a href="../courts/{i}.html"><b>{e(n[0])}</b></a><span>{e(n[1])} | {e(n[5])}</span><span>Book: {e("Use the Sign up button below" if op_live(i) else n[9])}</span>{btn}</li>')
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

body = f'''<p class="crumb"><a href="../">홈</a> / 오픈플레이</p>
<h1>피클볼 오픈플레이: 혼자 가도 게임 되는 코트</h1>
<p class="lede">혼자 가도 1인 요금으로 레벨 맞춰 게임을 붙여 줘요.</p>
{op_cal('ko')}
<h2>오픈플레이 되는 코트</h2>
<p>버튼을 누르면 각 구장의 신청 화면이 열려요. 시간대별 남은 자리는 그 화면에서 확인하세요.</p>
{solo_items('ko')}
<h2>처음 갈 때 알아두면 좋은 것</h2>
<ul>
<li>피클볼은 복식이 기본이라 처음 보는 사람과 섞여 치는 게 자연스러워요.</li>
<li>실내 코트는 실내화를 따로 챙겨 오라는 곳이 많아요.</li>
<li>패들이 없으면 <a href="paddle.html">패들 대여 되는 곳</a>을 먼저 보세요.</li>
<li>처음이라 배우고 싶으면 <a href="lessons.html">레슨, 원데이 클래스 되는 곳</a>을 보세요.</li>
<li>당일 취소는 환불이 안 되는 곳이 많아요. 예약 페이지의 취소 규정을 확인하세요.</li>
<li>6명 이상 모이면 코트를 통째로 빌리는 게 더 쌀 때도 있어요. <a href="../courts/">코트 목록</a>에서 대관료를 비교해 보세요.</li>
</ul>'''
wfile('guide/solo.html', shell('ko', 1, 'guide/solo.html', 'en/guide/visitors.html', '피클볼 오픈플레이 되는 코트와 요금 | 피클볼 지도',
      '같이 칠 사람이 없을 때 1인 요금만 내고 게임에 들어가는 오픈플레이. 서울, 경기, 인천에서 오픈플레이 되는 코트와 요금, 예약 방법을 정리했어요.', body))

body = f'''<p class="crumb"><a href="../">홈</a> / 패들 대여</p>
<h1>패들 없이 피클볼 치기: 패들 대여 되는 곳</h1>
<p class="lede">패들 없이 가도 돼요. 대여가 되는 곳만 모았어요.</p>
<h2>패들 무료 대여 코트</h2>
{paddle_items('ko', '무료대여')}
<h2>패들 빌려주는 클럽</h2>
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
      '피클볼 패들을 무료나 유료로 빌려주는 코트와 클럽을 모았어요. 서울, 경기, 인천, 전주. 처음 패들 살 때 팁까지.', body))

body = f'''<p class="crumb"><a href="../">Home</a> / Visitor guide</p>
<h1>Playing pickleball in Korea as a visitor</h1>
<p class="lede">No partner or paddle needed. Where to drop in, rent a paddle and book.</p>
<span id="open-play"></span>{op_cal('en')}
<h2>Drop in alone: open play courts</h2>
<p>Open play means you pay a per-person fee and the venue matches you into games by level. This is the easiest way in if you are traveling solo. The buttons open each venue's own sign-up page, where you can check open spots by time slot.</p>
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

body = f'''<p class="crumb"><a href="../">Home</a> / <a href="visitors.html">Visitor guide</a> / Seoul by neighborhood</p>
<h1>Where to play pickleball in Seoul, by neighborhood</h1>
<p class="lede">{len(_seoul)} courts in Seoul by area, with drop-in price, rental fee and paddle rental.</p>
<h2>Quick picks</h2>
<ul>
<li><b>Traveling solo:</b> open play with a listed per-person price at {names(drop_in)}.</li>
<li><b>No paddle:</b> free paddles at {names(free_pad)}. Check each page for the conditions.</li>
<li><b>On a budget:</b> <a href="../courts/gwangnaru.html">Gwangnaru Hangang Park</a> has public outdoor courts from ₩4,000 per hour, booked through the Seoul public reservation site. Bring your own gear.</li>
<li><b>Winter or rain:</b> pick an indoor court. Almost every private court in Seoul is indoors.</li>
</ul>
''' + ''.join(f'<h2>{e(h)}</h2>' + ('<p>More detail: <a href="gangnam.html">Gangnam and Seocho court guide</a></p>' if h == SEOUL_AREAS[0][0] else '') + '<ul class="list plain">' + ''.join(en_item(i) for i in ids) + '</ul>' for h, ids in SEOUL_AREAS) + f'''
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
    n, area, io, fee, pad, join = CLUB_EN[cid]; fee, pad, join = no_phone(fee), no_phone(pad), no_phone(join)
    nm = f'<a href="../clubs/{cid}.html"><b>{e(n)}</b></a>' if BYID[cid].get('guest') else f'<b>{e(n)}</b>'
    return f'<li>{nm}<span>{e(area)} | {e(io)}</span><span>Fee: {e(fee)}</span><span>Paddles: {e(pad)}</span><span>How to join: {e(join)}</span></li>'

_clubs = {d['id'] for d in L if d['kind'] == 'club' and d['region'] not in ('서울',) and d['id'] not in ('c_gwangmyeong_nova', 'c_gspc', 'c_paju', 'c_goyang', 'c_yongin')}
assert _clubs <= set(CLUB_EN), _clubs - set(CLUB_EN)
gg = [d['id'] for d in PLACES if d['region'] == '경기']
# clubs outside Seoul, grouped by region (Incheon and the Dandae gym group are listed above)
_city_order = ['부산', '제주', '대구', '대전', '광주', '울산', '세종', '강원', '충북', '충남', '전북', '전남', '경북', '경남', '경기']
CITY = [(EN_REGION[r] + (' clubs' if r == '경기' else ''), [d['id'] for d in L if d['id'] in _clubs and d['region'] == r and d['id'] not in ('c_songdo', 'c_seongnam')]) for r in _city_order]
CITY = [c for c in CITY if c[1]]
assert sorted(sum((c for _, c in CITY), []) + ['c_songdo', 'c_seongnam']) == sorted(_clubs)

body = f'''<p class="crumb"><a href="../">Home</a> / <a href="visitors.html">Visitor guide</a> / Outside Seoul</p>
<h1>Pickleball outside Seoul: Busan, Jeju, Incheon and more</h1>
<p class="lede">Outside Seoul, most play happens in local clubs. City by city, from Incheon Airport to Busan and Jeju.</p>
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

# ---------- lessons (2026-12-15): every place and club with "lesson": true, KO and EN (English search "pickleball classes near me") ----------
LESSONS = [d for d in L if d.get('lesson')]
LES_REG = [r for r in KO_REGIONS if any(d['region'] == r for d in LESSONS)]
assert {d['region'] for d in LESSONS} <= set(LES_REG)
LES_DATE = max(d['checked'] for d in LESSONS)
_lc = sum(d['kind'] != 'club' for d in LESSONS); _lk = len(LESSONS) - _lc

def lesson_li(d, lang):
    i = d['id']
    if lang == 'ko':
        if d['kind'] == 'club':
            rows = [f"{d['region']} {d['gu']} | 클럽 | {d['inout']}", '모임: ' + no_phone(d.get('program') or '확인 필요'),
                    '요금: ' + no_phone(d['price']), '참여: ' + no_phone(d['join'])]
        else:
            solo, court = split_price(d['price'])
            rows = [f"{d['region']} {d['gu']} | {'공공 코트' if d['kind'] == 'public' else '피클볼장'} | {d['inout']}", '운영: ' + (d.get('program') or '확인 필요'),
                    ('코트 대관: ' if d['kind'] == 'court' else '이용료: ') + (court or '확인 필요'), '예약: ' + d['join']]
        return f'<li><a href="../{"clubs" if d["kind"] == "club" else "courts"}/{i}.html"><b>{e(d["name"])}</b></a>' + ''.join(f'<span>{e(r)}</span>' for r in rows) + '</li>'
    if d['kind'] == 'club':
        n, area, io, fee, pad, join = CLUB_EN[i]
        prog = CLUB_PROG_EN.get(i)
        rows = [f'{area} | Club | {io}'] + (['Meets: ' + no_phone(prog)] if prog else []) + ['Fee: ' + no_phone(fee), 'How to join: ' + no_phone(join)]
        nm = f'<a href="../clubs/{i}.html"><b>{e(n)}</b></a>' if d.get('guest') else f'<b>{e(n)}</b>'
    else:
        n = EN[i]
        rows = [f"{n[1]} | {'Public court' if d['kind'] == 'public' else 'Private court'} | {n[3]}", 'Program: ' + n[8],
                ('Court rental: ' if d['kind'] == 'court' else 'Fee: ') + n[6], 'How to book: ' + n[9]]
        nm = f'<a href="../courts/{i}.html"><b>{e(n[0])}</b></a>'
    return f'<li>{nm}' + ''.join(f'<span>{e(r)}</span>' for r in rows) + '</li>'

def lesson_list(lang):
    out = ''
    for r in LES_REG:
        ds = sorted((d for d in LESSONS if d['region'] == r), key=lambda d: (d['kind'] == 'club', d['name']))
        out += f'<h2>{e(r if lang == "ko" else EN_REGION[r])} ({len(ds)})</h2><ul class="list plain">' + ''.join(lesson_li(d, lang) for d in ds) + '</ul>'
    return out

body = f"""<p class="crumb"><a href="../">Home</a> / <a href="visitors.html">Visitor guide</a> / Lessons</p>
<h1>Pickleball lessons and classes in Seoul and Korea</h1>
<p class="lede">{len(LESSONS)} places with lessons or one-day classes. Ask about prices before you book.</p>
<ul>
<li>Most booking pages and chats are in Korean. The <a href="visitors.html">visitor guide</a> explains how booking works.</li>
<li>Tap a court name for prices, opening days, directions and the booking link. On the <a href="../#map">map</a>, the Lessons filter shows the same places.</li>
</ul>
{lesson_list('en')}
<h2>Useful Korean phrases</h2>
<table class="facts">
<tr><th scope="row">I'd like to book a lesson.</th><td lang="ko">레슨 예약하고 싶어요.</td></tr>
<tr><th scope="row">Is there a class for beginners?</th><td lang="ko">초보자 수업 있나요?</td></tr>
<tr><th scope="row">How much is a lesson?</th><td lang="ko">레슨비가 얼마예요?</td></tr>
</table>
<p class="small">Information as of {edate(LES_DATE)}. Know a coach or class that teaches in English? Tell us on Instagram {IG}.</p>"""
wfile('en/guide/lessons.html', shell('en', 2, 'en/guide/lessons.html', 'guide/lessons.html', 'Pickleball lessons in Seoul and Korea: where to book',
      f'{len(LESSONS)} places in Seoul, Gyeonggi, Incheon and other cities that offer pickleball lessons, one-day classes or coaching, and how to book them.', body, lastmod=LES_DATE))

body = f"""<p class="crumb"><a href="../">홈</a> / 레슨</p>
<h1>피클볼 레슨, 원데이 클래스 되는 곳</h1>
<p class="lede">레슨, 원데이 클래스가 되는 곳 {len(LESSONS)}곳이에요. 레슨비는 예약 전에 문의하세요.</p>
<ul>
<li>이름을 누르면 요금, 운영 요일, 찾아오는 길, 예약 링크를 볼 수 있어요. <a href="../#map">지도</a>의 레슨 필터로도 같은 곳을 볼 수 있어요.</li>
<li>레슨 없이 바로 게임에 들어가고 싶으면 <a href="solo.html">오픈플레이</a>, 패들이 없으면 <a href="paddle.html">패들 대여</a>를 보세요.</li>
</ul>
{lesson_list('ko')}
<p class="small">{kdate(LES_DATE)} 기준. 빠진 레슨이나 클래스가 있으면 알려 주세요.</p>"""
wfile('guide/lessons.html', shell('ko', 1, 'guide/lessons.html', 'en/guide/lessons.html', '피클볼 레슨, 원데이 클래스 되는 곳 | 피클볼 지도',
      f'서울, 경기, 인천 등에서 피클볼 레슨, 원데이 클래스, 코칭을 하는 코트와 클럽 {len(LESSONS)}곳. 운영 내용과 예약 방법을 정리했어요.', body, lastmod=LES_DATE))

# Gangnam and Seocho landing page (English search: "pickleball Gangnam"). Courts come from SEOUL_AREAS[0]
GN_IDS = SEOUL_AREAS[0][1]
assert {'spomotive', 'pickles_seoul', 'landmark', 'dufox'} <= set(GN_IDS), GN_IDS  # named in "Which one to pick"
def gn_court(i):
    n = EN[i]; d = BYID[i]; x = EXTRA_EN.get(i, {})
    rows = [('Area', n[1]), ('Address', n[2]), ('Courts', f'{n[3]}, {n[4]}'), ('Drop-in', n[5]), ('Court rental', n[6]),
            ('Paddles', n[7]), ('Programs and hours', n[8]), ('How to book', n[9])]
    if x.get('foreign'): rows.append(('For visitors', x['foreign']))
    if x.get('space'): rows.append(('Space', x['space']))
    ko_name = re.sub(r'\s*\(.*?\)', '', d['name']).strip()
    return (f'<h3 id="{i}"><a href="../courts/{i}.html">{e(n[0])}</a></h3>' + station_line(d, 'en') + table(rows) +
            f'<p class="small">Korean name for Naver Map: {e(ko_name)}. Last checked {edate(d["checked"])}. <a href="../courts/{i}.html">Full details</a></p>')
_gn_rows = ''.join(f'<tr><th><a href="#{i}">{e(EN[i][0])}</a></th><td>{e(EN[i][5])}</td><td>{e(EN[i][7])}</td></tr>' for i in GN_IDS)
_gn_clubs = [c for c in ('c_seocho_pbclub',) if c in CLUB_EN and BYID[c].get('guest')]
body = f'''<p class="crumb"><a href="../">Home</a> / <a href="visitors.html">Visitor guide</a> / <a href="seoul.html">Seoul</a> / Gangnam and Seocho</p>
<h1>Pickleball in Gangnam and Seocho, Seoul</h1>
<p class="lede">{len(GN_IDS)} indoor pickleball courts in Gangnam-gu and Seocho-gu (Banpo, Bangbae, Yeoksam, Seolleung, Nonhyeon), with drop-in prices, court rental fees, paddle rental and how to book. Prices are in Korean won as of {UPDATED_EN}.</p>
<h2>At a glance</h2>
<table class="facts"><tr><th>Court</th><th>Drop-in</th><th>Paddles</th></tr>{_gn_rows}</table>
<h2>Which one to pick</h2>
<ul>
<li><b>On your own:</b> <a href="#spomotive">SPOMOTIVE Banpo</a> lists open play at {e(EN["spomotive"][5].replace("Open play ", ""))}, so you can join without a group. <a href="#pickles_seoul">PICKLES SEOUL</a> also runs open play, but the fee is not confirmed.</li>
<li><b>No paddle:</b> <a href="#landmark">Landmark Pickleball Yeoksam</a> keeps free paddles and balls on site. SPOMOTIVE (paid, price not listed) and PICKLES SEOUL (price not public) rent paddles.</li>
<li><b>Late at night:</b> PICKLES SEOUL says it is open 24/7, and Landmark was open 24 hours as of March 2025.</li>
<li><b>Lessons:</b> <a href="#dufox">Dufox Pickleball Academy</a> focuses on lessons. Contact them before you visit.</li>
<li><b>Booking without a Korean app:</b> Landmark answers Instagram DMs. For Naver Booking, see the notes below.</li>
</ul>
<h2>Courts</h2>
''' + ''.join(gn_court(i) for i in GN_IDS) + (f'''
<h2>A club that takes guests</h2>
<ul class="list plain">{"".join(club_item(c) for c in _gn_clubs)}</ul>''' if _gn_clubs else '') + f'''
<h2>Before you go</h2>
<ul>
<li>Every court here is indoors, so rain and winter are not a problem.</li>
<li>Most booking pages are in Korean. SPOMOTIVE also takes Naver Booking, which has accepted passport verification for foreign visitors since June 2026 (Naver announcement, not tested at this venue). The <a href="visitors.html">visitor guide</a> explains how booking works and has a few Korean phrases.</li>
<li>Paste the Korean name into Naver Map for directions. It usually works better in Korea than Google Maps.</li>
<li>Hours and prices change often. Check the booking page or ask the venue before you go.</li>
</ul>
<p>Other areas: <a href="seoul.html">all of Seoul by neighborhood</a> (Hongdae, Jamsil, Yongsan and more) or <a href="outside-seoul.html">outside Seoul</a>.</p>'''
wfile('en/guide/gangnam.html', shell('en', 2, 'en/guide/gangnam.html', 'courts/', 'Pickleball in Gangnam and Seocho, Seoul: courts and prices',
      f'{len(GN_IDS)} indoor pickleball courts in Gangnam and Seocho, Seoul: drop-in prices, court rental, free or paid paddles and how to book as a visitor.', body, pair=False))

# ---------- region pages (Korean): courts and clubs by district ----------
KIND_KO = {'court': '피클볼장', 'public': '공공 코트', 'club': '클럽'}
for rg, slug in REGION_PAGES.items():
    items = [d for d in L if d['region'] == rg]
    gus = sorted({d['gu'] for d in items}, key=lambda g: (-sum(1 for d in items if d['gu'] == g), g))
    secs = []
    for g in gus:
        lis = []
        for d in sorted((x for x in items if x['gu'] == g), key=lambda x: ('court', 'public', 'club').index(x['kind'])):
            if d['kind'] == 'club':
                lis.append(f'<li><a href="../clubs/{d["id"]}.html"><b>{e(d["name"])}</b></a> <span>{KIND_KO["club"]} | {e(d["inout"])}</span><span>{e(no_phone(d["program"]))}</span><span>요금: {e(no_phone(d["price"]))}</span><span>참여: {e(no_phone(d["join"]))}</span></li>')
            else:
                solo, court = split_price(d['price'])
                sub = ('1인 ' + solo) if solo and '확인 필요' not in solo and '없음' not in solo else court
                lis.append(f'<li><a href="../courts/{d["id"]}.html"><b>{e(d["name"])}</b></a> <span>{KIND_KO[d["kind"]]} | {e(d["inout"])} | 패들 {e(d["paddle"])}</span><span>{e(sub)}</span></li>')
        secs.append(f'<h2>{e(g)} ({len(lis)})</h2><ul class="list plain">' + ''.join(lis) + '</ul>')
    others = ', '.join(f'<a href="{v}.html">{k}</a>' for k, v in REGION_PAGES.items() if v != slug)
    nc = sum(1 for d in items if d['kind'] != 'club'); nb = len(items) - nc
    body = (f'<p class="crumb"><a href="../">홈</a> / <a href="../courts/">코트 목록</a> / {rg}</p><h1>{rg} 피클볼 코트와 클럽</h1>'
            f'<p class="lede">{rg}의 코트 {nc}곳과 클럽 {nb}곳을 {"구" if rg == "서울" else "시, 구"}별로 모았어요.</p>'
            + ''.join(secs) + f'<p>다른 지역: {others}. 전체 위치는 <a href="../#map">지도</a>에서 보세요.</p>')
    alt = 'en/guide/seoul.html' if rg == '서울' else 'en/guide/outside-seoul.html'
    wfile(f'region/{slug}.html', shell('ko', 1, f'region/{slug}.html', alt, f'{rg} 피클볼 코트와 클럽 {len(items)}곳: {"구" if rg == "서울" else "지역"}별 정리 | 피클볼 지도',
          f'{rg} 피클볼장, 공공 코트, 클럽 {len(items)}곳을 ' + ', '.join(gus[:5]) + ' 등 지역별로 정리했어요. 요금, 패들 대여, 참여 방법까지.', body, pair=False))

from urllib.parse import quote
# ---------- club pages (2026-12-11): clubs/<id>.html for every club, en/clubs/<id>.html for clubs that take guests ----------
# no phone numbers on club pages (owner 2026-12-11: public channels only); clubs missing two of venue, meeting times and
# guest method are noindex and stay out of the sitemap
# same rules as audit/clubs_audit.csv (2026-12-11): meeting days or a time in the sessions text (dates removed), a join text with a part
# that is not "확인 필요"
CLUB_TIME = re.compile(r'\d{1,2}:\d\d|\d{1,2}\s*[~\-]\s*\d{1,2}\s*시|\d{1,2}\s*시|(?<![\d-])\d{1,2}\s*~\s*\d{1,2}(?![\d-])')
def known_part(t): return any(p.strip() and '확인 필요' not in p for p in re.split(r'\s*/\s*', t or ''))
def club_gaps(d):  # which of venue, meeting days and times, guest method are missing
    venue = (d['addr'] or '').strip() not in ('', '확인 필요', '-')
    when = bool(d.get('days')) or bool(CLUB_TIME.search(re.sub(r'\d{4}-\d\d(-\d\d)?(\s*~\s*\d\d)?', '', d.get('program') or '')))
    guest = bool(d.get('guest')) and known_part(d['join'])
    return [k for k, ok in (('venue', venue), ('when', when), ('guest', guest)) if not ok]
CLUBS = [d for d in L if d['kind'] == 'club']
assert all(re.fullmatch(r'[a-z0-9_]+', d['id']) for d in CLUBS)
CLUB_NOINDEX = {d['id'] for d in CLUBS if len(club_gaps(d)) >= 2}
DAY_EN = dict(zip('월화수목금토일', ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']))
def club_title_ko(d): return re.sub(r'\s*\(.*?\)', '', d['name']).strip()

def club_channels(text):  # public links written in the join text: web addresses and Instagram handles
    out = []
    for m in _DOMAIN.finditer(text):
        u = m.group(0).rstrip('.')
        if not any(u == x[1][8:] for x in out): out.append((u.split('/')[0], 'https://' + u))
    for h in re.findall(r'(?:인스타(?:그램)?|instagram)\s*@([A-Za-z0-9_.]+)', text, re.I):
        h = h.rstrip('.'); out.append(('Instagram @' + h, f'https://www.instagram.com/{h}/'))
    return out

def club_venues(d):
    v = d.get('venue') or []
    return [BYID[x] for x in ([v] if isinstance(v, str) else v)]

def club_body(lang, d):
    ko = lang == 'ko'; i = d['id']
    T = (lambda a, b: a) if ko else (lambda a, b: b)
    if ko:
        name, area, io, fee, pad, join, prog = d['name'], d['region'] + ' ' + d['gu'], d['inout'], d['price'], d['paddle'] + (' (' + d['paddle_note'] + ')' if d.get('paddle_note') else ''), d['join'], d.get('program') or ''
    else:
        name, area, io, fee, pad, join = CLUB_EN[i]; prog = CLUB_PROG_EN[i]
    fee, join, prog, addr = no_phone(fee), no_phone(join), no_phone(prog), no_phone(d['addr'])
    unk = T('확인 필요', 'Not confirmed')
    show = lambda v: unk if (v or '').strip() in ('', '확인 필요', 'Not confirmed', '-') else v  # partly confirmed text stays as written
    tags = [('yes', T('게스트 가능', 'Guests OK'))] if d.get('guest') else []
    if d.get('beginner'): tags.append(('yes', T('초보 환영', 'Beginners welcome')))
    if d.get('lesson'): tags.append(('', T('레슨', 'Lessons')))
    if d.get('approx'): tags.append(('warn', T('대략 위치', 'Approx. location')))
    if d.get('added'): tags.append(('new', T(kdate(d['added']) + ' 추가', 'Added ' + edate(d['added']))))
    tag_html = ''.join(f'<span class="tag {c}">{e(t)}</span>' for c, t in tags)
    # where they play
    vs = club_venues(d)
    vlinks = ''.join(f'<li><a href="../courts/{v["id"]}.html">{e(v["name"] if ko else EN[v["id"]][0])}</a> {T("코트 정보", "court page")}</li>' for v in vs)
    nv = f'<a class="btn ghost" href="{e(d.get("naver") or "https://map.naver.com/p/search/" + quote(club_title_ko(d)))}" target="_blank" rel="noopener">{T("네이버 지도", "Naver Map")}</a>'
    gm = f'<a class="btn ghost" href="{gmap(d)}" target="_blank" rel="noopener">{T("구글 지도", "Google Maps")}</a>'
    where = (f'<p class="addr"><span>{e(show(addr))}</span></p>' if ko else
             f'<p>{e(area)}</p><p class="small">In Korean: <span lang="ko">{e(addr)}</span></p>')
    if d.get('approx'): where += '<p class="warn">' + T('지도 핀은 동네 기준 대략 위치예요.', 'The map pin shows the neighborhood only.') + '</p>'
    where += (f'<ul>{vlinks}</ul>' if vlinks else '') + f'<p class="two">{nv + gm if ko else gm + nv}</p>'
    # when
    days = d.get('days') or ''
    names = list('월화수목금토일') if ko else list(DAY_EN.values())
    week = '<div class="week">' + ''.join(f'<span class="{"y" if c in days else ""}">{t}</span>' for c, t in zip('월화수목금토일', names)) + '</div>'
    week += f'<p class="small">{T("모이는 요일이에요. 장소와 시간은 아래 안내와 공개 채널에서 확인하세요.", "Days the club meets. Check places and times below and on its public channel.") if days else T("모임 요일은 확인 필요예요.", "Meeting days are not confirmed.")}</p>'
    when = week + f'<dl class="join"><dt>{T("모임 안내", "Sessions")}</dt><dd>{e(show(prog))}</dd></dl>'
    # guests
    guest = (T('게스트 참가 가능 (출처 기준, 가기 전에 꼭 문의하세요)', 'Guests welcome (per our sources; message the club before you go)') if d.get('guest')
             else T('확인 필요 (가기 전에 클럽에 문의하세요)', 'Not confirmed (ask the club before you go)'))
    level = T('초보 환영', 'Beginners welcome') if d.get('beginner') else T('확인 필요 (모임 안내 참고)', 'Not confirmed (see sessions)')
    rows = [(T('게스트', 'Guests'), guest), (T('참여 방법', 'How to join'), show(join)), (T('비용', 'Fees'), show(fee)), (T('레벨', 'Level'), level),
            (T('실내/실외', 'Indoor / outdoor'), show(io)), (T('패들', 'Paddles'), show(pad))]
    gbox = '<dl class="join">' + ''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k, v in rows) + '</dl>'
    chans = club_channels(join)
    chan = ('<p class="two">' + ''.join(f'<a class="btn ghost" href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a>' for t, u in chans) + '</p>' if chans
            else f'<p class="small">{T("공개 링크가 확인되지 않았어요. 위 참여 방법을 참고하세요.", "No public link confirmed. See how to join above.")}</p>')
    crumb = (f'<p class="crumb"><a href="../">홈</a> / <a href="./">클럽 목록</a> / {e(d["region"])}</p>' if ko else
             f'<p class="crumb"><a href="../">Home</a> / <a href="./">Clubs</a> / {e(EN_REGION[d["region"]])}</p>')
    koname = '' if ko else f'<p class="ko-name">Korean name: <span lang="ko">{e(d["name"])}</span></p>'
    checked = T(f'마지막 확인 {kdate(d["checked"])} (출처를 마지막으로 확인한 날)', f'Last checked {edate(d["checked"])} (when we last checked the sources)')
    favl = T('자주 가는 곳에 저장', 'Save to my courts')
    cta = (f'<div class="cta"><button class="sq" type="button" data-fav="{i}" data-on="★" data-off="☆" aria-pressed="false" aria-label="{favl}" title="{favl}" hidden>☆</button>'
           f'<a class="sec" href="#where">{T("활동 구장", "Where")}</a>'
           + (f'<a class="pri" href="{e(chans[0][1])}" target="_blank" rel="noopener">{T("공개 채널 열기", "Open club channel")}</a>' if chans else f'<a class="pri" href="#guest">{T("참여 방법 보기", "How to join")}</a>') + '</div>')
    parts = [f'<article class="cp" data-kind="club">', crumb, f'<div class="hero">{COURT_SVG}<span class="kb">{T("클럽", "Club")}</span></div>',
             f'<h1>{e(name)}</h1>', f'<p class="meta">{e(area)} | {T("클럽", "Club")} | {e(show(io))}</p>', koname, f'<div class="tags">{tag_html}</div>', cta,
             f'<section id="where"><h2>{T("활동 구장", "Where they play")}</h2>{where}</section>',
             f'<section><h2>{T("모임 요일과 시간", "Meeting days and times")}</h2>{when}</section>',
             f'<section id="guest"><h2>{T("게스트 참가", "Joining as a guest")}</h2>{gbox}</section>',
             f'<section><h2>{T("공개 연락 채널", "Public channels")}</h2>{chan}</section>',
             report(lang, d), f'<p class="small chk">{checked}</p>', '</article>']
    return '\n'.join(p for p in parts if p)

def club_ld(d, lang):
    ko = lang == 'ko'; pre = '' if ko else 'en/'
    url = f"{SITE_URL}/{pre}clubs/{d['id']}.html"
    name = d['name'] if ko else CLUB_EN[d['id']][0]
    j = {"@context": "https://schema.org", "@type": "SportsOrganization", "name": name, "sport": "Pickleball", "url": url,
         "location": {"@type": "Place", "name": no_phone(d['addr']) if ko else CLUB_EN[d['id']][1],
                      "address": {"@type": "PostalAddress", "addressRegion": d['region'] if ko else EN_REGION[d['region']], "addressCountry": "KR", **({"addressLocality": d['gu']} if ko else {})},
                      "geo": {"@type": "GeoCoordinates", "latitude": d['lat'], "longitude": d['lng']}}}
    if not ko: j['alternateName'] = d['name']
    same = [u for _, u in club_channels(no_phone(d['join'] if ko else CLUB_EN[d['id']][5]))]
    if same: j['sameAs'] = same
    crumbs = [('홈' if ko else 'Home', f"{SITE_URL}/{pre}"), ('클럽 목록' if ko else 'Clubs', f"{SITE_URL}/{pre}clubs/"), (name, url)]
    return [j, {"@context": "https://schema.org", "@type": "BreadcrumbList",
                "itemListElement": [{"@type": "ListItem", "position": k + 1, "name": n, "item": u} for k, (n, u) in enumerate(crumbs)]}]

def club_desc(d, lang):
    ok = lambda v: v and not unk_v(v)
    if lang == 'ko':
        dd = '' if not d.get('days') else ', '.join(d['days'])
        s = [f"{d['name']}: {d['region']} {d['gu']} 피클볼 클럽", f'{dd} 모임' if dd else '', '게스트 참가 가능' if d.get('guest') else '', '초보 환영' if d.get('beginner') else '',
             '모임 시간, 참여 방법, 공개 채널을 정리했어요']
    else:
        n = CLUB_EN[d['id']]
        dd = ', '.join(DAY_EN[c] for c in d.get('days') or '')
        s = [f"{n[0]}: pickleball club in {n[1]}", f'Meets {dd}' if dd else '', 'Guests welcome' if d.get('guest') else '', 'Beginners welcome' if d.get('beginner') else '',
             'Session times, how to join and public channels, in English']
    return fit(s)

def club_title_en(d):
    nm = CLUB_EN[d['id']][0]; short = re.sub(r'\s*\(.*?\)', '', nm).split(' / ')[0].strip()
    for base in (nm, short):
        for x in ((': guest play, times',) if 'pickleball' in base.lower() else (': pickleball club, guest play', ': pickleball club')):
            if len(base + x) <= 60: return base + x
    return short

for d in CLUBS:
    i = d['id']; en = bool(d.get('guest')); ni = i in CLUB_NOINDEX
    wfile(f'clubs/{i}.html', shell('ko', 1, f'clubs/{i}.html', f'en/clubs/{i}.html' if en else 'en/clubs/', (f'{club_title_ko(d)}: 모임 시간, 게스트 참가 | 피클볼 지도' if '피클볼' in club_title_ko(d) else f'{club_title_ko(d)} 피클볼 클럽: 모임 시간, 게스트 참가 | 피클볼 지도'),
          club_desc(d, 'ko'), club_body('ko', d), club_ld(d, 'ko'), pair=en, lastmod=d['checked'], noindex=ni))
    if en:
        wfile(f'en/clubs/{i}.html', shell('en', 2, f'en/clubs/{i}.html', f'clubs/{i}.html', club_title_en(d), club_desc(d, 'en'), club_body('en', d), club_ld(d, 'en'), lastmod=d['checked'], noindex=ni))

# club lists: every club in Korean, guest clubs in English, by region
CLUB_ORDER = [r for r in KO_REGIONS if any(c['region'] == r for c in CLUBS)]
assert {c['region'] for c in CLUBS} <= set(CLUB_ORDER)
def club_list(lang):
    ko = lang == 'ko'; out = []
    for r in CLUB_ORDER:
        cs = [c for c in CLUBS if c['region'] == r and (ko or c.get('guest'))]
        if not cs: continue
        lis = []
        for c in cs:
            dd = ', '.join(c.get('days') or '') if ko else ', '.join(DAY_EN[x] for x in c.get('days') or '')
            nm = c['name'] if ko else CLUB_EN[c['id']][0]
            sub = (c['gu'] if ko else CLUB_EN[c['id']][1]) + ((' | ' + dd) if dd else '')
            pill = (' <span class=pill>게스트 가능</span>' if c.get('guest') else '') if ko else ''
            lis.append(f'<li><a href="{c["id"]}.html"><b>{e(nm)}{pill}</b><span>{e(sub)}</span></a></li>')
        out.append(f'<section><h2>{e(r if ko else EN_REGION[r])} ({len(cs)})</h2><ul class="list">' + ''.join(lis) + '</ul></section>')
    return ''.join(out)
NG = len(GUEST_CLUBS)
wfile('clubs/index.html', shell('ko', 1, 'clubs/', 'en/clubs/', f'전국 피클볼 클럽 {len(CLUBS)}곳: 모임 시간, 게스트 참가 | 피클볼 지도',
      f'전국 피클볼 클럽과 동호회 {len(CLUBS)}곳의 모임 요일, 활동 구장, 게스트 참가 방법을 지역별로 정리했어요. 게스트를 받는 곳은 {NG}곳이에요.',
      f'<p class="crumb"><a href="../">홈</a> / 클럽 목록</p><h1>전국 피클볼 클럽 목록</h1><p class="lede">클럽과 동호회 {len(CLUBS)}곳. 이름을 누르면 모임 시간과 게스트 참가 방법이 나와요.</p><p class="lede-links"><a href="../courts/">코트 목록</a></p>' + club_list('ko')))
wfile('en/clubs/index.html', shell('en', 2, 'en/clubs/', 'clubs/', 'Pickleball clubs in Korea that take guests',
      f'{NG} pickleball clubs across Korea that welcome guests, with meeting days, venues and how to join, in English.',
      f'<p class="crumb"><a href="../">Home</a> / Clubs</p><h1>Pickleball clubs that take guests</h1><p class="lede">{NG} clubs that welcome guests. Message the club before you go.</p><p class="lede-links"><a href="../courts/">Court list</a></p>' + club_list('en')))
for dd, keep in (('clubs', {c['id'] for c in CLUBS}), ('en/clubs', {c['id'] for c in GUEST_CLUBS})):  # drop pages of removed clubs
    for fn in os.listdir(os.path.join(OUT, dd)):
        if fn.endswith('.html') and fn != 'index.html' and fn[:-5] not in keep: os.remove(os.path.join(OUT, dd, fn))

# ---------- what's new and contact pages ----------
def pname(lang, i):
    d = BYID[i]
    if lang == 'ko': return d['name']
    return EN[i][0] if i in EN else (CLUB_EN[i][0] if i in CLUB_EN else '')
def plink(lang, i, depth):
    n = pname(lang, i)
    if not n: return ''
    pre = '../' * depth
    return f'<a href="{pre}courts/{i}.html">{e(n)}</a>' if BYID[i]['kind'] != 'club' else f'<b>{e(n)}</b>'

def updates(lang):
    depth = 0 if lang == 'ko' else 1
    K = KIND_KO if lang == 'ko' else {'court': 'Private court', 'public': 'Public court', 'club': 'Club'}
    region = (lambda d: d['region'] + ' ' + d['gu']) if lang == 'ko' else (lambda d: EN[d['id']][1] if d['id'] in EN else CLUB_EN[d['id']][1])
    added = sorted((d for d in L if d.get('added') and pname(lang, d['id'])), key=lambda d: (d['added'], d['name']), reverse=True)
    # keep the page short: newest few shown, the rest folded (owner 2026-12-18)
    ko = lang == 'ko'
    def fold(items, n, label):
        top = ''.join(items[:n]); rest = items[n:]
        if not rest: return f'<ul class="list plain">{top}</ul>'
        return (f'<ul class="list plain">{top}</ul><details class="sch-how"><summary>{label.format(r=len(rest))}</summary>'
                f'<ul class="list plain">{"".join(rest)}</ul></details>')
    li_add = fold([f'<li>{plink(lang, d["id"], 0)} <span>{K[d["kind"]]} | {e(region(d))} | {ldate(lang, d["added"])}</span></li>' for d in added],
                  8, '나머지 {r}곳 더 보기' if ko else 'Show {r} more')
    items = []
    for c in CHANGES:
        if c.get('hide'): continue  # kept for page dates, not shown
        ls = [plink(lang, i, 0) for i in c['ids']]; ls = [x for x in ls if x]
        if len(ls) > 3: ls = ls[:3] + [(f'외 {len(ls) - 3}곳' if ko else f'and {len(ls) - 3} more')]
        items.append(f'<li><span>{ldate(lang, c["date"])}</span>{e(c[lang])}' + (f'<span>{", ".join(ls)}</span>' if ls else '') + '</li>')
    li_ch = fold(items, 6, '이전 소식 {r}개 더 보기' if ko else 'Show {r} older updates')
    old = sorted((d for d in PLACES), key=lambda d: (d['checked'], d['name']))[:5]
    li_old = ''.join(f'<li>{plink(lang, d["id"], 0)} <span>{ldate(lang, d["checked"])}</span></li>' for d in old)
    if lang == 'ko':
        body = (f'<p class="crumb"><a href="./">홈</a> / 새 소식</p><h1>새 소식: 새로 추가된 곳과 바뀐 정보</h1>'
                f'<p class="lede">새로 올린 곳과 고친 내용을 날짜순으로 적어 둬요.</p>'
                f'<h2>최근 추가된 곳</h2>{li_add}'
                f'<h2>바뀐 정보</h2>{li_ch}'
                f'<h2>확인한 지 오래된 곳</h2><p>출처를 확인한 날이 오래된 코트예요. 최근에 다녀오셨다면 바뀐 점을 알려 주세요.</p><ul class="list plain">{li_old}</ul>'
                f'<h2>제보하기</h2><p>{KAKAO["ko"]}이나 인스타그램 {IG} DM으로 보내 주세요. <a href="contact.html">제보하는 법</a>에 보내면 좋은 내용을 정리해 뒀어요.</p>')
        return shell('ko', 0, 'updates.html', 'en/updates.html', '새 소식: 새로 추가된 피클볼 코트와 바뀐 정보 | 피클볼 지도',
                     '피클볼 지도에 새로 추가된 코트와 클럽, 요금이나 운영 시간이 바뀐 곳을 날짜순으로 정리했어요.', body, lastmod=SITE_DATE)
    body = (f'<p class="crumb"><a href="./">Home</a> / What\'s new</p><h1>What\'s new: added places and updates</h1>'
            f'<p class="lede">Places we added to the map, and details we corrected after a report or a recheck, newest first.</p>'
            f'<h2>Recently added</h2>{li_add}'
            f'<h2>Updates</h2>{li_ch}'
            f'<h2>Not checked for a while</h2><p>Courts whose sources we checked longest ago. Played there recently? Tell us what changed.</p><ul class="list plain">{li_old}</ul>'
            f'<h2>Send a report</h2><p>Send an Instagram DM to {IG}, or join our {KAKAO["en"]} (in Korean). See <a href="contact.html">how to report</a>.</p>')
    return shell('en', 1, 'en/updates.html', 'updates.html', "What's new: added pickleball courts and updates in Korea",
                 'New pickleball courts and clubs on the map, and recent price and schedule updates, newest first.', body, lastmod=SITE_DATE)
wfile('updates.html', updates('ko'))
wfile('en/updates.html', updates('en'))

def contact(lang):
    if lang == 'ko':
        body = f'''<p class="crumb"><a href="./">홈</a> / 제보와 제휴</p>
<h1>제보와 제휴</h1>
<p class="lede">빠진 코트, 바뀐 요금, 새 모임 소식을 알려 주세요.</p>
<h2>보내는 곳</h2>
<ul>
<li>카카오톡 오픈채팅: {KAKAO["ko"]}</li>
<li>인스타그램 DM: {IG}</li>
</ul>
<h2>이렇게 보내 주시면 빨라요</h2>
<ul>
<li>장소 이름 (코트 페이지 주소를 붙여 주시면 더 좋아요)</li>
<li>바뀐 내용 (요금, 운영 시간, 예약 방법, 패들 대여 등)</li>
<li>확인한 곳 (예약 페이지 링크, 안내문 사진)과 확인한 날짜</li>
</ul>
<h2>반영하는 방법</h2>
<ul>
<li>보내 주신 내용은 예약 페이지나 공식 안내로 다시 확인한 뒤 고쳐요. 확인이 안 되는 내용은 '확인 필요'로 남겨요.</li>
<li>고친 내용은 <a href="updates.html">새 소식</a>에 날짜와 함께 올리고, 코트 페이지의 '마지막 확인일'도 바꿔요.</li>
</ul>
<h2 id="partner">제휴 문의</h2>
<p>대회, 코트, 레슨, 용품 관련 제휴 문의는 이메일 {MAIL}, {KAKAO["ko"]}, 인스타그램 DM {IG}로 받아요.</p>
<h3 id="ads">광고 안내</h3>
<ul>
<li><b>광고 자리</b>: 지도 페이지(PC, 휴대폰)와 코트 페이지에 실려요. 정확한 자리는 문의 주시면 안내해 드려요.</li>
<li><b>이런 홍보에 맞아요</b>: 피클볼 코트, 용품, 레슨, 대회</li>
<li><b>누가 보나요</b>: 전국 피클볼 코트와 모임을 찾는 분들이 보는 페이지예요. 영어 지도도 있어서 한국에 사는 외국인도 봐요.</li>
<li><b>문의할 때 알려 주세요</b>: 업체(또는 대회) 이름, 홍보하고 싶은 내용, 원하는 기간</li>
<li><b>기간과 비용</b>: 문의 주시면 안내해 드려요.</li>
<li><b>약속</b>: 광고는 "광고"라고 표시해요. 지도와 목록의 정보와 순서는 광고 여부와 관계없이 똑같이 정리해요.</li>
</ul>
<h2 id="rights">정보 이용 안내</h2>
<ul>
<li>이 사이트의 코트 목록, 요금 정리, 지도 데이터는 pickle_lab이 직접 조사하고 정리한 것이에요.</li>
<li>개인적으로 보거나 링크를 친구, 모임에 공유하는 것은 자유롭게 하셔도 돼요.</li>
<li>블로그나 SNS에 일부를 인용할 때는 출처(pickle_lab)와 링크를 함께 적어 주세요.</li>
<li>목록이나 지도 데이터를 통째로 또는 반복해서 복사하거나, 크롤링 같은 자동 수집으로 가져가 다른 사이트, 앱, 서비스에 쓰는 것은 허락 없이 할 수 없어요.</li>
<li>AI 학습을 위한 수집도 허락하지 않아요.</li>
<li>함께 쓰고 싶은 곳이 있으면 이메일 {MAIL}로 먼저 연락 주세요.</li>
</ul>'''
        return shell('ko', 0, 'contact.html', 'en/contact.html', '제보와 제휴 문의, 정보 이용 안내 | 피클볼 지도',
                     '빠진 피클볼 코트나 바뀐 요금을 카카오톡 오픈채팅이나 인스타그램으로 알려 주세요. 제휴 문의와 사이트 정보 이용 안내도 함께 있어요.', body, lastmod=SITE_DATE)
    body = f'''<p class="crumb"><a href="./">Home</a> / Contact</p>
<h1>Contact and reports</h1>
<p class="lede">Found a missing court, a new price or new opening hours? Let us know. Reports from people who play there keep this map accurate.</p>
<h2>Where to send it</h2>
<ul>
<li>Instagram DM: {IG}</li>
<li>{KAKAO["en"]} (the chat is in Korean)</li>
</ul>
<h2>What helps</h2>
<ul>
<li>The place name (a link to its court page is even better)</li>
<li>What changed (price, hours, booking, paddle rental)</li>
<li>Where you saw it (booking page link or a photo of the notice) and the date</li>
</ul>
<h2>What happens next</h2>
<ul>
<li>We check the report against the booking page or an official notice before changing anything. Details we cannot confirm stay marked "Not confirmed".</li>
<li>Changes are listed on <a href="updates.html">What's new</a> with the date, and the court page's "Last checked" date is updated.</li>
</ul>
<h2 id="partner">Partnerships</h2>
<p>For partnership inquiries about tournaments, courts, coaching or equipment, contact us by email at {MAIL}, {KAKAO["en"]} (in Korean) or Instagram DM {IG}.</p>
<h3 id="ads">Advertising</h3>
<ul>
<li><b>Spot</b>: on the map page (desktop and mobile) and on court pages. Ask us for the exact spot.</li>
<li><b>Good for</b>: pickleball courts, gear, coaching and tournaments</li>
<li><b>Who sees it</b>: people looking for pickleball courts and clubs across Korea, in Korean and English.</li>
<li><b>When you contact us, tell us</b>: your business or event name, what you want to promote, and for how long</li>
<li><b>Dates and price</b>: ask us and we will let you know.</li>
<li><b>Our promise</b>: ads are labeled as ads. Listings and their order on the map stay the same whether or not a place advertises.</li>
</ul>
<h2 id="rights">Terms of use</h2>
<ul>
<li>The court lists, price summaries, and map data on this site are researched and compiled by pickle_lab.</li>
<li>You are welcome to use the site and share links with friends and groups.</li>
<li>When you quote part of it on a blog or social media, please credit pickle_lab with a link.</li>
<li>Copying the lists or map data in bulk or repeatedly, or collecting them with scrapers or other automated tools for another site, app or service, is not allowed without permission.</li>
<li>Collecting this content to train AI models is not allowed.</li>
<li>To work with the data, email us first at {MAIL}.</li>
</ul>'''
    return shell('en', 1, 'en/contact.html', 'contact.html', 'Contact, reports and terms of use | pickle_lab',
                 'Report a missing pickleball court or a price change on Instagram or KakaoTalk, and read the terms of use for this site.', body, lastmod=SITE_DATE)
wfile('contact.html', contact('ko'))
wfile('en/contact.html', contact('en'))

# ---------- privacy policy and about pages (before applying for AdSense, 2026-12-12) ----------
PRIVACY_DATE = '2026-12-16'  # 개인정보처리방침 시행일: 내용을 바꾸면 이 날짜도 바꾼다
GA_OPT = '<a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener">'
def privacy(lang):
    if lang == 'ko':
        body = f'''<p class="crumb"><a href="./">홈</a> / 개인정보처리방침</p>
<h1>개인정보처리방침</h1>
<p class="lede">pickle_lab(이하 '이 사이트')은 방문자의 개인정보를 소중히 다뤄요. 회원가입은 없고, 오픈플레이 모집판에서만 이름, 성별, 레벨, 연락받을 전화번호, 4자리 비밀번호, DUPR(선택)을 받아요. 이메일은 받지 않아요. 아래는 이 사이트가 쓰는 오픈플레이 모집판, 방문 통계, 브라우저 저장 기능, 광고, 문의 처리에 관한 안내예요.</p>
<h2>1. 직접 받는 정보</h2>
<ul>
<li>회원가입, 로그인, 댓글이 없어요. 입력 양식은 오픈플레이 모집판 신청 화면에만 있어요 (아래 2번).</li>
<li>지도의 '내 위치' 버튼을 누를 때만 브라우저에 위치를 요청해요. 위치는 가까운 순 정렬과 지도 표시에만 쓰고 이 사이트 서버로 보내거나 저장하지 않아요. 다만 지도를 그 위치로 옮기면 주변 지도 그림을 지도 서비스에서 받아 와요.</li>
</ul>
<h2>2. 오픈플레이 모집판</h2>
<p>코트별 오픈플레이 신청 화면(openplay/)에서 신청할 때만 아래 정보를 받아요.</p>
<ul>
<li><b>받는 항목</b>: 이름(실명, 필수), 성별(남/여, 필수), 레벨(셀프 평가, 필수), 휴대폰 번호(필수), 4자리 비밀번호(필수), DUPR 점수(선택), 이 브라우저에서 만든 무작위 기기 값, 신청 시각과 신청 상태(결제 대기, 확정, 대기, 취소, 늦은 취소), "결제했어요"를 누른 시각. 이메일, 계좌, 카드 정보는 받지 않아요. 휴대폰 번호는 문자 인증을 하지 않고, 이 사이트가 문자를 보내지도 않아요.</li>
<li><b>이용 목적</b>: 코트 운영자의 명단 확인, 정원과 대기 관리, 레벨별, 남녀별 칸 맞추기, 내 신청 취소와 중복 신청 막기. 휴대폰 번호는 코트 사정으로 인한 취소나 일정 변경처럼 문제가 생겼을 때 코트 운영자가 연락하는 데, 그리고 노쇼 기록을 확인하는 데만 써요.</li>
<li><b>공개되는 정보</b>: 이름 가운데 글자를 가린 것(예: 홍*동), 성별, 신청 순서가 그 칸의 신청 목록에 공개돼요 (예: "1. 홍*동 (남)"). 전체 이름은 공개하지 않아요. 코트가 이름 공개를 끄면 인원 수와 남/여 인원 수만 보여요. 신청 화면은 검색 결과에 나오지 않게 설정했어요.</li>
<li><b>기기 값</b>: 서버에는 기기 값을 바꿔 만든 해시만 저장하고, 내 신청을 확인하고 취소하는 데만 써요.</li>
<li><b>4자리 비밀번호</b>: 다른 기기나 브라우저에서 휴대폰 번호와 함께 넣어 내 신청을 불러오는 데만 써요. 원래 숫자는 저장하지 않고 되돌릴 수 없게 암호화한 값만 신청 기록과 함께 저장했다가 같이 지워요. 불러온 기기는 그 신청을 보고 취소할 수 있어요. 비밀번호가 10번 틀리면 30분 동안 막히고, 틀린 횟수는 휴대폰 번호를 해시로 바꾼 값과 함께 하루 동안만 보관해요.</li>
<li><b>보관 기간</b>: 모임 날짜로부터 30일이 지나면 신청 기록(휴대폰 번호 포함)을 지우고, 통계용으로 칸별 인원 숫자만 남겨요. 코트 운영자가 노쇼로 체크한 신청만 노쇼 기록(휴대폰 번호, 기기 해시, 모임 날짜)으로 1년 보관한 뒤 지워요. 운영자가 노쇼 체크를 풀면 바로 지워요.</li>
<li><b>동의를 거부할 권리</b>: 위 정보의 수집과 이용에 동의하지 않을 수 있어요. 다만 동의하지 않으면 신청 화면으로는 신청할 수 없고, 코트에 직접 문의해야 해요.</li>
<li>만 14세 미만은 신청 화면으로 신청할 수 없어요. 보호자가 코트에 직접 신청해 주세요.</li>
</ul>
<h2>3. 코트 운영자에게 주는 정보</h2>
<ul>
<li>신청한 코트의 운영자(대표 관리자와 그가 추가한 관리자)에게 이름(전체), 성별, 레벨, DUPR, 휴대폰 번호, 그 코트의 노쇼 횟수, 신청 순서와 시각, 참석/노쇼, 참가비 입금 여부, 늦은 취소 여부와 취소비 받음 여부를 명단으로 보여 줘요.</li>
<li>운영자는 이 명단을 오픈채팅 공지 등에 복사해 쓸 수 있어요. 복사 기능으로 만든 명단에는 휴대폰 번호가 들어가지 않아요.</li>
</ul>
<h2>4. 코트 관리자 정보와 수정 기록</h2>
<ul>
<li>코트 관리 화면을 쓰는 관리자의 이름(대표 관리자가 붙인 이름)과 관리 링크 키를 저장해요. 키는 해시로만 저장해요.</li>
<li>일정, 칸, 설정, 관리자 추가/회수, 참석/입금/취소비 체크, 직접 추가를 할 때마다 누가, 언제, 무엇을, 이전 값과 새 값을 기록해요. 명단 관련 기록에는 신청자 이름을 넣지 않고 칸과 순서 번호만 남겨요.</li>
<li>수정 기록은 그 코트의 대표 관리자와 이 사이트 운영자만 보고, 1년이 지나면 지워요.</li>
</ul>
<h2>5. 코트 운영자의 계좌 정보</h2>
<ul>
<li>이 사이트는 참가비를 받지 않아요. 참가자가 코트 운영자 계좌로 직접 보내거나, 코트가 쓰는 예약 페이지(예: 네이버 예약)에서 결제해요. 예약 페이지에서 결제하는 경우 그 결제 정보는 이 사이트로 오지 않아요.</li>
<li>대표 관리자가 넣은 은행, 계좌번호, 예금주, 참가비를 참가비 입금 안내에만 써요.</li>
<li>계좌는 그 코트에 확정된 신청(또는 늦은 취소)이 있는 기기의 신청 화면에만 보여요. 검색, 공개 목록, 방문 통계에는 넣지 않아요.</li>
<li>운영자가 계좌를 지우거나 코트가 모집판을 그만 쓰면 지워요. 계좌 변경 기록에는 계좌번호 뒤 4자리만 남겨요.</li>
</ul>
<h2>6. 제보와 문의로 받는 정보</h2>
<ul>
<li>카카오톡 오픈채팅, 인스타그램 DM, 이메일({MAIL})로 제보나 문의를 보내시면, 보내신 내용과 그 서비스의 계정 이름 또는 이메일 주소를 받게 돼요.</li>
<li>이 정보는 제보 내용을 확인하고 답하는 데만 써요.</li>
<li>제보 반영이나 답변이 끝난 뒤 최대 1년까지 보관할 수 있고, 그 뒤에는 지워요.</li>
<li>다른 곳에 넘기거나 팔지 않아요.</li>
<li>메시지는 카카오, 메타(인스타그램), 네이버(이메일) 같은 각 서비스를 거쳐 오고, 그 서비스의 개인정보처리방침이 함께 적용돼요.</li>
</ul>
<h2>7. 방문 통계</h2>
<ul>
<li><b>구글 애널리틱스 4 (Google Analytics)</b>: 어떤 페이지를 많이 보는지, 어떤 경로로 들어오는지 알기 위해 써요. 구글이 쿠키로 방문한 페이지, 기기와 브라우저 종류, 대략적인 지역, 유입 경로 같은 정보를 모아요. 이름이나 연락처는 모으지 않아요. 구글이 정보를 쓰는 방법은 <a href="https://policies.google.com/technologies/partner-sites?hl=ko" target="_blank" rel="noopener">구글 안내</a>에 있어요. {GA_OPT}구글 애널리틱스 차단 브라우저 부가기능</a>으로 수집을 막을 수 있어요.</li>
<li><b>GoatCounter</b>: 페이지 조회수와 바닥글의 누적 방문자 수를 세는 데 써요. 쿠키를 쓰지 않는 통계 도구예요.</li>
<li>오픈플레이 모집판의 신청과 취소 횟수를 구글 애널리틱스 이벤트로 세지만, 이름, 성별, DUPR, 계좌는 보내지 않아요. 코트 관리 화면에는 방문 통계와 광고를 넣지 않아요.</li>
</ul>
<h2>8. 광고 (구글 애드센스)</h2>
<p>이 사이트는 운영비를 위해 구글 애드센스 광고를 넣을 예정이에요. 광고가 표시되면 아래 내용이 적용돼요.</p>
<ul>
<li>구글을 포함한 제3자 광고 업체는 쿠키를 써서 방문자가 이 사이트나 다른 사이트를 방문한 기록을 바탕으로 광고를 보여 줘요.</li>
<li>구글은 광고 쿠키로 이 사이트와 다른 사이트 방문 기록에 맞는 광고를 방문자에게 보여 줄 수 있어요. 자세한 내용은 <a href="https://policies.google.com/technologies/ads?hl=ko" target="_blank" rel="noopener">구글의 광고 쿠키 안내</a>에 있어요.</li>
<li><a href="https://adssettings.google.com" target="_blank" rel="noopener">구글 광고 설정</a>에서 맞춤 광고를 끌 수 있어요. 다른 광고 업체의 맞춤 광고 쿠키는 <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener">www.aboutads.info</a>에서 끌 수 있어요.</li>
<li>광고는 "광고"로 표시하고, 지도와 목록의 정보와 순서는 광고와 관계없이 똑같이 정리해요.</li>
</ul>
<h2>9. 브라우저에만 저장하는 정보</h2>
<ul>
<li>'자주 가는 곳'으로 저장한 장소, 지도와 목록 중 마지막으로 고른 화면, PC 목록 칸 너비, 사용법 안내를 이미 봤는지를 방문자 브라우저의 로컬 저장소(localStorage)에 저장해요.</li>
<li>인터넷이 끊겨도 페이지를 볼 수 있도록 방문한 페이지를 브라우저 캐시에 저장해요 (서비스 워커).</li>
<li>오픈플레이 모집판 신청 화면에서는 무작위 기기 값과 마지막으로 쓴 이름, 성별, 레벨, DUPR을 저장해 다음 신청 때 자동으로 넣어요. 기기 값은 신청과 취소 때 서버로 보내고, 서버에는 해시로만 저장해요.</li>
<li>그 밖의 정보는 이 사이트 서버로 보내지 않아요. 브라우저의 사이트 데이터 삭제로 언제든 지울 수 있어요.</li>
</ul>
<h2>10. 외부 서비스</h2>
<ul>
<li>글꼴은 구글 폰트(fonts.googleapis.com)에서, 지도는 카카오맵(dapi.kakao.com)에서 불러와요. 카카오맵을 쓸 수 없을 때는 예비 지도 프로그램(Leaflet)을 cdnjs(Cloudflare)에서 불러와요. 이때 방문자의 IP 주소 같은 접속 정보가 그 서비스에 전달돼요.</li>
<li>사이트는 GitHub Pages로 운영해요. GitHub는 보안과 운영을 위해 접속 기록을 남길 수 있어요.</li>
<li><b>처리를 맡기는 곳</b>: 오픈플레이 모집판의 신청(휴대폰 번호 포함), 노쇼 기록, 관리자, 수정 기록, 계좌 정보는 Supabase(데이터베이스, 서울 리전)에 저장해요. Supabase는 운영을 위해 IP 주소 같은 접속 기록을 남길 수 있어요.</li>
<li>코트 페이지의 네이버 지도, 구글 지도, 예약 페이지 같은 바깥 링크로 이동하면 그 사이트의 개인정보처리방침이 적용돼요.</li>
</ul>
<h2>11. 쿠키를 거부하는 방법</h2>
<p>브라우저 설정에서 쿠키를 막거나 지울 수 있어요. 쿠키를 막아도 지도와 코트 정보는 그대로 볼 수 있어요.</p>
<h2>12. 아동의 개인정보</h2>
<p>신청 화면으로는 만 14세 미만 아동의 개인정보를 받지 않아요. 보호자가 코트에 직접 신청하면, 코트 운영자가 보호자 동의를 받은 뒤 명단에 추가해요.</p>
<h2>13. 방문자의 권리와 문의</h2>
<ul>
<li>보내신 제보나 문의 내용을 확인하거나 지워 달라고 요청할 수 있어요.</li>
<li>오픈플레이 신청은 신청한 기기의 신청 화면에서 직접 취소할 수 있어요. 다른 기기에서는 휴대폰 번호와 4자리 비밀번호로 내 신청을 불러온 뒤 취소할 수 있어요. 비밀번호를 잊었다면 코트 운영자나 아래 연락처로 요청해 주세요.</li>
<li>개인정보 보호 담당: pickle_lab, 이메일 {MAIL}</li>
<li>개인정보 침해 신고와 상담은 <a href="https://privacy.kisa.or.kr" target="_blank" rel="noopener">개인정보침해신고센터</a>(국번 없이 118)에서도 받아요.</li>
</ul>
<h2>14. 바뀌는 경우</h2>
<p>이 방침을 바꾸면 이 페이지에 바뀐 날짜와 함께 올려요.</p>
<p>시행일: {kdate(PRIVACY_DATE)}</p>'''
        return shell('ko', 0, 'privacy.html', 'en/privacy.html', '개인정보처리방침 | 피클볼 지도 pickle_lab',
                     'pickle_lab 피클볼 지도의 개인정보처리방침이에요. 오픈플레이 모집판, 방문 통계, 쿠키, 광고, 제보와 문의로 받은 정보를 어떻게 다루는지 안내해요.', body, lastmod=PRIVACY_DATE)
    body = f'''<p class="crumb"><a href="./">Home</a> / Privacy policy</p>
<h1>Privacy policy</h1>
<p class="lede">pickle_lab ("this site") has no accounts. Only the open play sign-up board asks for your name, gender, level, a phone number for contact, a 4-digit PIN and, optionally, a DUPR rating. We do not ask for your email. This page explains the open play board, visitor statistics, browser storage, advertising and message handling this site uses.</p>
<h2>1. Information we collect directly</h2>
<ul>
<li>There are no accounts, logins or comments. The only form is the open play sign-up page (section 2).</li>
<li>We ask your browser for your location only when you press the My location button on the map. It is used only to sort places by distance and show you on the map; it is not sent to or stored on this site's server. When the map moves there, the map service sends the map images for that area.</li>
</ul>
<h2>2. Open play sign-up board</h2>
<p>We collect the following only when you sign up on a court's open play page (openplay/).</p>
<ul>
<li><b>What we collect</b>: your real name (required), gender (male/female, required), level (self-rated, required), mobile phone number (required), a 4-digit PIN (required), DUPR rating (optional), a random device value created in your browser, the sign-up time and status (payment pending, confirmed, waitlist, cancelled, late cancellation) and when you tapped "I paid". We do not collect email addresses, bank details or card details. Phone numbers are not verified by text message, and this site does not send texts.</li>
<li><b>Why</b>: so the court organizer can check the list, to manage capacity and the waitlist, to balance sessions by level and by gender, and to let you cancel your own sign-up and prevent duplicates. Your phone number is used only by the court organizer to contact you if something comes up, such as a court cancellation or time change, and to check no-show records.</li>
<li><b>What is public</b>: your name with the middle letters hidden (for example J**n), your gender and place in line appear in that session's sign-up list (for example "1. J**n (M)"). Your full name is not made public. If the court turns this off, only the head count and the number of men and women are shown. Sign-up pages are set to stay out of search results.</li>
<li><b>Device value</b>: the server stores only a hash of it, used only to find and cancel your own sign-ups.</li>
<li><b>4-digit PIN</b>: used only to load your sign-ups on another device or browser together with your phone number. The digits themselves are not stored; only a one-way encrypted value is kept with the sign-up record and deleted with it. A device that loads your sign-ups can see and cancel them. After 10 wrong tries, loading is blocked for 30 minutes; the count of wrong tries is kept for one day with a hash of the phone number.</li>
<li><b>How long</b>: sign-up records (including phone numbers) are deleted 30 days after the session date. Only the head count per session is kept for statistics. Only sign-ups the organizer marks as no-shows are kept as no-show records (phone number, device hash, session date) for 1 year and then deleted; they are deleted at once if the organizer removes the no-show mark.</li>
<li><b>Your right to decline</b>: you may decline to give this information. If you do, you cannot sign up on the sign-up page and need to contact the court directly.</li>
<li>Children under 14 cannot sign up on the sign-up page. A parent or guardian should sign up with the court directly.</li>
</ul>
<h2>3. Information shared with the court organizer</h2>
<ul>
<li>The organizers of the court you sign up for (its lead admin and the admins they add) see a list with your full name, gender, level, DUPR, phone number, your no-show count at that court, place in line and sign-up time, attendance or no-show, whether the fee was paid, and whether a late cancellation fee applies and was paid.</li>
<li>Organizers may copy this list, for example into their KakaoTalk open chat. Lists made with the copy button never include phone numbers.</li>
</ul>
<h2>4. Court admins and the change log</h2>
<ul>
<li>We store the name given to each court admin by the lead admin and their admin link key. Keys are stored only as hashes.</li>
<li>Each change to schedules, sessions, settings, admins, attendance, payment and fee checks, or manual sign-ups is logged with who, when, what, and the old and new values. Log entries about the sign-up list do not include names, only the session and place in line.</li>
<li>Only the court's lead admin and the site operator can see the log. Entries are deleted after one year.</li>
</ul>
<h2>5. Court organizers' bank account details</h2>
<ul>
<li>This site does not take payments. Players pay the court organizer directly.</li>
<li>The bank name, account number, account holder and fee entered by the lead admin are used only to show how to pay the fee.</li>
<li>The account is shown only on the sign-up page of a device with a confirmed sign-up (or a late cancellation) at that court. It is never put in search results, public lists or visitor statistics.</li>
<li>It is deleted when the organizer removes it or the court stops using the board. The change log keeps only the last 4 digits of the account number.</li>
</ul>
<h2>6. Reports and messages</h2>
<ul>
<li>When you contact us by KakaoTalk open chat, Instagram DM or email ({MAIL}), we receive your message and your account name or email address on that service.</li>
<li>We use it only to check your report and reply.</li>
<li>We may keep it for up to one year after the report is handled or the question is answered, and delete it after that.</li>
<li>We do not share or sell it.</li>
<li>Messages reach us through Kakao, Meta (Instagram) or Naver (email), and their privacy policies also apply.</li>
</ul>
<h2>7. Visitor statistics</h2>
<ul>
<li><b>Google Analytics 4</b>: we use it to see which pages are read and how visitors find the site. Google uses cookies to collect the pages you visit, your device and browser type, approximate region and referral source. It does not collect your name or contact details. See <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">how Google uses this information</a>. You can block it with the {GA_OPT}Google Analytics opt-out browser add-on</a>.</li>
<li><b>GoatCounter</b>: counts page views and the visitor total in the footer. It does not use cookies.</li>
<li>We count open play sign-ups and cancellations as Google Analytics events, without names, gender, DUPR or bank details. Court admin pages have no visitor statistics or ads.</li>
</ul>
<h2>8. Advertising (Google AdSense)</h2>
<p>We plan to show Google AdSense ads to cover running costs. When ads are shown, the following applies.</p>
<ul>
<li>Third party vendors, including Google, use cookies to serve ads based on your prior visits to this site or other websites.</li>
<li>Google's use of advertising cookies enables it and its partners to serve ads to you based on your visits to this site and other sites on the internet. See <a href="https://policies.google.com/technologies/ads" target="_blank" rel="noopener">how Google uses cookies in advertising</a>.</li>
<li>You can opt out of personalized advertising in <a href="https://adssettings.google.com" target="_blank" rel="noopener">Google Ads Settings</a>. You can opt out of other vendors' cookies for personalized advertising at <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener">www.aboutads.info</a>.</li>
<li>Ads are labeled as ads. Listings and their order stay the same whether or not a place advertises.</li>
</ul>
<h2>9. Stored only in your browser</h2>
<ul>
<li>Places you save as favorites, whether you last chose the map or the list, the list width on desktop and whether you have seen the how-to guide are kept in your browser's local storage (localStorage).</li>
<li>Pages you visit are cached in your browser so they open without a connection (service worker).</li>
<li>On open play sign-up pages, a random device value and the name, gender, level and DUPR you last used are kept so the form fills in next time. The device value is sent when you sign up or cancel, and the server stores only its hash.</li>
<li>Nothing else here is sent to our server. Clear the site data in your browser to remove it at any time.</li>
</ul>
<h2>10. Outside services</h2>
<ul>
<li>Fonts load from Google Fonts (fonts.googleapis.com) and the map loads from Kakao Maps (dapi.kakao.com). If Kakao Maps cannot load, a backup map library (Leaflet) loads from cdnjs (Cloudflare). These services receive connection details such as your IP address.</li>
<li>The site is hosted on GitHub Pages. GitHub may log access for security and operation.</li>
<li><b>Processor</b>: open play sign-ups (including phone numbers), no-show records, admins, the change log and organizers' account details are stored with Supabase (database, Seoul region). Supabase may log connection details such as IP addresses for operation.</li>
<li>Links to Naver Map, Google Maps, booking pages and other sites take you to services with their own privacy policies.</li>
</ul>
<h2>11. Refusing cookies</h2>
<p>You can block or delete cookies in your browser settings. The map and court information still work without cookies.</p>
<h2>12. Children</h2>
<p>The sign-up page does not collect information from children under 14. If a parent or guardian signs up with the court directly, the court organizer adds the child to the list after getting the guardian's consent.</p>
<h2>13. Your rights and contact</h2>
<ul>
<li>You can ask us to show or delete a message you sent.</li>
<li>You can cancel an open play sign-up yourself on the sign-up page of the device you used. On another device, load your sign-ups with your phone number and 4-digit PIN, then cancel. If you forgot the PIN, contact the court organizer or us.</li>
<li>Privacy contact: pickle_lab, {MAIL}</li>
</ul>
<h2>14. Changes</h2>
<p>If we change this policy, we post the new version on this page with the date.</p>
<p>Effective {edate(PRIVACY_DATE)}</p>'''
    return shell('en', 1, 'en/privacy.html', 'privacy.html', 'Privacy policy | pickle_lab Korea pickleball map',
                 'Privacy policy for the pickle_lab pickleball map: the open play board, visitor statistics, cookies, advertising and how we handle reports and messages.', body, lastmod=PRIVACY_DATE)
wfile('privacy.html', privacy('ko'))
wfile('en/privacy.html', privacy('en'))

N_COURT = sum(d['kind'] == 'court' for d in L); N_PUBLIC = sum(d['kind'] == 'public' for d in L); N_CLUB = sum(d['kind'] == 'club' for d in L)
N_REGION = len({d['region'] for d in L})
def about(lang):
    if lang == 'ko':
        body = f'''<p class="crumb"><a href="./">홈</a> / 사이트 소개</p>
<h1>pickle_lab 피클볼 지도 소개</h1>
<p class="lede">pickle_lab은 전국 피클볼 코트와 클럽, 대회 일정을 한곳에 모은 지도예요.</p>
<h2>무엇이 있나요</h2>
<ul>
<li>피클볼장 {N_COURT}곳과 공공 코트 {N_PUBLIC}곳: 요금, 오픈플레이, 패들 대여, 예약 방법 (<a href="courts/">코트 목록</a>)</li>
<li>클럽 {N_CLUB}곳: 모이는 곳, 요일과 시간, 게스트 참여 방법</li>
{f'<li>다가오는 대회 {len(SCHED)}건 (<a href="schedule.html">대회 일정</a>)</li>' if SCHED else ''}
<li>오픈플레이 되는 곳 (<a href="guide/solo.html">오픈플레이</a>), 패들 없이 칠 수 있는 곳 (<a href="guide/paddle.html">패들 대여</a>), 레슨과 원데이 클래스 (<a href="guide/lessons.html">레슨</a>)</li>
<li>한국에 사는 외국인과 여행자를 위한 <a href="en/">영어 지도</a></li>
</ul>
<h2>정보를 모으는 방법</h2>
<ul>
<li>예약 페이지, 공식 안내, 공개 채널을 직접 보고 정리해요.</li>
<li>코트와 클럽 페이지마다 마지막으로 확인한 날짜를 적어요.</li>
<li>확인하지 못한 내용은 지어내지 않고 '확인 필요'로 남겨요.</li>
<li>방문자 제보는 예약 페이지나 공식 안내로 다시 확인한 뒤 고치고, 고친 내용은 <a href="updates.html">새 소식</a>에 날짜와 함께 올려요.</li>
</ul>
<h2>지키는 원칙</h2>
<ul>
<li>광고나 제휴 여부는 지도와 목록의 정보와 순서에 영향을 주지 않아요.</li>
<li>클럽 페이지에는 개인 전화번호를 싣지 않고, 클럽이 공개한 채널만 안내해요.</li>
<li>방문자 개인정보는 최소한으로 다뤄요. 자세한 내용은 <a href="privacy.html">개인정보처리방침</a>에 있어요.</li>
</ul>
<h2>운영과 연락처</h2>
<ul>
<li>운영: pickle_lab (인스타그램 {IG})</li>
<li>제보와 문의: {KAKAO["ko"]}, 인스타그램 DM, 이메일 {MAIL}</li>
<li>제보하는 법과 제휴 문의는 <a href="contact.html">제보/제휴</a> 페이지에 있어요.</li>
</ul>'''
        return shell('ko', 0, 'about.html', 'en/about.html', '사이트 소개 | 피클볼 지도 pickle_lab',
                     f'pickle_lab은 전국 피클볼장 {N_COURT}곳, 공공 코트 {N_PUBLIC}곳, 클럽 {N_CLUB}곳과 대회 일정을 모은 지도예요. 정보를 모으고 확인하는 방법을 소개해요.', body)
    body = f'''<p class="crumb"><a href="./">Home</a> / About</p>
<h1>About pickle_lab</h1>
<p class="lede">pickle_lab is a map of pickleball courts, clubs and tournaments across Korea. It shows where you can play, what it costs, whether you can join on your own and whether you need your own paddle.</p>
<h2>What is on the site</h2>
<ul>
<li>{N_COURT} pickleball venues and {N_PUBLIC} public courts with prices, open play, paddle rental and booking (<a href="courts/">all courts</a>)</li>
<li>Clubs that take guests (<a href="clubs/">clubs</a>)</li>
<li>A <a href="guide/visitors.html">visitor guide</a> for people new to playing in Korea, and guides to <a href="guide/seoul.html">Seoul by neighborhood</a> and <a href="guide/outside-seoul.html">other cities</a></li>
{f'<li>Upcoming tournaments (<a href="schedule.html">tournament schedule</a>)</li>' if SCHED else ''}
</ul>
<h2>How we collect information</h2>
<ul>
<li>We read booking pages, official notices and public channels ourselves.</li>
<li>Every court page shows the date we last checked it.</li>
<li>We do not guess. Anything we could not confirm is marked "Not confirmed".</li>
<li>We check reports against the booking page or an official notice before changing anything, and list changes on <a href="updates.html">What's new</a>.</li>
</ul>
<h2>Our principles</h2>
<ul>
<li>Ads and partnerships never change the information or order of listings.</li>
<li>Club pages never show personal phone numbers, only the public channels a club shares.</li>
<li>We keep visitor data to a minimum. See the <a href="privacy.html">privacy policy</a>.</li>
</ul>
<h2>Who runs it and how to reach us</h2>
<ul>
<li>Run by pickle_lab (Instagram {IG})</li>
<li>Reports and questions: Instagram DM, {KAKAO["en"]} (in Korean) or email {MAIL}</li>
<li>See <a href="contact.html">Contact</a> for how to report a change.</li>
</ul>'''
    return shell('en', 1, 'en/about.html', 'about.html', 'About | pickle_lab Korea pickleball map',
                 f'pickle_lab maps {N_COURT} pickleball venues and {N_PUBLIC} public courts in Korea. How we collect and check prices, open play and paddle rental.', body)
wfile('about.html', about('ko'))
wfile('en/about.html', about('en'))

# ---------- schedule pages and calendar feeds (only when events.json has entries) ----------
def ics_text(lang):
    from datetime import datetime, timezone
    def esc_i(t): return t.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')
    def fold(line):
        b = line.encode(); out = []
        while len(b) > 74:
            cut = 74
            while (b[cut] & 0xC0) == 0x80: cut -= 1  # do not split a UTF-8 character
            out.append(b[:cut].decode()); b = b' ' + b[cut:]
        out.append(b.decode()); return '\r\n'.join(out)
    t = lambda s: s.replace('-', '').replace(':', '') + '00'
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    name = 'pickle_lab 피클볼 대회 일정' if lang == 'ko' else 'pickle_lab pickleball tournaments'
    L2 = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//pickle_lab//schedule//' + lang.upper(), 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
          'X-WR-CALNAME:' + name, 'X-WR-TIMEZONE:Asia/Seoul', 'REFRESH-INTERVAL;VALUE=DURATION:P1D', 'X-PUBLISHED-TTL:P1D',
          'BEGIN:VTIMEZONE', 'TZID:Asia/Seoul', 'BEGIN:STANDARD', 'DTSTART:19700101T000000', 'TZOFFSETFROM:+0900', 'TZOFFSETTO:+0900', 'TZNAME:KST', 'END:STANDARD', 'END:VTIMEZONE']
    for v in SCHED:
        d = BYID.get(v.get('place') or '')
        loc = (d['addr'] if lang == 'ko' else (EN[d['id']][2] if d['id'] in EN else CLUB_EN.get(d['id'], ['', ''])[1])) if d else v.get('where_' + lang, '')
        extra = [x for x in (ev_line(lang, v, 'host'), ev_line(lang, v, 'fee'), EV_LABEL['reg'][0 if lang == 'ko' else 1] + ': ' + ev_reg(lang, v), v.get('note_' + lang)) if x]
        desc = '\n'.join(extra + [('출처: ' if lang == 'ko' else 'Source: ') + v['src'] + ' ' + v['url'], '최신 정보는 주최 측 안내를 확인하세요.' if lang == 'ko' else 'Check with the organizer before you go.'])
        url = v['url']
        L2 += ['BEGIN:VEVENT', f'UID:{v["id"]}@{SITE_URL.split("//")[1]}', 'DTSTAMP:' + stamp]
        if 'T' in v['start']:
            L2 += ['DTSTART;TZID=Asia/Seoul:' + t(v['start']), 'DTEND;TZID=Asia/Seoul:' + t(v['end'])]
        else:  # all-day: DTEND is the day after the last day
            nxt = (_dt.strptime(v['end'], '%Y-%m-%d') + _td(days=1)).strftime('%Y%m%d')
            L2 += ['DTSTART;VALUE=DATE:' + v['start'].replace('-', ''), 'DTEND;VALUE=DATE:' + nxt]
        if v.get('rrule'): L2.append('RRULE:' + v['rrule'])
        L2 += ['SUMMARY:' + esc_i(v[lang]), 'DESCRIPTION:' + esc_i(desc)]
        if loc: L2.append('LOCATION:' + esc_i(loc))
        if url: L2.append('URL:' + url)
        L2.append('END:VEVENT')
    L2.append('END:VCALENDAR')
    return '\r\n'.join(fold(x) for x in L2) + '\r\n'

EV_LABEL = {'host': ('주최', 'Organizer'), 'fee': ('참가비', 'Entry fee'), 'reg': ('접수', 'Registration')}
WD_L = {'ko': ['월', '화', '수', '목', '금', '토', '일'], 'en': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']}
def ev_when(lang, v):
    WD = WD_L[lang]; st, en = v['start'], v['end']
    wd = lambda x: WD[_dt.strptime(x[:10], '%Y-%m-%d').weekday()]
    if 'T' not in st:
        a = f'{ldate(lang, st)} ({wd(st)})'
        return a if st == en else a + f' ~ {ldate(lang, en)} ({wd(en)})'
    m = re.search(r'BYDAY=([A-Z,]+)', v.get('rrule', ''))
    if m:
        days = ', '.join(WD[['MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU'].index(x)] for x in m.group(1).split(','))
        return f'매주 {days} {st[11:]}~{en[11:]} ({ldate(lang, st[:10])}부터)' if lang == 'ko' else f'Every {days}, {st[11:]}~{en[11:]} (from {edate(st[:10])})'
    return f'{ldate(lang, st[:10])} ({wd(st)}) {st[11:]}~{en[11:]}'
def ldt(lang, x):  # registration time: month, day and time (year only when it is not the update year)
    y, m, d = x[:10].split('-'); t = x[11:16]
    if lang == 'ko': return (f'{y}년 ' if y != TODAY_KST[:4] else '') + f'{int(m)}월 {int(d)}일 {t}'
    return edate(x[:10]).replace(f', {y}', '' if y == TODAY_KST[:4] else f', {y}') + ' ' + t
def ev_reg(lang, v):
    return f'{ldt(lang, v["reg_start"])} ~ {ldt(lang, v["reg_end"])}' + (f' ({v["reg_" + lang]})' if v.get('reg_' + lang) else '')
def ev_geo(v):  # lat, lng, region, approx
    d = BYID.get(v.get('place') or '')
    return (d['lat'], d['lng'], d['region'], bool(d.get('approx'))) if d else (v['lat'], v['lng'], v['region'], bool(v.get('approx')))
def ev_days(v):  # weekday letters the event covers, for the map's day filter
    a = _dt.strptime(v['start'][:10], '%Y-%m-%d'); b = _dt.strptime(v['end'][:10], '%Y-%m-%d'); out = ''
    while a <= b and len(out) < 7:
        c = '월화수목금토일'[a.weekday()]
        if c not in out: out += c
        a += _td(days=1)
    return out
def ev_line(lang, v, k):
    x = v.get(k + '_' + lang) or (v.get(k) if k == 'host' else '')
    return (EV_LABEL[k][0 if lang == 'ko' else 1] + ': ' + x) if x else ''

def _tail_paren(t):  # "main (extra)" -> ("main", "extra"); only a bracket that closes the text at the top level
    t = (t or '').strip()
    if not t.endswith(')'): return t, ''
    dep = 0
    for i in range(len(t) - 1, -1, -1):
        dep += {')': 1, '(': -1}.get(t[i], 0)
        if dep == 0:
            return (t[:i].rstrip(), t[i + 1:-1]) if i > 0 and t[i - 1] == ' ' else (t, '')
    return t, ''

def ev_card(lang, v, depth, title=True):
    """one tournament as a card: date, a label/value table, notes as bullets, then a big organizer button.
    Used on the schedule page (the calendar dialog copies it) and on each event page."""
    ko = lang == 'ko'
    L = lambda k, x: f'<div><dt>{k}</dt><dd>{x}</dd></div>'
    pl = plink(lang, v['place'], depth) if v.get('place') else ''
    where = pl or e(v.get('where_' + lang) or '')
    rows = ''
    if where: rows += L('장소' if ko else 'Venue', where)
    host = v.get('host_' + lang) or v.get('host')
    if host: rows += L(EV_LABEL['host'][0 if ko else 1], e(host))
    fee = v.get('fee_' + lang) or ''
    if fee:
        main, sub = _tail_paren(fee)
        parts = [x for x in main.split(', ')] if main.count(', ') >= 2 else [main]
        rows += L(EV_LABEL['fee'][0 if ko else 1], '<br>'.join(e(x if ko else x[:1].upper() + x[1:]) for x in parts) + (f'<small>{e(sub)}</small>' if sub else ''))
    reg = f'{ldt(lang, v["reg_start"])} ~ {ldt(lang, v["reg_end"])} <i class="evst" data-rs="{v["reg_start"]}" data-re="{v["reg_end"]}"></i>'
    if v.get('reg_' + lang): reg += f'<small>{"신청" if ko else "Sign up"}: {e(v["reg_" + lang])}</small>'
    rows += L(EV_LABEL['reg'][0 if ko else 1], reg)
    note = v.get('note_' + lang) or ''
    items = [x.strip().rstrip('.') for x in re.split(r'(?<=[^\d])\. ', note) if x.strip()]
    notes = ('<ul class="evc-note">' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul>') if items else ''
    go = (f'<a class="btn evc-go" href="{e(v["url"])}" target="_blank" rel="noopener"><span>{"주최 측 안내 보고 신청하기" if ko else "Organizer page and sign-up"}</span>'
          f'<small>{e(v["src"])}{"" if ko else " (in Korean)"}</small><i aria-hidden="true">&#8599;</i></a>')
    head = f'<b><a href="{rel(depth, ("events/" if ko else "en/events/") + v["id"] + ".html")}">{e(v[lang])}</a></b>' if title else ''
    return f'{head}<p class="evc-when">{e(ev_when(lang, v))}</p><dl class="evc">{rows}</dl>{notes}{go}'

def ev_calendar(lang):  # every month from this one to the last event, stacked (phones) or two side by side (PC), like a flight date picker; chips open the event details
    import calendar as _cal
    ko = lang == 'ko'
    days = {}
    for v in SCHED:
        a = _dt.strptime(v['start'][:10], '%Y-%m-%d'); b = _dt.strptime(v['end'][:10], '%Y-%m-%d')
        while a <= b:
            days.setdefault(a.strftime('%Y-%m-%d'), []).append((v, a.strftime('%Y-%m-%d') != v['start'][:10]))
            a += _td(days=1)
    y, m = int(TODAY_KST[:4]), int(TODAY_KST[5:7])
    last = max(max(v['end'][:7] for v in SCHED), f'{y + (m == 12)}-{m % 12 + 1:02d}')  # at least this month and the next
    WD = ['일', '월', '화', '수', '목', '금', '토'] if ko else ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
    head = ''.join(f'<div class="cal-wd">{w}</div>' for w in WD)
    months = ''
    while f'{y}-{m:02d}' <= last:
        cells = ''
        for wk in _cal.Calendar(6).monthdatescalendar(y, m):
            for dd in wk:
                ds = dd.strftime('%Y-%m-%d'); out = dd.month != m
                chips = ''
                if not out:
                    for v, cont in days.get(ds, []):
                        t = '' if ('T' not in v['start'] or cont) else f'<i>{v["start"][11:16]}</i> '
                        chips += (f'<a class="cal-ev{" cls" if v["type"] == "class" else ""}{" cont" if cont else ""}" href="#{v["id"]}" data-ev="{v["id"]}" title="{e(v[lang])}">'
                                  f'{t}{e(v.get("short_" + lang) or v[lang])}</a>')
                cls = 'cal-d' + (' out' if out else '') + (' sun' if dd.weekday() == 6 else ' sat' if dd.weekday() == 5 else '')
                cells += f'<div class="{cls}" data-d="{ds}"><span class="cal-n">{dd.day}</span>{chips}</div>'
        title = f'{y}년 {m}월' if ko else f'{_cal.month_name[m]} {y}'
        months += f'<section class="cal-m" data-m="{y}-{m:02d}"><h3 class="cal-t">{title}</h3><div class="cal-g">{head}{cells}</div></section>'
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    nav = f'<div class="cal-bar"><span class="cal-key"><i class="cal-dot"></i>{"대회" if ko else "Tournament"}</span></div>'
    dlg = f'<dialog class="cal-dlg"><button type="button" class="cal-x" aria-label="{"닫기" if ko else "Close"}">&#215;</button><div></div></dialog>'
    return f'<div class="cal">{nav}<div class="cal-ms">{months}</div></div>{dlg}'

def schedule(lang):
    depth = 0 if lang == 'ko' else 1
    ics = 'schedule.ics' if lang == 'ko' else 'en/schedule.ics'
    web = 'webcal://' + SITE_URL.split('//')[1] + '/' + ics
    WD = ['월', '화', '수', '목', '금', '토', '일'] if lang == 'ko' else ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    BY = {'MO': 0, 'TU': 1, 'WE': 2, 'TH': 3, 'FR': 4, 'SA': 5, 'SU': 6}
    when = lambda v: ev_when(lang, v)
    secs = ''
    for tkey, (tk, te) in EV_TYPES.items():
        evs = sorted((v for v in SCHED if v['type'] == tkey), key=lambda v: v['start'])
        if not evs: continue
        lis = ''
        for v in evs:
            lis += f'<li class="evc-li" data-end="{v["end"][:10]}" id="{v["id"]}">' + ev_card(lang, v, 0 if lang == 'ko' else 1) + '</li>'
        secs += f'<h2>{tk if lang == "ko" else te}</h2><ul class="list plain">{lis}</ul>'
    cal = ev_calendar(lang)
    if lang == 'ko':
        body = (f'<p class="crumb"><a href="./">홈</a> / 일정</p><h1>피클볼 대회 일정</h1>'
                f'<p class="lede sch-lede">신청 전에 주최 측 안내를 꼭 확인하세요.</p>' + cal
                + f'<p class="sch-btns"><a class="btn ghost" href="./#events">지도에서 대회만 보기</a><a class="btn" href="{web}">캘린더에 구독하기</a><a class="btn ghost" href="schedule.ics">일정 파일 받기 (.ics)</a></p>'
                f'<details class="sch-how"><summary>구독 방법 보기</summary><p class="small">구독하면 바뀐 일정도 따라 바뀌어요(구글 캘린더는 반영까지 시간이 걸릴 수 있어요). 아이폰은 위 "캘린더에 구독하기" 버튼을 누르면 돼요. 갤럭시와 안드로이드는 컴퓨터에서 구글 캘린더(calendar.google.com)를 열고 다른 캘린더 추가 > URL로 추가에 {e(SITE_URL + "/" + ics)} 를 넣으세요. 그러면 휴대폰의 구글 캘린더와, 구글 계정이 연결된 삼성 캘린더에도 보여요.</p></details>'
                + secs + f'<p>빠진 대회나 바뀐 일정은 <a href="contact.html">제보</a>해 주세요.</p>')
        return shell('ko', 0, 'schedule.html', 'en/schedule.html', '피클볼 대회 일정: 전국 대회 (캘린더 구독) | 피클볼 지도',
                     '다가오는 피클볼 대회 일정을 날짜, 장소, 참가비, 접수 방법까지 모았어요. 캘린더로 구독하면 새 일정도 자동으로 들어와요.', body, lastmod=SITE_DATE)
    body = (f'<p class="crumb"><a href="./">Home</a> / Schedule</p><h1>Pickleball tournaments in Korea</h1>'
            f'<p class="lede sch-lede">Check with the organizer before you sign up.</p>' + cal
            + f'<p class="sch-btns"><a class="btn ghost" href="./#events">See them on the map</a><a class="btn" href="{web}">Subscribe in your calendar</a><a class="btn ghost" href="schedule.ics">Download (.ics)</a></p>'
            f'<details class="sch-how"><summary>How to subscribe</summary><p class="small">Subscribing keeps these tournaments updated in your calendar (Google Calendar can take a while to refresh). On iPhone, tap "Subscribe in your calendar" above. On Galaxy and other Android phones, open Google Calendar (calendar.google.com) on a computer and use Other calendars > From URL with {e(SITE_URL + "/" + ics)}. It then shows in Google Calendar on your phone and in Samsung Calendar if your Google account is linked there.</p></details>'
            + secs + f'<p>Know an upcoming event? <a href="contact.html">Tell us</a>.</p>')
    return shell('en', 1, 'en/schedule.html', 'schedule.html', 'Pickleball tournaments in Korea: dates, venues, entry fees (calendar feed)',
                 'Upcoming pickleball tournaments in Korea with dates, venues, entry fees and sign-up links, plus a calendar feed you can subscribe to.', body, lastmod=SITE_DATE)

def ev_venue(lang, v):  # (venue name, address) for Event markup; where_* is "venue (address)"
    d = BYID.get(v.get('place') or '')
    if d: return pname(lang, d['id']), d['addr']
    m = re.fullmatch(r'(.+?) \((.+)\)', v.get('where_ko') or '')
    name = m.group(1) if m else v.get('where_ko')
    if lang != 'ko' and v.get('where_' + lang): name = v['where_' + lang].split(', ', 1)[0]  # where_en is "venue, address"
    return name, (m.group(2) if m else v.get('where_ko'))

def ev_price(v):
    """entry fee in won from fee_ko for Event offers: the first amount written (team fee when both are given), 0 for free,
    None when the text gives no single amount (then the page has no offers)"""
    t = v.get('fee_ko') or ''
    if t.strip() == '무료': return 0
    if '다름' in t or '확인 필요' in t: return None
    m = re.search(r'(\d{1,3}(?:,\d{3})+|\d+)\s*원', t)
    if m: return int(m.group(1).replace(',', ''))
    m = re.search(r'(\d+)\s*만\s*(?:(\d)\s*천\s*)?원', t)
    if m: return int(m.group(1)) * 10000 + int(m.group(2) or 0) * 1000
    return None

def ev_avail(v):  # sign-up state when the page is built (Korea time): not open yet, open, closed
    now = (_dt.now(_tz.utc) + _td(hours=9)).strftime('%Y-%m-%dT%H:%M')
    return 'https://schema.org/' + ('PreOrder' if now < v['reg_start'] else 'InStock' if now <= v['reg_end'] else 'SoldOut')

def ev_iso(x):  # events.json times are Korean time
    return x if 'T' not in x else x + ':00+09:00'

def event_page(lang, v):
    ko = lang == 'ko'
    depth = 1 if ko else 2
    path = f'events/{v["id"]}.html' if ko else f'en/events/{v["id"]}.html'
    alt = f'en/events/{v["id"]}.html' if ko else f'events/{v["id"]}.html'
    vn, addr = ev_venue(lang, v)
    note = v.get('note_' + lang) or ''
    sched = rel(depth, 'schedule.html' if ko else 'en/schedule.html')
    body = (f'<p class="crumb"><a href="{rel(depth, "" if ko else "en/")}">{"홈" if ko else "Home"}</a> / <a href="{sched}">{"대회 일정" if ko else "Tournaments"}</a></p>'
            f'<h1>{e(v[lang])}</h1><ul class="list plain"><li class="evc-li">' + ev_card(lang, v, depth, title=False) + '</li></ul>'
            f'<p class="btns"><a class="btn ghost" href="{sched}">{"다른 대회 보기" if ko else "More tournaments"}</a></p>'
            f'<p class="small">{"출처" if ko else "Source"}: {e(v["src"])}. ' + ('접수 마감, 참가 자격, 일정은 바뀔 수 있으니 신청 전에 주최 측 안내를 꼭 확인하세요.' if ko else 'Deadlines, eligibility and times can change, so check the organizer page before you sign up.') + '</p>')
    ld = {'@context': 'https://schema.org', '@type': 'Event', 'name': v[lang], 'url': SITE_URL + '/' + path,
          'startDate': ev_iso(v['start']), 'endDate': ev_iso(v['end']),
          'eventStatus': 'https://schema.org/EventScheduled', 'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
          'location': {'@type': 'Place', 'name': vn, 'address': {'@type': 'PostalAddress', 'streetAddress': addr, 'addressCountry': 'KR'}},
          'description': ' '.join(x for x in [ev_line(lang, v, 'fee'), note] if x) or v[lang]}
    # image (Search Console asks for one): no event posters are stored on the site and there is no shared OG image yet,
    # so the site icon (512x512, square, 262,144 px; Google wants 50,000 px or more in 16x9, 4x3 or 1x1)
    ld['image'] = [f'{SITE_URL}/assets/icons/icon-512.png']
    # offers: one per fee group when events.json lists them ("offers": ko, en, price; "fee_from" when that fee starts later
    # than sign-up), else one when the fee is one known amount (Search Console asks for price, priceCurrency, availability)
    price = ev_price(v)
    if v.get('offers'):
        ld['offers'] = [{'@type': 'Offer', 'name': o[lang], 'url': v['url'], 'price': o['price'], 'priceCurrency': 'KRW',
                         'availability': ev_avail(v), 'validFrom': ev_iso(v.get('fee_from') or v['reg_start']),
                         'validThrough': ev_iso(v['reg_end'])} for o in v['offers']]
    elif price is not None:
        ld['offers'] = {'@type': 'Offer', 'url': v['url'], 'price': price, 'priceCurrency': 'KRW', 'availability': ev_avail(v),
                        'validFrom': ev_iso(v['reg_start']), 'validThrough': ev_iso(v['reg_end'])}
    # organizer url: the organizer's own event or sign-up page from events.json (no separate organizer site is stored)
    if v.get('host'): ld['organizer'] = {'@type': 'Organization', 'name': v['host'], 'url': v.get('host_url') or v['url']}
    day = ldate(lang, v['start'][:10])
    title = f'{v[lang]} ({day}) | pickle_lab'
    desc = (f'{day} {vn}에서 열리는 피클볼 대회. ' + '. '.join(x for x in [ev_line(lang, v, 'fee'), '접수: ' + ev_reg(lang, v)] if x)) if ko else \
           (f'Pickleball tournament on {day} at {vn}, Korea. ' + '. '.join(x for x in [ev_line(lang, v, 'fee'), 'Registration: ' + ev_reg(lang, v)] if x))
    return path, shell(lang, depth, path, alt, title, desc, body, ld, lastmod=v['checked'])

SCHED_FILES = ['schedule.html', 'en/schedule.html', 'schedule.ics', 'en/schedule.ics']
if SCHED:
    wfile('schedule.html', schedule('ko')); wfile('en/schedule.html', schedule('en'))
    wfile('schedule.ics', ics_text('ko')); wfile('en/schedule.ics', ics_text('en'))
else:
    for f in SCHED_FILES:
        if os.path.exists(os.path.join(OUT, f)): os.remove(os.path.join(OUT, f))
keep = set()
for v in (x for x in SCHED if x['type'] == 'tournament'):
    for lang in ('ko', 'en'):
        p, t = event_page(lang, v); wfile(p, t); keep.add(p)
for dd in ('events', 'en/events'):  # finished tournaments drop out of SCHED, so their pages go too
    full = os.path.join(OUT, dd)
    for fn in (os.listdir(full) if os.path.isdir(full) else []):
        if f'{dd}/{fn}' not in keep: os.remove(os.path.join(full, fn))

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
KO_ORDER = KO_REGIONS

def open_play(d): return _op(d)   # map rows use the same rule as everything else

def map_rows(lang):
    rows = []
    for d in (L if lang == 'ko' else PLACES + GUEST_CLUBS):
        nv = naver(d) if d['kind'] != 'club' else (d.get('naver') or 'https://map.naver.com/p/search/' + quote(d['name']))
        r = dict(id=d['id'], k=d['kind'], lat=d['lat'], lng=d['lng'], io=d['inout'], pad=d['paddle'], op=open_play(d),
                 ap=bool(d.get('approx')), stale=bool(d.get('stale')), nv=nv, gm=gmap(d),
                 days=d.get('days', ''), ls=bool(d.get('lesson')), gs=bool(d.get('guest')), bg=bool(d.get('beginner')), kp=bool(d.get('kphone')), um=bool(d.get('unmanned')),
                 ad=d.get('added', ''), sp=d.get('promo', ''))
        if lang == 'ko':
            solo, court = split_price(d['price'])
            if d['kind'] == 'court' and solo: pr = [['1인', solo], ['대관', court]]
            else: pr = [['이용료' if d['kind'] == 'public' else '요금', d['price']]]
            r.update(name=d['name'], ko='', rg=d['region'], pr=pr, ar=d['region'] + ' ' + d['gu'],
                     where=d['addr'] if d['addr'].startswith(d['region']) else d['region'] + ' ' + d['gu'] + ' | ' + d['addr'],
                     iot='실내/실외 확인 필요' if d['inout'] == '확인 필요' else d['inout'],
                     cts='' if d['courts'] == '확인 필요' else d['courts'],
                     padt=d['paddle'] + (' - ' + d['paddle_note'] if d.get('paddle_note') else ''),
                     prog=d.get('program') or '', join=d['join'], park=d.get('parking') or '', src='',
                     ch=bool(re.search(r'오픈채팅|open\.kakao|당근 모임', d['join'])))
            r['s'] = ' '.join([d['name'], d['addr'], d['gu'], d['region'], r['prog'], d['join']] + (['클럽 동호회'] if d['kind'] == 'club' else [])).lower()  # '동호회' still finds clubs
        elif d['kind'] == 'club':
            n, area, io, fee, pad, join = CLUB_EN[d['id']]
            r.update(name=n, ko=d['name'], rg=EN_REGION[d['region']], pr=[['Fee', fee]], where=area, ar=area,
                     iot='Indoor/outdoor not confirmed' if d['inout'] == '확인 필요' else io,
                     cts={'3면': '3 courts', '5면 (카펫)': '5 courts (carpet)', '목재 3면': '3 wooden courts'}.get(d['courts']) or (re.sub(r'^(\d+)면$', r'\1 courts', d['courts']) if re.fullmatch(r'\d+면', d['courts']) else ''),  # other court lines need an entry here
                     padt=pad, prog=CLUB_PROG_EN[d['id']], join=join, park='', src='',
                     ch=bool(re.search(r'open chat|open\.kakao', join, re.I)))
            r['s'] = ' '.join([n, d['name'], area, r['rg'], r['prog'], join]).lower()
        else:
            n = EN[d['id']]
            pr = [['Drop-in', n[5]], ['Court', n[6]]] if d['kind'] == 'court' else [['Fee', n[6]]]
            r.update(name=n[0], ko=d['name'], rg=EN_REGION[d['region']], pr=pr, where=n[2], ar=n[1],
                     iot='Indoor/outdoor not confirmed' if d['inout'] == '확인 필요' else n[3],
                     cts='' if n[4] == 'Not confirmed' else n[4], padt=n[7], prog=n[8], join=n[9], park='', src='',
                     ch=bool(re.search(r'open chat|open\.kakao', n[9], re.I)))
            r['s'] = ' '.join([n[0], d['name'], n[2], n[1], r['rg'], n[8], n[9]]).lower()
        if d['kind'] == 'club':  # no phone numbers in club text (owner 2026-12-11)
            r.update(prog=no_phone(r['prog']), join=no_phone(r['join']), where=no_phone(r['where']), s=PHONE_RE.sub('', r['s']),
                     pr=[[k, no_phone(v)] for k, v in r['pr']])
        rows.append(r)
    for v in EVENTS:  # tournaments and classes in the update window
        la, ln, rg, ap = ev_geo(v); d = BYID.get(v.get('place') or '')
        if lang == 'ko': venue = (d['name'] + ' | ' + d['addr']) if d else v['where_ko']
        else: venue = (EN[d['id']][0] + ' | ' + EN[d['id']][2]) if d and d['id'] in EN else v['where_en']
        r = dict(id=v['id'], k='event', lat=la, lng=ln, io='', pad='', op=False, ap=ap, stale=False, ls=v['type'] == 'class', cl=v['type'] == 'class', gs=False, kp=False, um=False, ch=False,
                 days=ev_days(v), ad='', name=v[lang], ko='', rg=rg if lang == 'ko' else EN_REGION[rg], where=venue, iot='', cts='',
                 dt=ev_when(lang, v), st=v['start'][:10], ed=v['end'][:10], rs=v['reg_start'], re=v['reg_end'], rg_t=ev_reg(lang, v),
                 pr=[[EV_LABEL['fee'][0 if lang == 'ko' else 1], v.get('fee_' + lang) or ('확인 필요' if lang == 'ko' else 'Not confirmed')]],
                 host=v.get('host', ''), note=v.get('note_' + lang) or '', sn=v.get('short_' + lang) or v[lang], url=v['url'], et=EV_TYPES[v['type']][0 if lang == 'ko' else 1],
                 chk=ldate(lang, v['checked']), src=v['src'], plc=(d['id'] if d and d['kind'] != 'club' else ''),
                 gm='https://www.google.com/maps/search/?api=1&query=' + quote(f'{la},{ln}'), nv='https://map.naver.com/p/search/' + quote(re.sub(r'\s*\(.*?\)', '', venue.split(' | ')[0])))
        r['s'] = ' '.join([v['ko'], v['en'], venue, r['rg'], v.get('host', ''), '대회 tournament']).lower()
        rows.append(r)
    near = lambda a, b: abs(a['lat'] - b['lat']) < 0.0006 and abs(a['lng'] - b['lng']) < 0.0007
    # clubs that play at a venue share its pin: "venue" in data.json names the court or public place (a list for several);
    # a club with no venue joins the first court or public place within about 60 m, else the first club there
    byid = {r['id']: r for r in rows}
    for i, r in enumerate(rows):
        if r['k'] != 'club': continue
        v = BYID[r['id']].get('venue') or []
        g = [x for x in ([v] if isinstance(v, str) else v) if x in byid]
        if not g:
            h = next((x for x in rows if x['k'] in ('court', 'public') and near(x, r)), None) or next((x for x in rows[:i] if x['k'] == 'club' and not x.get('g') and near(x, r)), None)
            g = [h['id']] if h else []
        if g: r['g'] = g
    # places within about 60 m of each other get a pixel offset slot so pins do not hide each other
    pins = [r for r in rows if not r.get('g')]
    for i, r in enumerate(pins):
        r['off'] = sum(1 for x in pins[:i] if near(x, r))
    return rows

TX = {
 'ko': dict(kinds={'court': '피클볼장', 'public': '공공 코트', 'club': '클럽', 'event': '대회'}, kind1={'court': '피클볼장', 'public': '공공 코트', 'club': '클럽', 'event': '대회', 'cls': '레슨, 원데이 클래스'}, adTag='광고', regions=KO_ORDER,
            region='지역', allRegions='전체 지역', adSlot='이 자리에 소개해 보세요', adSub='피클볼 플레이어에게 코트, 용품, 레슨, 대회를 알려요', adCta='광고 문의 →', adHref='contact.html#partner', sudo='수도권', sudoRegions=['서울', '경기', '인천'], rClear='선택 해제', rDone='닫기', indoor='실내', outdoor='실외', free='무료 패들', open='오픈플레이', chat='오픈채팅',
            tagFree='패들 무료대여', tagPaid='패들 유료대여', tagRent='패들 대여', tagOpen='오픈플레이', tagChat='오픈채팅/모임',
            tagApprox='대략 위치', tagStale='정보 오래됨', paddle='패들', program='운영', join='참여', parking='주차', src='출처',
            details='자세히 보기', naver='네이버 지도', google='구글 지도', naverS='네이버 지도', googleS='구글 지도', googleFirst=False,
            copy='', copied='', count='{n}개 표시 중 (전체 {t}개)', countNear='{n}개, 가까운 순', countEv='대회 {n}개, 날짜순',
            empty='조건에 맞는 곳이 없어요. 필터를 줄여 보세요.', reset='필터 초기화',
            near='가까운 순', nearOff='가까운 순 해제', locating='위치 확인 중',
            locErr='위치를 가져오지 못했어요. 브라우저의 위치 권한을 확인해 주세요.',
            start='all', mstart='sudo', attrib='경계: southkorea-maps (통계청 2013) | 지하철, 한강: <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a> 기여자',
            day='요일', anyDay='모든 요일', today='오늘', dayNames=list('월화수목금토일'), lesson='레슨/원데이 클래스',
            tagLesson='레슨', tagGuest='게스트 참여', tagBeg='초보 환영', tagKphone='한국 번호 필요', tagUnmanned='무인 운영',
            fav='자주 가는 곳', favAdd='자주 가는 곳에 저장', favDel='자주 가는 곳에서 빼기', favEmpty='아직 저장한 곳이 없어요. 카드의 별(☆)을 누르면 이 브라우저에 저장돼요.',
            zIn='확대', zOut='축소', popX='닫기', locate='내 위치', guideL='사용 방법', gPrev='이전', gNext='다음', gDone='시작하기', gSkip='건너뛰기', gClose='닫기',
            guide=[['피클볼 칠 곳을 한눈에', 'PC는 가운데 목록과 오른쪽 지도, 휴대폰은 아래 목록/지도 탭으로 봐요. 핀 색과 그림은 종류예요: 피클볼장(패들), 공공 코트(나무), 클럽(사람), 대회(트로피). 핀은 대략 위치일 수 있어요.'],
                   ['찾고 거르기', '이름이나 동네로 검색하고, 지역과 필터(오픈플레이, 게스트 가능, 무료 패들, 레슨, 실내/실외)로 좁혀요. 휴대폰은 필터 버튼에 모두 있어요.'],
                   ['날짜로 보기', '날짜 칸에서 날짜를 누르면 그 요일에 운영하는 곳만 남아요. 숫자는 그날 갈 수 있는 곳 수, 보라 점은 그날 대회가 있다는 표시예요.'],
                   ['다가오는 대회', '대회 칸에서 D-day와 접수 상태를 보고, 누르면 지도에서 위치를 보여 줘요. 전체 일정은 대회 일정 페이지 달력에 있고, 캘린더로 구독할 수도 있어요.'],
                   ['자주 가는 곳 저장', '카드의 별(☆)을 누르면 자주 가는 곳에 저장돼요. 저장은 이 브라우저 안에만 남아요. 이 안내는 ? 버튼으로 다시 볼 수 있어요.']],
            evReg='접수', evBefore='접수 전', evOpen='접수 중', evClosed='접수 마감', evHost='주최', evWhere='장소', evSignup='신청, 안내 페이지', evCourt='코트 정보', evAll='대회 일정 전체',
            tagNew='새로 추가', more='{n}곳 더 보기 (남은 {r}곳)', newWeek='이번 주 새로 추가된 곳', newRecent='최근 추가된 곳', newMore='새 소식 전체 보기', updates='updates.html', memCourt='이 구장을 쓰는 클럽', memClub='같은 곳의 다른 모임',
            guest='게스트 가능', anyDate='전체', anyDateL='날짜 전체', unit='곳', dateL='날짜', dPrev='이전 날짜', dNext='다음 날짜', evPrev='이전 대회', evNext='다음 대회', newPrev='앞으로', newNext='더 보기', splitL='목록과 지도 폭 조절 (더블클릭하면 원래대로)', evUp='다가오는 대회', evOn='{d} 대회', evMore='대회 {n}개 모두 보기', evMoreS='{n}개 ›',
            noDays='운영 요일을 확인하지 못한 곳 {n}곳', noDaysP='출처에 운영 요일이나 모임 요일이 없어서 위 목록과 지도에서 뺐어요. 가기 전에 운영 여부를 확인해 주세요.', countDay='{d}에 칠 수 있는 곳 {n}개', fKind='종류', fHow='참여 방법', fIO='실내/실외', fArea='지역', fSort='정렬', sortRec='추천 순', unkPrice='요금 확인 필요', filters='필터', fShow='{n}개 보기', onMap='지도에서 보기', daysL='운영 요일', daysC='모임 요일', daysUnk='요일 확인 필요', close='닫기'),
 'en': dict(kinds={'court': 'Private courts', 'public': 'Public courts', 'club': 'Clubs', 'event': 'Tournaments'}, kind1={'court': 'Private court', 'public': 'Public court', 'club': 'Club', 'event': 'Tournament', 'cls': 'One-day class'}, adTag='Ad', regions=[EN_REGION[r] for r in KO_ORDER if r in EN_REGION],
            region='Area', allRegions='All areas', adSlot='Your ad here', adSub='For courts, gear, coaching and tournaments', adCta='Contact us →', adHref='contact.html#partner', sudo='Seoul area', sudoRegions=['Seoul', 'Gyeonggi', 'Incheon'], rClear='Clear', rDone='Done', indoor='Indoor', outdoor='Outdoor', free='Free paddles', open='Open play', chat='Open chat',
            tagFree='Free paddles', tagPaid='Paid paddle rental', tagRent='Paddle rental', tagOpen='Open play', tagChat='Open chat',
            tagApprox='Approx. location', tagStale='May be outdated', paddle='Paddles', program='Program', join='Book', parking='Parking', src='',
            details='Details', naver='Naver Map', google='Google Maps', naverS='Naver Map', googleS='Google Maps', googleFirst=True,
            copy='Copy', copied='Copied', count='Showing {n} of {t}', countNear='{n} places, nearest first', countEv='{n} tournaments by date',
            empty='No matches. Try fewer filters.', reset='Reset filters',
            near='Nearest first', nearOff='Clear distance sort', locating='Finding you',
            locErr='Could not get your location. Check the location permission in your browser.',
            start='sudo', mstart='sudo', attrib='Boundaries: southkorea-maps (Statistics Korea 2013) | Subway, Han River: <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a> contributors',
            day='Day', anyDay='Any day', today='Today', dayNames=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], lesson='Lessons/one-day classes',
            tagLesson='Lessons', tagGuest='Guests OK', tagBeg='Beginners welcome', tagKphone='Korean phone needed', tagUnmanned='Self-service (no staff)',
            fav='My courts', favAdd='Save to my courts', favDel='Remove from my courts', favEmpty='Nothing saved yet. Tap the star (☆) on a card to save it in this browser.',
            zIn='Zoom in', zOut='Zoom out', popX='Close', locate='My location', attribK='Station names: <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a> contributors', guideL='How to use', gPrev='Back', gNext='Next', gDone='Start', gSkip='Skip', gClose='Close',
            guide=[['Places to play, at a glance', 'On a computer the list is in the middle and the map on the right; on a phone, switch with the List and Map tabs at the bottom. Pin colors and icons show the type: private courts (paddle), public courts (tree), clubs (people) and tournaments (trophy). Pins can be approximate.'],
                   ['Search and filter', 'Search by name or area, then narrow down by area and filters (open play, guests OK, free paddles, lessons, indoor or outdoor). On a phone they are all behind the Filters button.'],
                   ['Pick a day', 'Tap a date in the date strip to keep only places that run on that weekday. The number is how many places you can go that day; a purple dot means a tournament that day.'],
                   ['Upcoming tournaments', 'The tournament strip shows the D-day and sign-up state; tap one to see it on the map. The full list and a calendar are on the Tournaments page, and you can subscribe in your calendar app.'],
                   ['Save your courts', 'Tap the star (☆) on a card to save it to My courts. Saved places stay in this browser only. Open this guide again with the ? button.']],
            evReg='Registration', evBefore='Not open yet', evOpen='Open', evClosed='Closed', evHost='Organizer', evWhere='Venue', evSignup='Sign-up page', evCourt='Court info', evAll='All tournaments',
            tagNew='New', more='Show {n} more ({r} left)', newWeek='Added this week', newRecent='Recently added', newMore="See what's new", updates='updates.html', memCourt='Clubs that play here', memClub='Other groups here',
            guest='Guests OK', anyDate='All', anyDateL='Any date', unit='', dateL='Date', dPrev='Earlier dates', dNext='Later dates', evPrev='Earlier tournaments', evNext='Later tournaments', newPrev='Back', newNext='More new places', splitL='Resize list and map (double-click to reset)', evUp='Upcoming tournaments', evOn='Tournaments on {d}', evMore='See all {n} tournaments', evMoreS='All {n} ›',
            noDays='{n} places with unknown days', noDaysP='Our sources do not list their opening days or club days, so they are left out of the list and map above. Check before you go.', countDay='{n} places to play on {d}', fKind='Type', fHow='How to play', fIO='Indoor/outdoor', fArea='Area', fSort='Sort', sortRec='Recommended', unkPrice='Price not confirmed', filters='Filters', fShow='Show {n}', onMap='Show on map', daysL='Opening days', daysC='Club days', daysUnk='Days not confirmed', close='Close'),
}

NOTE = {
 'ko': '태그는 출처에 적힌 곳에만 붙였고, 핀은 대략 위치예요. 내 위치와 저장(☆)은 이 브라우저 안에만 남아요.',
 'en': 'Tags appear only where a source says so, and pins are approximate. Clubs organize in Korean, so message them before you go. Your location and starred places stay in this browser.',
}

def js(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def website_ld():
    # site name shown in Google results (one per domain, read from the home page)
    d = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'pickle_lab',
         'alternateName': ['Play Pickleball Korea', 'playpickleballkorea.com'], 'url': SITE_URL + '/'}
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'

LEAFLET = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min'

# first screen of the map page (owner 2026-12-17): one line, four big links (open play, clubs, tournaments, court rental), list and map below
HERO_COURT_V = ('<svg class="court" viewBox="0 0 200 440" aria-hidden="true"><rect class="co" width="200" height="440"/><rect class="cp" x="16" y="16" width="168" height="408"/>'
                '<rect class="ck" x="16" y="152" width="168" height="136"/><g class="cl" fill="none" stroke-width="3"><rect x="16" y="16" width="168" height="408"/>'
                '<path d="M16 152h168M16 288h168M100 16v136M100 288v136"/></g><path class="cn" d="M6 220h188" stroke-width="5"/><circle class="cb" cx="140" cy="94" r="10"/></svg>')
HERO_COURT_H = ('<svg class="courth" viewBox="0 0 440 136" aria-hidden="true"><rect class="co" width="440" height="136"/><rect class="cp" x="14" y="14" width="412" height="108"/>'
                '<rect class="ck" x="150" y="14" width="140" height="108"/><g class="cl" fill="none" stroke-width="3"><rect x="14" y="14" width="412" height="108"/>'
                '<path d="M150 14v108M290 14v108M14 68h136M290 68h136"/></g><path class="cn" d="M220 4v128" stroke-width="5"/><circle class="cb" cx="84" cy="42" r="9"/></svg>')
def map_hero(lang, rows, h1):
    ko = lang == 'ko'
    n = lambda f: sum(1 for r in rows if f(r))
    court, public, club = (n(lambda r, k=k: r['k'] == k) for k in ('court', 'public', 'club'))
    opn = n(lambda r: r.get('op'))
    tour = sum(1 for v in SCHED if v['type'] == 'tournament')
    if ko:
        sub = f'피클볼장 {court}곳, 공공 코트 {public}곳, 클럽 {club}곳'
        links = [('guide/solo.html', '오픈플레이', f'{opn}곳'), ('#clubs', '동호회/클럽 찾기', f'{club}곳'),
                 ('schedule.html', '대회 일정', f'{tour}개'), ('#courts', '코트 대관', f'{court + public}곳')]
        mapb, listb, pcb, mh = '지도 열기', '목록으로 보기', '지도에서 찾기', '전국 지도'
    else:
        sub = f'{court} private courts, {public} public courts, {club} clubs'
        links = [('guide/visitors.html#open-play', 'Open play', f'{opn} places'), ('#clubs', 'Find a club', f'{club} clubs'),
                 ('schedule.html', 'Tournaments', f'{tour} events'), ('#courts', 'Court rental', f'{court + public} courts')]
        mapb, listb, pcb, mh = 'Open the map', 'See the list', 'Find on the map', 'Pickleball map of Korea'
    if not SCHED: links = [x for x in links if x[0] != 'schedule.html']
    parts = h1.split('? ', 1)
    h = f'<span>{parts[0]}?</span> <span>{parts[1]}</span>' if len(parts) == 2 else h1
    arw = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="square" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
    rows_html = ''.join(f'<li><a href="{u}"><b>{e(t)}</b><small>{e(c)}</small>{arw}</a></li>' for u, t, c in links)
    # #map, #list, #clubs, #courts open the map page without this first screen (template.html applyHash, owner 2026-12-17)
    ico = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true">'
    # PC (801px and up) shows list and map together, so one button there (hpc); phones keep both (owner 2026-12-18)
    acts = (f'<div class="hacts"><a class="hmap" href="#map">{ico}<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2ZM9 4v14M15 6v14"/></svg><span class="hpc">{e(pcb)}</span><span class="hmo">{e(mapb)}</span></a>'
            f'<a class="hlist" href="#list">{ico}<path d="M4 6h16M4 12h16M4 18h16"/></svg>{e(listb)}</a></div>')
    return (f'<section class="hero"><div class="hin"><div class="hl">{HERO_COURT_H}<h1>{h}</h1><p class="hs">{e(sub)}</p>'
            f'{acts}<ul class="hrows">{rows_html}</ul>'
            f'</div>{HERO_COURT_V}</div><h2 class="hmh">{e(mh)}</h2></section>')

def map_page(lang):
    rows = map_rows(lang)
    tx = TX[lang]
    zoom = [('all', '전국'), ('seoul', '서울'), ('sudo', '수도권')] if lang == 'ko' else [('all', 'All Korea'), ('seoul', 'Seoul'), ('sudo', 'Seoul area')]
    if lang == 'ko':
        path, alt, depth = '', 'en/', 0
        f = dict(title='전국 피클볼 코트 지도와 대회 일정: 오픈플레이, 패들 대여, 요금 | pickle_lab',
                 desc='다가오는 피클볼 대회 일정과 서울, 경기, 인천, 지방 피클볼장, 공공 코트, 클럽 %d곳을 한 지도에. 실내/실외, 패들 대여, 1인 요금까지 필터로 찾아보세요.' % sum(1 for r in rows if r['k'] != 'event'),
                 h1='어디서 피클볼 치지? 전국 코트와 모임 지도',
                 lede='피클볼장, 공공 코트, 클럽과 오픈채팅을 한 지도에 모았어요. 요일, 실내/실외, 패들 대여, 오픈플레이, 레슨으로 거르고, 내 위치에서 가까운 순으로도 볼 수 있어요.',
                 search_ph='이름, 동네 검색', search_label='검색', view_label='보기 전환', list='목록', map='지도',
                 filter_label='필터', panel_label='장소 목록', map_label='피클볼 장소 지도', about='이 지도 안내와 제보 방법', tabs_label='화면 이동', saved='저장', sched='대회', op='오픈플레이', op_url='guide/solo.html', menu='메뉴')
    else:
        path, alt, depth = 'en/', '', 1
        f = dict(title='Where to play pickleball in Korea: courts, open play, tournaments and paddle rental',
                 desc='Upcoming pickleball tournaments in Korea plus a map of %d courts and guest-friendly clubs in Seoul and beyond, with drop-in prices, paddle rental and booking info in English.' % sum(1 for r in rows if r['k'] != 'event'),
                 h1='Where to play pickleball in Korea',
                 lede='Private and public pickleball courts, plus local clubs that take guests, on one map with drop-in prices and paddle rental. Filter by area, day, indoor or outdoor, open play, lessons and free paddles, or sort by distance from you.',
                 search_ph='Search name or area', search_label='Search', view_label='Switch view', list='List', map='Map',
                 filter_label='Filters', panel_label='Places', map_label='Pickleball map', about='About this map and how to report changes', tabs_label='Go to', saved='Saved', sched='Events', op='Open play', op_url='guide/visitors.html#open-play', menu='Menu')
    f = {k: e(v) for k, v in f.items()}
    ic = lambda p: f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
    tab_sched = (f'<a class="tab" href="schedule.html">' + ic('<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>') + f'{f["sched"]}</a>') if SCHED else ''
    tabbar = (f'<nav class="tabbar" aria-label="{f["tabs_label"]}">'
              f'<button class="tab" type="button" data-view="list" aria-current="true">' + ic('<rect x="3" y="4" width="7" height="7" rx="2"/><rect x="14" y="4" width="7" height="7" rx="2"/><rect x="3" y="13" width="7" height="7" rx="2"/><rect x="14" y="13" width="7" height="7" rx="2"/>') + f'{f["list"]}</button>'
              f'<button class="tab" type="button" data-view="map">' + ic('<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2ZM9 4v14M15 6v14"/>') + f'{f["map"]}</button>'
              # open play tab (owner 2026-12-16): the open play guide with its calendar (KO guide/solo.html, EN visitor guide)
              + f'<a class="tab" href="{f["op_url"]}">' + ic('<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.4"/><path d="M3.5 19c.6-3.2 2.8-5 5.5-5s4.9 1.8 5.5 5M15 14.3c2.6-.4 4.8 1.2 5.5 4.2"/>') + f'{f["op"]}</a>'
              + tab_sched +
              f'<button class="tab" type="button" data-saved aria-pressed="false">' + ic('<path d="m12 3 2.7 5.6 6.1.8-4.4 4.3 1 6.1L12 17l-5.4 2.8 1-6.1-4.4-4.3 6.1-.8Z"/>') + f'{f["saved"]}</button>'
              '</nav>'
              # phones: the page menu is its own floating button at the bottom right, opening upward (owner 2026-12-12)
              f'<button class="mfab mnav" type="button" aria-expanded="false" aria-controls="mnav" aria-label="{f["menu"]}" title="{f["menu"]}">' + ic('<path d="M4 7h16M4 12h16M4 17h16"/>') + '</button>')
    mbtn = ''
    for k in ('tabs_label', 'saved', 'sched', 'op', 'op_url', 'menu'): del f[k]
    # every court page as a plain link under the map (the list above is drawn by script)
    ko = lang == 'ko'
    dirs = ''.join(f'<section><h3>{e(r if ko else EN_REGION[r])} ({sum(1 for x in PLACES if x["region"] == r)})</h3><ul>'
                   + ''.join(f'<li><a href="courts/{x["id"]}.html">{e(x["name"] if ko else EN[x["id"]][0])}</a></li>' for x in PLACES if x['region'] == r) + '</ul></section>'
                   for r in order)
    more = (' <a href="courts/">코트 목록 전체 보기</a>, <a href="guide/lessons.html">레슨 되는 곳</a>, <a href="clubs/">클럽 목록</a>' + ''.join(f', <a href="region/{v}.html">{k} 코트와 클럽</a>' for k, v in REGION_PAGES.items())) if ko else (
            ' <a href="courts/">All courts with prices</a>, <a href="guide/lessons.html">pickleball lessons</a>, <a href="clubs/">clubs that take guests</a>, <a href="guide/seoul.html">Seoul by neighborhood</a>, <a href="guide/outside-seoul.html">outside Seoul</a>')
    dirs = (f'<nav class="dir" aria-label="{"지역별 피클볼 코트" if ko else "Pickleball courts by region"}"><h2>{"지역별 피클볼 코트" if ko else "Pickleball courts by region"}</h2>'
            f'<p>{"코트 이름을 누르면 요금, 패들 대여, 예약 방법이 나와요." if ko else "Tap a court for prices, paddle rental and how to book."}{more}</p><div>{dirs}</div></nav>')
    ask = (f'빠진 곳, 바뀐 요금, 틀린 정보는 {KAKAO["ko"]}이나 인스타그램 {IG} DM으로 알려 주세요. 반영 내역은 <a href="updates.html">새 소식</a>에 올려요.') if lang == 'ko' else (f'Spotted a missing court or a price change? Send a DM on Instagram {IG}. Fixes are listed on <a href="updates.html">What\'s new</a>.')
    hero = map_hero(lang, rows, f.pop('h1'))
    f.update(lang=lang, hero=hero, ask=ask, foot=foot(lang, depth), vis=VIS[lang], note=NOTE[lang],
             bar=topbar(lang, depth, path, alt).replace('<nav>', mbtn + '<nav id="mnav">', 1), head_extra=head_links(lang, path, alt) + head_common(lang, depth) + (website_ld() if lang == 'ko' else ''),
             zoom=''.join(f'<button type="button" data-v="{v}">{e(t)}</button>' for v, t in zoom), tabbar=tabbar, dirs=dirs)
    # the old map's boundary and subway data live in one file per language: loaded up front without Kakao, only as a fallback with it
    mb = f'assets/mapbase-{lang}.js'
    wfile(mb, 'window.MAPBASE={PROV:%s,SEOUL:%s,HAN:%s,SUB:%s};\n' % (PROV, SEOUL if lang == 'ko' else SEOUL_EN, HAN, subway_js(lang)))
    kk = KAKAO_JS_KEY if lang == 'ko' or KAKAO_EN else ''
    stn = json.dumps(json.loads(subway_js(lang))['st'], ensure_ascii=False, separators=(',', ':')) if kk and lang == 'en' else 'null'
    t = TPL.replace('{{mapjs}}', '' if kk else f'<link rel="stylesheet" href="{LEAFLET}.css"><script src="{LEAFLET}.js"></script><script src="{"../" * depth}{mb}"></script>')
    for k, v in f.items():
        assert '{{%s}}' % k in t, k
        t = t.replace('{{%s}}' % k, v)
    assert '{{' not in t, t[t.index('{{'):t.index('{{') + 40]
    t = t.replace('__DATA__', js(rows)).replace('__T__', js(tx)).replace('__MAPK__', kk).replace('__STN__', stn).replace('__MB__', '../' * depth + mb).replace('__LEAFLET__', LEAFLET)
    meta_check(path, html.unescape(f['title']), html.unescape(f['desc']))
    wfile(path + 'index.html', t); PAGES.append((path, alt)); LASTMOD[path] = SITE_DATE

map_page('ko')
map_page('en')

# numbers for the link preview pictures (tools/make_og.js reads this; run it again when they change). Not served (_build)
def og_stats():
    ko, en = map_rows('ko'), map_rows('en')
    n = lambda rows, f: sum(1 for r in rows if f(r))
    st = dict(home=n(ko, lambda r: r['k'] != 'event'), openplay=n(ko, lambda r: r.get('op')),
              events=sum(1 for v in SCHED if v['type'] == 'tournament'), courts=n(ko, lambda r: r['k'] in ('court', 'public')),
              clubs=n(ko, lambda r: r['k'] == 'club'), lessons=len(LESSONS), en=n(en, lambda r: r['k'] != 'event'))
    # map dots: [lat, lng, kind, open play, lesson, guest club (shown on the English map)]; tournaments use their place's position
    st['dots'] = [[round(r['lat'], 3), round(r['lng'], 3), r['k'], int(bool(r.get('op'))), int(r.get('ls', False)), int(r.get('gs', False))]
                  for r in ko if r.get('lat') and (r['k'] != 'event' or not r.get('cl'))]
    text = json.dumps(st, ensure_ascii=False, separators=(',', ':')) + '\n'
    p = os.path.join(ROOT, 'og_stats.json')
    if not os.path.exists(p) or open(p).read() != text: open(p, 'w').write(text)
og_stats()

# ---------- assets, seo files ----------
os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
shutil.copy(os.path.join(ROOT, 'site.css'), os.path.join(OUT, 'assets/site.css'))
wfile('assets/site.js', open(os.path.join(ROOT, 'site.js')).read())
shutil.copytree(os.path.join(ROOT, 'icons'), os.path.join(OUT, 'assets/icons'), dirs_exist_ok=True)  # made by tools/make_icons.py
shutil.copytree(os.path.join(ROOT, 'og'), os.path.join(OUT, 'assets/og'), dirs_exist_ok=True)  # made by tools/make_og.js
shutil.copy(os.path.join(ROOT, 'icons', 'favicon.ico'), os.path.join(OUT, 'favicon.ico'))
# .nojekyll은 만들지 않는다: Jekyll이 _build, _drafts와 _config.yml의 exclude를 사이트에서 뺀다

# home screen app: one manifest per language, and a service worker at the root (scope: whole site)
for lang, start in (('ko', '/'), ('en', '/en/')):
    m = {'name': '피클볼 지도 pickle_lab' if lang == 'ko' else 'Pickleball in Korea (pickle_lab)', 'short_name': 'pickle_lab', 'lang': lang,
         'description': '전국 피클볼 코트와 모임 지도' if lang == 'ko' else 'Map of pickleball courts and clubs in Korea',
         'start_url': start, 'scope': '/', 'display': 'standalone', 'background_color': '#f7f8f2', 'theme_color': '#24478f',
         'icons': [{'src': '/assets/icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                   {'src': '/assets/icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
                   {'src': '/assets/icons/icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}
    wfile(('' if lang == 'ko' else 'en/') + 'manifest.webmanifest', json.dumps(m, ensure_ascii=False, indent=1))
# pages: network first (always fresh when online), cached copy when offline. CSS, JS, icons: cache, then refresh in the background
import hashlib
_ver = hashlib.sha1((open(os.path.join(ROOT, 'site.css')).read() + open(os.path.join(ROOT, 'site.js')).read() + open(os.path.join(ROOT, 'op.js')).read() + open(os.path.join(ROOT, 'op-admin.js')).read() + SITE_DATE).encode()).hexdigest()[:10]
wfile('sw.js', f"""const V='pl-{_ver}';
self.addEventListener('install',e=>{{self.skipWaiting();e.waitUntil(caches.open(V).then(c=>c.addAll(['/','/en/','/assets/site.css','/assets/site.js'])).catch(()=>{{}}))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{
  const r=e.request,u=new URL(r.url);
  if(r.method!=='GET'||u.origin!==location.origin)return;
  if(r.mode==='navigate'){{
    e.respondWith(fetch(r).then(res=>{{if(res.ok){{const c=res.clone();caches.open(V).then(x=>x.put(r,c))}}return res}})
      .catch(()=>caches.match(r).then(m=>m||caches.match(u.pathname.startsWith('/en/')?'/en/':'/'))));
    return;
  }}
  if(/\\.(css|js|png|webmanifest)$/.test(u.pathname)){{
    e.respondWith(caches.open(V).then(c=>c.match(r).then(m=>{{const f=fetch(r).then(res=>{{if(res.ok)c.put(r,res.clone());return res}}).catch(()=>m);return m||f}})));
  }}
}});
""")

# ---------- 오픈플레이 모집판 (openplay/) ----------
# 신청 화면: openplay/<id>.html(한국어), en/openplay/<id>.html(영어). noindex, robots.txt Disallow, sitemap 제외, JSON-LD 없음.
# 칸, 인원, 신청자 목록, 계좌는 브라우저가 Supabase 함수로 받아 화면에서만 그린다 (정적 HTML에는 닉네임과 계좌가 없다).
# 관리 화면(openplay/admin.html, openplay/site-admin.html)은 한국어만, GA4와 외부 스크립트 없음 (주소 # 뒤의 키가 새지 않게).
OP_LEVEL_KO = ['초급 2.0~2.5', '초중급 2.5~3.0', '중급 3.0~3.5', '중상급 3.5~4.0', '상급 4.0~']
OP_LEVEL_EN = ['Beginner (초급) 2.0~2.5', 'Advanced beginner (초중급) 2.5~3.0', 'Intermediate (중급) 3.0~3.5', 'Upper intermediate (중상급) 3.5~4.0', 'Advanced (상급) 4.0~']   # 번역 초안, SY 확인 필요
OP_TXT = {
    'ko': dict(
        level_note='레벨은 셀프 평가이며, DUPR이 있는 분은 DUPR 기준을 권장합니다.',   # 소유자가 정한 문구, 바꾸지 말 것
        rule='3시간 전까지 무료 취소, 이후 취소비 5,000원. 대기는 언제든 무료.',
        rental='대관이 잡히면 취소될 수 있어요 (취소비 없음).',
        names='목록에는 홍*동처럼 가려서 보여요.',
        phone='연락받을 전화번호', phone_ph='예: 010-1234-5678',
        phone_note='일정이 바뀌면 연락드려요.',
        pin='비밀번호 (숫자 4자리)', pin_note='다른 기기나 브라우저에서 내 신청을 불러올 때 써요. 잊으면 코트에 문의해 주세요.',
        link_sum='다른 기기/브라우저에서 신청했나요? 내 신청 불러오기', link_note='신청할 때 쓴 전화번호와 비밀번호를 넣으면 이 기기에서도 내 신청을 보고 취소할 수 있어요.', link_btn='불러오기', link_phone='신청할 때 쓴 전화번호',
        consent='개인정보 수집, 이용에 동의해요. 만 14세 미만은 보호자가 코트에 직접 신청해 주세요.', more='자세히',
        consent_more='받는 정보: 이름, 성별, 레벨, DUPR, 전화번호, 4자리 비밀번호(암호화해서 저장). 쓰는 곳: 신청 명단, 일정 변경 연락, 노쇼 확인, 다른 기기에서 내 신청 불러오기. 보관: 모임 30일 뒤 삭제 (노쇼 기록은 1년). 동의하지 않으면 코트에 직접 신청해 주세요.',
        down='지금 신청을 받을 수 없어요.', down2='아래 방법으로 신청해 주세요.', loading='일정을 불러오는 중이에요...',
        this_week='이번 주 오픈플레이', next_week='다음 주 오픈플레이', week2='다다음 주 오픈플레이', nick='이름 (실명)', nick_ph='예: 홍길동', gender='성별', male='남', female='여',
        level='레벨', dupr='DUPR (선택)', dupr_ph='예: 3.25', agree='위 내용에 동의해요', submit='시간을 골라 주세요', pay_title='참가비 입금 안내',
        crumb='오픈플레이', privacy='개인정보처리방침', fee='1인 요금'),
    'en': dict(
        level_note='Levels are self-rated. If you have a DUPR rating, we recommend going by DUPR.',   # 번역 초안, SY 확인 필요
        rule='Free cancellation until 3 hours before, then a 5,000 won fee. Waitlist: always free.',
        rental='A court rental may cancel a session (no fee).',
        names='The list shows your name partly hidden, like J**n.',
        phone='Phone number for contact', phone_ph='e.g. 010-1234-5678',
        phone_note="We'll contact you if the schedule changes.",
        pin='4-digit PIN', pin_note='Use it to open your sign-ups on another phone, computer or browser. Forgot it? Ask the court.',
        link_sum='Signed up on another device or browser? Load my sign-ups', link_note='Enter the phone number and PIN you used, and you can see and cancel those sign-ups on this device too.', link_btn='Load', link_phone='Phone number you signed up with',
        consent="I agree to the privacy terms. Under 14? A guardian signs up at the court.", more='Details',
        consent_more="We collect name, gender, level, DUPR, phone and a 4-digit PIN (stored encrypted). Used for the list, contact about changes, no-show checks and loading your sign-ups on another device. Deleted 30 days after the session (no-show records: 1 year). If you don't agree, sign up at the court.",
        down='Sign-ups are not available right now.', down2='Please sign up this way instead:', loading='Loading the schedule...',
        this_week='Open play this week', next_week='Open play next week', week2='Open play the week after', nick='Name (real name)', nick_ph='e.g. Minsu Kim', gender='Gender', male='Male', female='Female',
        level='Level', dupr='DUPR (optional)', dupr_ph='e.g. 3.25', agree='I agree', submit='Pick a time slot', pay_title='Paying the fee',
        crumb='Open play', privacy='Privacy policy', fee='Per person'),
}

def op_info(i, lang):
    # (이름, 1인 요금, 신청 안 될 때 보여 줄 참여 방법 글, 링크)
    c = OP_COURTS[i]; d = BYID.get(i)
    if d:
        if lang == 'ko': name, fee, join = re.sub(r'\s*\(.*?\)', '', d['name']), split_price(d['price'])[0], d['join']
        else: name, fee, join = EN[i][0], EN[i][5], EN[i][9]
        url = SOLO_LINK.get(i, (None,))[0]
    else:
        name, fee, join, url = c['name_' + lang], '', c['join_' + lang], c.get('url')
    return name, fee, no_phone(join), url

def op_page(i, lang):
    t = OP_TXT[lang]; ko = lang == 'ko'; smp = OP_COURTS[i].get('sample')
    name, fee, join, url = op_info(i, lang)
    path = f'openplay/{i}.html' if ko else f'en/openplay/{i}.html'
    alt = f'en/openplay/{i}.html' if ko else f'openplay/{i}.html'
    levels = ''.join(f'<li>{e(x)}</li>' for x in (OP_LEVEL_KO if ko else OP_LEVEL_EN))
    court_link = (f'../courts/{i}.html' if i in BYID else '')
    crumb = (f'<p class="crumb"><a href="../{"" if ko else ""}">{"홈" if ko else "Home"}</a> / <a href="../{"guide/solo.html" if ko else "guide/visitors.html"}">{t["crumb"]}</a>'
             + (f' / <a href="{court_link}">{e(name)}</a>' if court_link else '') + '</p>')
    fallback = (f'<div class="op-down" id="op-down" hidden><p><b>{t["down"]}</b> {t["down2"]}</p><p>{e(join)}</p>'
                + (f'<p><a class="btn sm" href="{e(url)}" target="_blank" rel="noopener">{"오픈채팅에서 신청하기" if ko else "Sign up on KakaoTalk"}</a></p>' if url else '') + '</div>')
    cfg = json.dumps({'url': OP_URL, 'key': OP_KEY, 'court': i, 'lang': lang, 'name': name, 'sample': {k: v for k, v in smp.items() if not k.startswith('_')} if smp else None}, ensure_ascii=False).replace('<', '\\u003c')
    demo = (f'<p class="op-demo"><b>{"예시 화면" if ko else "Sample screen"}</b> ' + (
              ("신청해도 저장되지 않아요." if ko else "Sign-ups here are not saved.") if smp else
              ("아직 실제 신청을 받지 않아요." if ko else "Not taking real sign-ups yet.")) + '</p>'
            if OP_COURTS[i].get('demo') else '')
    body = f'''{crumb}
<article class="op" id="op">
{demo}<h1>{e(name)} {"오픈플레이 신청" if ko else "open play sign-up"}</h1>
{(f'<p class="meta">{t["fee"]} {e(fee)}</p>') if fee and not unk_v(fee) else ""}
{contact_box(lang, i, live=False, keep=True)}
<p class="op-notice" id="op-notice" hidden></p>
<p class="small" id="op-loading">{t["loading"]}</p>
{fallback}
<div id="op-mine"></div>
<div class="op-pay" id="op-pay" hidden></div>
<section id="op-week" hidden><h2>{t["this_week"]}</h2><div class="op-slots" id="op-slots0"></div></section>
<section id="op-next" hidden><h2>{t["next_week"]}</h2><div class="op-slots" id="op-slots1"></div></section>
<section id="op-next2" hidden><h2>{t["week2"]}</h2><div class="op-slots" id="op-slots2"></div></section>
<details class="op-link" id="op-link" hidden><summary>{t["link_sum"]}</summary>
<p class="small">{t["link_note"]}</p>
<label class="op-f"><b>{t["link_phone"]}</b><input id="op-l-phone" type="tel" inputmode="numeric" autocomplete="tel" maxlength="13" placeholder="{e(t["phone_ph"])}"></label>
<label class="op-f"><b>{t["pin"]}</b><input id="op-l-pin" type="password" inputmode="numeric" pattern="[0-9]*" maxlength="4" autocomplete="current-password"></label>
<button type="button" class="btn sm" id="op-l-go">{t["link_btn"]}</button>
<p class="op-msg" id="op-l-msg" role="status" aria-live="polite"></p>
</details>
<form class="op-form" id="op-form" hidden novalidate>
<label class="op-f"><b>{t["nick"]}</b><input id="op-nick" name="nickname" maxlength="12" minlength="2" autocomplete="name" placeholder="{e(t["nick_ph"])}" required></label>
<p class="small op-names-note" id="op-names-note">{t["names"]}</p>
<div class="op-f"><b id="op-g-l">{t["gender"]}</b><div class="op-g" role="group" aria-labelledby="op-g-l"><button type="button" data-g="M" aria-pressed="false">{t["male"]}</button><button type="button" data-g="F" aria-pressed="false">{t["female"]}</button></div></div>
<label class="op-f"><b>{t["level"]}</b><select id="op-level" required></select></label>
<div class="op-lv"><p>{t["level_note"]}</p><ul>{levels}</ul></div>
<label class="op-f"><b>{t["dupr"]}</b><input id="op-dupr" inputmode="decimal" placeholder="{t["dupr_ph"]}" maxlength="5"></label>
<label class="op-f"><b>{t["phone"]}</b><input id="op-phone" type="tel" inputmode="numeric" autocomplete="tel" maxlength="13" placeholder="{t["phone_ph"]}" required></label>
<p class="small">{t["phone_note"]}</p>
<label class="op-f"><b>{t["pin"]}</b><input id="op-pin" type="password" inputmode="numeric" pattern="[0-9]*" maxlength="4" autocomplete="new-password" required></label>
<p class="small">{t["pin_note"]}</p>
<p class="op-rule" id="op-rule">{t["rule"]}</p>
{f'<p class="op-rule">{e(op_note(lang, i))}</p>' if op_note(lang, i) else ''}
<p class="small" id="op-paynote" hidden></p>
<p class="op-rule">{t["rental"]}</p>
<label class="op-agree"><input type="checkbox" id="op-agree"> <span>{t["consent"]}</span></label>
<details class="op-more"><summary>{t["more"]}</summary><p>{t["consent_more"]} <a href="../privacy.html">{t["privacy"]}</a></p></details>
<p class="op-msg" id="op-msg" role="status" aria-live="polite"></p>
<div class="op-bar"><button type="submit" class="btn" id="op-submit" disabled>{t["submit"]}</button></div>
</form>
</article>
<script>window.OPCFG={cfg}</script>
<script src="{"../" if ko else "../../"}assets/op.js" defer></script>'''
    title = f'{name} 오픈플레이 신청' if ko else f'{name} open play sign-up'
    desc = '이번 주 일정과 남은 자리를 보고 바로 신청하세요' if ko else "See this week's open play times and open spots, and sign up"
    return shell(lang, 1 if ko else 2, path, alt, title, desc, body, None, noindex=True)

for i in OP_COURTS:
    assert re.fullmatch(r'[a-z0-9_]{2,40}', i), i
    assert i in BYID or all(OP_COURTS[i].get(k) for k in ('name_ko', 'name_en', 'join_ko', 'join_en')), i
    wfile(f'openplay/{i}.html', op_page(i, 'ko'))
    wfile(f'en/openplay/{i}.html', op_page(i, 'en'))

def op_admin_page(path, title, kind, extra, pre=''):
    # 관리 화면: GA4, GoatCounter, 광고, 구글 폰트 없음. 같은 사이트의 site.css와 op-admin.js만 쓴다
    cfg = json.dumps({'url': OP_URL, 'key': OP_KEY, 'kind': kind, **extra}, ensure_ascii=False).replace('<', '\\u003c')
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="no-referrer">
<title>{e(title)}</title>
<link rel="stylesheet" href="../assets/site.css">
</head>
<body class="opa">
<header class="bar"><span class="brand">pickle_lab</span><span class="small">{e(title)}</span></header>
<main class="page wide" id="opa"><p class="small" id="opa-msg">불러오는 중이에요...</p></main>
<script>window.OPCFG={cfg}</script>
{pre}<script src="../assets/op-admin.js" defer></script>
</body>
</html>'''

_op_choices = [{'id': d['id'], 'name': re.sub(r'\s*\(.*?\)', '', d['name']), 'region': d['region'] + ' ' + d['gu']} for d in PLACES if d['kind'] == 'court']
_op_choices += [{'id': i, 'name': c['name_ko'], 'region': '테스트'} for i, c in OP_COURTS.items() if i not in BYID]
wfile('openplay/admin.html', op_admin_page('openplay/admin.html', '오픈플레이 관리', 'admin', {'demo': sorted(i for i, c in OP_COURTS.items() if c.get('demo')),
      'contacts': {i: contact_of(i) for i in OP_COURTS}}))   # 연락처 기본값 (운영자가 고치기 전)
# 예시 관리 화면 (2026-12-16 소유자 요청: 코트 운영자가 볼 관리 화면을 눌러 보기). 서버에 연결하지 않고 브라우저 안에서만 움직인다
wfile('openplay/admin-sample.html', op_admin_page('openplay/admin-sample.html', '오픈플레이 관리 (예시)', 'sample',
      {'samples': {i: {'name': op_info(i, 'ko')[0], **v} for i, v in OP_SAMPLES.items() if i in OP_COURTS}, 'contacts': {i: contact_of(i) for i in OP_COURTS}},
      pre='<script src="../assets/op-admin-sample.js" defer></script>\n'))
wfile('openplay/site-admin.html', op_admin_page('openplay/site-admin.html', '모집판 사이트 관리 (SY 전용)', 'site', {'choices': _op_choices}))
for _pre in ('openplay', 'en/openplay'):   # 설정에서 빠진 코트의 옛 신청 화면 지우기
    for _f in os.listdir(os.path.join(OUT, _pre)):
        if _f.endswith('.html') and _f[:-5] not in OP_COURTS and _f not in ('admin.html', 'admin-sample.html', 'site-admin.html'): os.remove(os.path.join(OUT, _pre, _f))
wfile('assets/op.js', open(os.path.join(ROOT, 'op.js')).read())
wfile('assets/op-admin.js', open(os.path.join(ROOT, 'op-admin.js')).read())
wfile('assets/op-admin-sample.js', open(os.path.join(ROOT, 'op-admin-sample.js')).read())

# search engines and AI search tools may crawl; crawlers that collect pages to train AI models may not (robots.txt is voluntary)
AI_TRAIN = ['GPTBot', 'ClaudeBot', 'anthropic-ai', 'CCBot', 'Google-Extended', 'Applebot-Extended', 'Bytespider', 'meta-externalagent', 'cohere-training-data-crawler', 'Diffbot', 'omgili', 'img2dataset']
open(os.path.join(OUT, 'ads.txt'), 'w').write('google.com, pub-2866912670360412, DIRECT, f08c47fec0942fa0\n')  # AdSense authorized seller line
open(os.path.join(OUT, 'robots.txt'), 'w').write(''.join(f'User-agent: {b}\n' for b in AI_TRAIN) + 'Disallow: /\n\nUser-agent: *\nAllow: /\n' + (f'\nSitemap: {SITE_URL}/sitemap.xml\n' if SITE_URL else ''))
if SITE_URL:
    urls = sorted(set(p for p, _ in PAGES) - NOINDEX)
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE_URL}/{u}</loc><lastmod>{LASTMOD.get(u, SITE_DATE)}</lastmod></url>\n' for u in urls) + '</urlset>\n')
for lang, pre in (('ko', ''), ('en', 'en/')):  # every court page must be linked from its court list and home page
    for f in ('courts/index.html', 'index.html'):
        t = open(os.path.join(OUT, pre + f)).read()
        for d in PLACES:
            if f'href="{"" if f.startswith("courts") else "courts/"}{d["id"]}.html"' not in t: WARN.append(f'목록에 링크 없음: /{pre}courts/{d["id"]}.html ({pre}{f})')
for pre, cs in (('', CLUBS), ('en/', GUEST_CLUBS)):  # every club page must be linked from its club list
    t = open(os.path.join(OUT, pre + 'clubs/index.html')).read()
    WARN.extend(f'목록에 링크 없음: /{pre}clubs/{c["id"]}.html' for c in cs if f'href="{c["id"]}.html"' not in t)
print('pages', len(set(p for p, _ in PAGES)))
print(f'warnings {len(WARN)}' + ''.join('\n  ' + w for w in WARN))
