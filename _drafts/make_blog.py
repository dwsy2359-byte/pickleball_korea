# 네이버 블로그 원고 생성기 (사이트 빌드와 무관)
# 사용: python3 _drafts/make_blog.py  ->  _drafts/blog_2026-12-10.html, _drafts/img/*.png
# 스마트에디터는 붙여넣을 때 HTML 태그와 style 속성을 변환해 주므로, 모든 서식을 style로 직접 넣는다.
import json, html, os, re, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = tempfile.gettempdir()
D = json.load(open(os.path.join(HERE, '..', '_build', 'data.json'), encoding='utf-8'))
by = {p['id']: p for p in D}
E = html.escape
DATE = '2026년 12월 10일'
DATE_SHORT = '12월 10일'
OUT = 'blog_2026-12-10.html'
KAKAO = 'https://open.kakao.com/o/sFnSYM0i'
SITE = 'https://playpickleballkorea.com/'
GREEN, BLUE, GOLD = '#03a14a', '#0a5fa8', '#b37a00'

NEW = {'jfield1977', 'landmark', 'pickleball_haus', 'team_charles', 'seongnam_cityhall',
       'gangdong_pickleball', 'c_gangpaddle', 'c_psick', 'peakrally'}
PADDLE = {'무료대여': '무료 대여', '유료대여': '유료 대여', '대여가능': '대여 가능 (무료/유료 확인 필요)',
          '개인 지참': '개인 지참', '확인 필요': '확인 필요'}
EXTRA = {
    'hill': '같은 건물 \'클럽 롤러 힐\'이 12월 말 문 닫는다는 공지가 있어요. 피클볼 코트도 닫는지는 몰라서 예약 전에 꼭 물어보세요.',
    'picklist': '코트 4면에 샤워실까지 있는 전용 구장이라 대회도 자주 열려요.',
}
# 주인 후기 (기존 블로그 글의 문장을 좋았던 점/아쉬운 점으로만 나눔)
REVIEWS = [
    ('spomotive', 5, '서울 코트 중 최고', ['서울 코트 중 최고 (인스타에 자주 보임)', '높은 층고의 개방감이 상쾌함'], []),
    ('picklist', 5, '높은 층고, 잘 관리된 시설', ['높은 층고', '잘 관리된 시설', '코트 4면에 샤워실까지 있는 전용 구장'], []),
    ('picklezone', 4, '깔끔하고 강사님이 친절', ['깔끔한 시설', '친절한 강사님'], ['아쉬운 교통편']),
    ('p316', 4, '깔끔하지만 오픈플레이 구하기 어려움', ['시설 깔끔함'], ['만들어진 지 얼마 안 돼서 오픈플레이 구하기가 어려움']),
    ('plab_morerally', 1, '매칭은 편한데 공간이 좁음', ['신발, 패들 무료 대여', '편리한 매칭 시스템'], ['층고 매우 낮음', '좌우 폭 매우 좁음']),
]

# ---------- 인라인 스타일 조각 ----------
BL = '<p style="margin:0;"><br></p>'   # 빈 줄 (모바일에서 단락 구분)


def lines_split(tx):
    # 문장마다 줄을 바꾼다 (모바일에서 한 줄에 한 문장)
    return re.sub(r'([요다]\.|[요다]!) (?=[^<\s])', r'\1<br>', tx)


def P(inner, st=''):
    return '<p style="margin:0;font-size:16px;line-height:1.8;%s">%s</p>' % (st, lines_split(inner)) + BL
def H(tx):
    return BL + '<p style="margin:0;font-size:21px;font-weight:bold;color:#111;">%s</p>' % tx + BL
def H3(tx):
    return '<p style="margin:0;font-size:18px;font-weight:bold;color:%s;">%s</p>' % (GREEN, tx)
def B(tx):
    return '<b>%s</b>' % tx
def SMALL(tx):
    return P(tx, 'font-size:14px;color:#777;')
def TAG(tx, bg, fg):
    return '<span style="background-color:%s;color:%s;font-size:13px;font-weight:bold;"> %s </span>' % (bg, fg, tx)
def LINK():
    return P('🗺 %s<br><a href="%s" style="color:%s;">%s</a>' % (B('전국 피클볼 코트 지도 (실내, 패들 무료, 오늘 여는 곳 필터)'), SITE, BLUE, SITE))
def TABLE(rows, head):
    td = 'border:1px solid #d9d9d9;padding:7px 8px;font-size:14px;line-height:1.55;vertical-align:top;'
    s = '<table style="border-collapse:collapse;width:100%;margin:6px 0 14px;"><tr>'
    s += ''.join('<td style="%sbackground-color:#f3f5f7;font-weight:bold;">%s</td>' % (td, h) for h in head) + '</tr>'
    for r in rows:
        s += '<tr>' + ''.join('<td style="%s">%s</td>' % (td, c) for c in r) + '</tr>'
    return s + '</table>' + BL


def SUB(tx):
    return '<br><span style="font-size:12px;color:#777;">%s</span>' % tx


def tags(p):
    t = []
    if p['id'] in NEW:
        t.append(TAG('NEW', '#d9f5e3', '#027a37'))
    io = p['inout']
    if io.startswith('실외'):
        t.append(TAG('실외', '#dcefff', BLUE))
    elif '+' in io:
        t.append(TAG('일부 실외', '#dcefff', BLUE))
    if p.get('unmanned'):
        t.append(TAG('무인', '#eeeeee', '#444444'))
    if p.get('lesson'):
        t.append(TAG('레슨', '#eeeeee', '#444444'))
    return ' '.join(t)


def short(n):
    return n.split(' (')[0]


def paddle_txt(p):
    pad = PADDLE.get(p['paddle'], p['paddle'])
    nt = p.get('paddle_note', '')
    if nt.startswith(('유료 (', '무료 (')):
        return nt
    return pad + (' (' + nt + ')' if nt else '')


def split_price(p):
    one, court = (p['price'].split(' / 코트: ') + [''])[:2]
    return one.replace('1인: ', ''), court


def lines(rows):
    return P('<br>'.join('%s %s' % (ic, E(tx)) for ic, tx in rows), 'font-size:15px;')


def name_line(p):
    return P('%s %s' % (B(E(p['name'])), tags(p)), 'margin:22px 0 4px;font-size:17px;')


# ---------- 총정리 글의 표 (data.json을 줄인 표기, 자세한 값은 지도 카드) ----------
# 코트: (혼자 칠 때, 대관 1시간, 패들)
COURT_SHORT = {
    'spomotive': ('오픈플레이 2시간 2만원', '5만~12만원', '유료'),
    'fila': ('오픈플레이 화, 토 (요금 확인 필요)', '평일 낮 4만원, 저녁/주말 5만원', '무료'),
    'happickle': ('오픈플레이 2시간 2만 5천원', '평일 4만원, 주말 5만원', '확인 필요'),
    'picklebox': ('없음 (프라이빗 대관)', '5만 5천원 (최대 4명)', '무료'),
    'gongteo': ('없음 (원데이 클래스 4만원)', '3만 5천~4만 5천원', '무료'),
    'mmove_ys': ('오픈플레이 (요금 확인 필요)', '4만~6만원', '무료 (오픈플레이)'),
    'secondrally': ('없음 (개인 대관만)', '심야 1만, 아침 2만, 주간 3만원', '무료'),
    'hill': ('평일 오토매칭 (요금 확인 필요)', '평일 2만~3만원, 주말 3만~4만원', '유료 2천원'),
    'picklezone': ('오픈플레이 2시간 2만원', '3만 5천~4만원', '유료 3천원'),
    'plab_morerally': ('오픈플레이 2시간 2만원', '확인 필요', '무료 (12월까지)'),
    'pickles_seoul': ('오픈플레이 (요금 확인 필요)', '확인 필요', '대여 가능'),
    'landmark': ('없음 (클럽 모임은 1/N)', '4만~8만원', '무료 (2025년 기준)'),
    'team_charles': ('확인 필요', '2만 5천원 (확인 필요)', '확인 필요'),
    'tennisbox': ('없음 (머신, 레슨 중심)', '4만 4천원 (4인 기준)', '확인 필요'),
    'picklehere': ('오픈플레이 3시간 1만 2천~1만 5천원', '평일 3만원, 주말 4만원', '유료'),
    'root': ('없음 (모임은 1/N)', '평일 3만원, 주말 4만원', '무료'),
    'picklist': ('오픈플레이 3시간 1만 5천원 (5월 기준)', '평일 3만원, 주말 4만원', '확인 필요'),
    'mmove_gh': ('원데이 클래스 1만원', '평일 2만 5천원, 주말 3만 5천원', '유료 3천원'),
    'sportsbox': ('없음', '2만 5천원', '무료'),
    'p316': ('오픈플레이 (요금 확인 필요)', '3만 2천~4만원 (시간대별)', '확인 필요'),
    'p410': ('확인 필요', '평일 2만 5천원, 주말 3만 5천원', '확인 필요'),
    'jfield1977': ('확인 필요', '평일 2만 4천원, 주말 3만 2천원 (코트당 최대 6명)', '지참'),
    'pickleball_haus': ('확인 필요', '평일 3만 3천원, 주말 4만 4천원', '확인 필요'),
    'peakrally': ('오픈플레이 단톡방 (요금 확인 필요)', '평일 2만 5천원, 공휴일 3만 5천원', '확인 필요'),
}
# 공공 코트: (요금, 알아둘 점)
PUB_SHORT = {
    'gwangnaru': ('1시간 평일 4천원, 주말 5,200원', '서울시 공공서비스예약 14일 전 10시. 11월부터 07~18시, 조명 없음'),
    'gangdong_pickleball': ('무료', '평일은 현장 오픈플레이, 주말은 클럽 초대 필요. 야간 조명'),
    'seongnam_cityhall': ('무료', '예약 없이 이용. 겨울엔 스케이트장으로 바뀜'),
    'gwacheon': ('무료 (2027년 6월까지)', '11월 30일 개장. 예약 절차 확인 필요'),
    'paju_sannae': ('무료 (2시간 타임)', '월, 목, 토. 파주시청 예약, 패들과 실내화 지참'),
    'suwon_seryu': ('확인 필요', '11월 25일 개관. 예약 방법 미공개'),
    'yonsei': ('외부인 이용 불가', '연세대 구성원 초청으로만'),
}
assert set(COURT_SHORT) == {p['id'] for p in D if p['kind'] == 'court'} - {'dufox', 'ytennis'}
assert set(PUB_SHORT) == {p['id'] for p in D if p['kind'] == 'public'}

NEWMARK = ' <span style="color:#027a37;font-weight:bold;font-size:12px;">NEW</span>'
DAYS = '월화수목금토일'


def area(p):
    return p['gu'] if p['region'] == '서울' else p['region'] + ' ' + p['gu']


def outdoor(p):
    io = p['inout']
    return '실외' if io.startswith('실외') else ('일부 실외' if '+' in io else '')


def name_cell(p, extra):
    sub = ' | '.join(x for x in [area(p), outdoor(p)] + extra if x)
    return B(E(short(p['name']))) + (NEWMARK if p['id'] in NEW else '') + SUB(E(sub))


def court_table(lst):
    rows = []
    for p in lst:
        solo, rent, pad = COURT_SHORT[p['id']]
        rows.append([name_cell(p, ['패들 ' + pad]), B('혼자: ') + E(solo) + '<br>' + B('대관 1시간: ') + E(rent)])
    return TABLE(rows, ['코트', '요금'])


def public_table(lst):
    rows = []
    for p in lst:
        fee, note = PUB_SHORT[p['id']]
        n = p['courts'].split(' (')[0]
        rows.append([name_cell(p, [n if '확인' not in n else '']), B(E(fee)) + '<br>' + E(note)])
    rows.insert(2, [B('고양 행주 피클볼장') + SUB('경기 고양시 | 실외 | 9면'),
                    B('무료') + '<br>' + E('매일 07~22시 자유 이용, 조명. 고양시피클볼협회가 씀')])
    return TABLE(rows, ['코트', '요금, 알아둘 점'])


def fmt_days(s):
    if not s:
        return '클럽별'
    if len(s) == 7:
        return '매일'
    idx = [DAYS.index(c) for c in s]
    out, i = [], 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and idx[j + 1] == idx[j] + 1:
            j += 1
        out.append(DAYS[idx[i]] + ('~' + DAYS[idx[j]] if j - i >= 2 else ''))
        if 1 <= j - i < 2:
            out.append(DAYS[idx[j]])
        i = j + 1
    return ', '.join(out)


JOIN_KEYS = ['오픈채팅', '당근', '네이버 예약', '인스타', '밴드', '네이버 카페', '소모임', '스포츠클럽포털', '홈페이지', 'Pickleheads', '이메일', '체육회']
FEE_SHORT = {'c_psick': '게스트 무료', 'c_seongnam': '드롭인 3천원', 'c_gwangju': '입장료 2천원',
             'c_gangpaddle': '게스트 DM 문의', 'c_gps': '월 1만원 + 코트비 1/N', 'c_520': '코트 1시간 3만~4만원',
             'c_daejeon': '게스트 3천원 (서구)', 'c_songpa': '실내 월 3만원, 야외 무료', 'c_jinju': '강습 월 8만원',
             'c_goyang': '가입비 3만원 + 월 1만원', 'c_gspc': '게스트 5천원', 'c_yangcheon': '게스트 5천원',
             'c_daegu': 'Phoenix 가입비 5만원 + 연 30만원', 'c_busan': '가입 시 무료 강습', 'c_yongin': '클럽별 (예: PP클럽 월 6만~10만원)'}


def club_fee(p):
    if p['id'] in FEE_SHORT:
        return FEE_SHORT[p['id']]
    m = re.search(r'게스트 ([0-9천만~ ]+원)', p['price'])
    return '게스트 ' + m.group(1) if m else '확인 필요'


def club_join(p):
    if p['id'] == 'c_mapo':
        return '마포구체육회 문의'
    ks = [k for k in JOIN_KEYS if k in p['join']]
    return ', '.join(ks) if ks else '확인 필요'


def club_table(lst):
    rows = []
    for p in lst:
        extra = ['패들 무료'] if p['paddle'] == '무료대여' else []
        rows.append([name_cell(p, extra), B(E(fmt_days(p.get('days', '')))) + '<br>' + E(club_fee(p)) + SUB(E(club_join(p)))])
    return TABLE(rows, ['모임', '요일, 회비, 참여'])


courts = [p for p in D if p['kind'] == 'court']
pubs = [p for p in D if p['kind'] == 'public']
clubs = [p for p in D if p['kind'] == 'club']
NC, NP, NCL = len(courts), len(pubs), len(clubs)
TOTAL = NC + NP + NCL
assert (NC, NP, NCL) == (26, 7, 28)
seoul_c = [p for p in courts if p['region'] == '서울' and p['id'] not in ('dufox', 'ytennis')]
other_c = [p for p in courts if p['region'] != '서울']
ORDER = ['gwangnaru', 'gangdong_pickleball', 'seongnam_cityhall', 'gwacheon', 'paju_sannae', 'suwon_seryu', 'yonsei']
pubs.sort(key=lambda p: ORDER.index(p['id']))
CAP = {'서울', '경기', '인천'}
club_groups = [('서울', [p for p in clubs if p['region'] == '서울']),
               ('경기, 인천', [p for p in clubs if p['region'] in ('경기', '인천')]),
               ('지방', [p for p in clubs if p['region'] not in CAP])]
free_pad = [short(p['name']) for p in D if p['paddle'] == '무료대여']
paid_pad = [short(p['name']) for p in D if p['paddle'] == '유료대여']
bring_pad = [short(p['name']) for p in D if p['paddle'] == '개인 지참']


TAGS_HUB = '피클볼, 피클볼장, 피클볼코트, 서울피클볼, 실내피클볼, 무료피클볼장, 피클볼동호회, 피클볼패들대여, 광나루피클볼장, 강동구피클볼장'
TAGS_RV = '피클볼, 피클볼장후기, 피클볼코트, 스포모티브, 피클리스트, 피클존, 316피클볼, 플랩모어랠리, 서울피클볼, 파주피클볼'

# ================= 글 1: 전국 총정리 (기존 글 수정) =================
# 대회, 강습 일정은 이 글에 넣지 않는다 (주인 지시 2026-12-10: 대회 일정은 별도 글, 대회와 강습은 섞지 않음)
TITLE_HUB = '피클볼 어디서 치지? 전국 피클볼장, 동호회 %d곳 총정리와 지도 (12월 업데이트)' % TOTAL
h = []
A = h.append
A(P(B('%s 업데이트<br>유료 코트 %d, 공공 코트 %d, 동호회 %d' % (DATE, NC, NP, NCL)), 'color:%s;font-size:15px;' % GREEN))
A(P('피클볼 칠 곳을 찾다 보면 네이버 예약, 인스타, 당근, 오픈채팅을 다 뒤져야 하더라고요. 그래서 전국 ' + str(TOTAL) + '곳을 한 번에 모았어요. 글보다 지도가 편하신 분은 아래 링크부터 눌러 보세요.'))
A(LINK())
A(SMALL('표는 비교하기 쉽게 줄여 썼고, 실외라고 안 적힌 곳은 실내예요. 주소, 예약 방법, 운영 시간은 지도에서 이름을 누르면 나와요. 요금과 운영 시간은 자주 바뀌어요. 가기 전에 예약 페이지를 한 번 더 확인해 주세요. 직접 가 본 곳의 별점 후기는 블로그의 \'피클볼장 방문 후기\' 카테고리에 따로 모았어요.'))

A(H('📌 이번 업데이트 (%s)' % DATE_SHORT))
A(P(B('새로 넣은 곳') + '<br>'
    '유료 코트: 피크랠리 피클볼 라운지 오산 (실내 1면, 운영자 제공 정보)', 'font-size:15px;'))
A(P(B('바뀐 내용') + '<br>'
    '제이필드1977 송도: 코트당 최대 6명이라 6명 대관에 딱 맞아요', 'font-size:15px;'))
A(H3('지난 업데이트 (12월 9일)'))
A(P(B('새로 넣은 곳 8곳') + '<br>'
    '유료 코트: 랜드마크 피클볼 역삼, 팀찰스 테니스 선릉점, 제이필드1977 송도, 피클볼 하우스 하남 감일<br>'
    '무료 코트: 강동구 피클볼 전용구장 (7면), 성남시청공원 피클볼장<br>'
    '동호회: 깡패들 클럽, 피식클럽 (둘 다 강동 전용구장, 일요일)', 'font-size:15px;'))
A(P(B('바뀐 내용') + '<br>'
    '플랩 모어랠리 홍대: 패들 무료 대여 (12월까지)<br>'
    '고양 행주 피클볼장: 9면, 매일 07~22시 무료 자유 이용, 조명 있음<br>'
    '오늘부터 피클볼: 장소를 성진학교로 바로잡고 수요일 저녁 추가<br>'
    'piki pickleball club: 게스트 1만원 / 피클존 영등포: 코트 1면<br>'
    '연세대: 학생 동아리 연클 정보 추가', 'font-size:15px;'))

A(H('⚡ 30초 요약: 상황별로 고르기'))
SUMMARY = [
    ['혼자 가요', '오픈플레이 하는 곳: 스포모티브, 피클존, 해피클, 플랩 모어랠리 홍대, 피클히어 영종'],
    ['6명 이상 모였어요', '코트 대관: 세컨드랠리 (심야 시간당 1만원), 해피클, 휠라, 루트 피클볼 하남, 제이필드1977 송도 (코트당 최대 6명)<br>인원 제한은 예약 때 확인 (피클박스는 최대 4명)'],
    ['돈 안 쓰고 싶어요', '실외: 강동구 전용구장 (평일 오픈플레이), 고양 행주, 과천<br>실내: 파주 산내 체육관 (예약)<br>성남시청공원은 겨울엔 스케이트장<br>싸게: 광나루 (1시간 평일 4천원, 예약)'],
    ['패들이 없어요', '무료 대여: 휠라, 피클박스, 세컨드랠리, 공터, 모어랠리 (12월까지)'],
    ['겨울이에요', '실내 코트로. 광나루는 11월부터 07~18시, 조명 없음'],
    ['외국인 친구와', '영어 지도: playpickleballkorea.com/en/'],
]
for lab, tx in SUMMARY:
    A(P(B('✔ ' + lab) + '<br>' + tx))

A(H('1. 서울 유료 코트 (%d곳)' % len(seoul_c)))
A(P('대부분 코트 1~2면이라 예약은 필수예요. 레슨 위주로는 논현동 듀폭스 피클볼 아카데미, 연희동 Y테니스아카데미 피클볼센터도 있어요.'))
A(court_table(seoul_c))
A(SMALL('💡 힐피클볼: ' + EXTRA['hill']))
A(H('2. 경기, 인천, 지방 유료 코트 (%d곳)' % len(other_c)))
A(court_table(other_c))
A(SMALL('💡 피클리스트: ' + EXTRA['picklist']))
A(H('3. 무료, 공공 코트 (%d곳 + 고양 행주)' % len(pubs)))
A(public_table(pubs))
A(P('광진구민체육센터처럼 구 시설관리공단에서 피클볼 강좌를 여는 곳도 늘고 있어요. 동네 시설관리공단 예약 사이트에서 \'피클볼\'로 검색해 보세요. 이런 강좌는 패들 지참인 곳이 많아요.', 'margin-top:20px;'))
A(H('4. 동호회와 오픈채팅 (%d곳)' % len(clubs)))
A(P('피클볼은 복식이 기본이라 처음 보는 사람과 섞여 치는 게 자연스러워요. 같이 칠 사람이 없으면 동호회부터 들어가 보세요.'))
for g, lst in club_groups:
    A(H3('%s (%d곳)' % (g, len(lst))))
    A(club_table(lst))
A(P('우리 동네가 없으면 토픽(totalpickleball.kr) 클럽 찾기나 카톡 오픈채팅에서 \'동네 이름 + 피클볼\'로 검색해 보세요.', 'margin-top:20px;'))
A(H('5. 패들 없어도 되는 곳'))
A(P(B('무료 대여 (%d곳)' % len(free_pad)) + '<br>' + E(', '.join(free_pad))))
A(P(B('유료 대여 (%d곳)' % len(paid_pad)) + '<br>' + E(', '.join(paid_pad))))
A(P(B('꼭 챙겨 갈 곳') + '<br>' + E(', '.join(bring_pad)) + ', 구민체육센터 강좌'))
A(SMALL('시설 안내나 예약 화면에 적힌 것만 모았어요. 랜드마크 피클볼은 2025년 방문기 기준이에요. 나머지는 예약할 때 물어보세요.'))
A(H('6. 처음 가기 전 체크리스트'))
A(P('☑ 혼자면 오픈플레이, 6명 이상 모이면 대관<br>☑ 실내화 (밖에서 신던 운동화 안 되는 곳이 있어요)<br>☑ 패들과 공 (위 5번 확인)<br>'
    '☑ 공공 코트 예약 열리는 시간 (광나루는 14일 전 10시 선착순)<br>☑ 겨울엔 실내로. 실외는 바람에 공이 날아가요<br>'
    '☑ 취소 규정 (당일 취소 환불 안 되는 곳이 많아요)'))
A(H('마치며'))
A(P('정리하는 동안에도 새 코트가 계속 생겨서, 바뀔 때마다 맨 위 \'이번 업데이트\'에 적어 둘게요. 빠진 코트나 모임은 댓글, 카카오톡 오픈채팅(' + KAKAO + '), 인스타 DM(@pickle.lab.korea)으로 알려 주세요. 확인하고 지도랑 같이 고쳐 둘게요.'))
A(LINK())
A(SMALL(B('참고한 곳 (%s 기준)' % DATE) + '<br>각 시설 네이버 예약 화면과 공식 사이트, 서울시 공공서비스예약, 미래한강본부, 과천시, 수원시, 파주시, 고양시, 성남도시개발공사, 강동구체육회 안내, 토픽, 스포츠클럽포털, 당근 모임, 라켓타임, 365d24h, 각 클럽 인스타그램과 오픈채팅 소개글, Pickleball in Korea 노션, 언론 기사'))
HUB = '\n'.join(h)

# ================= 글 2: 직접 가 본 곳 후기 (새 글) =================
TITLE_RV = '피클볼장 내돈내산 후기 5곳: 스포모티브, 피클리스트, 피클존, 316 피클볼, 플랩 모어랠리'
r = []
A = r.append
A(P(B('%s 기준 | 직접 가서 친 곳만' % DATE), 'color:%s;font-size:15px;' % GREEN))
A(P('전국 피클볼장을 정리하면서 실제로 돈 내고 쳐 본 곳만 따로 모았어요. 별점은 순전히 제 기준이에요. 요금과 예약 정보는 %s 기준이라 가기 전에 한 번 더 확인해 주세요.' % DATE))
A(H('⭐ 한눈에 보기'))
A(TABLE([[B(E(short(by[i]['name']))) + SUB(E(by[i]['region'] + ' ' + by[i]['gu'])), '⭐' * n + '<br>' + E(one)] for i, n, one, _, _ in REVIEWS],
        ['코트', '별점, 한 줄']))
for k, (i, n, one, good, bad) in enumerate(REVIEWS, 1):
    p = by[i]
    A(H('%d. %s %s' % (k, E(short(p['name'])), '⭐' * n)))
    A(P(B('한 줄 평: ') + E(one), 'color:%s;' % GOLD))
    if good:
        A(P(B('👍 좋았던 점') + '<br>' + '<br>'.join('- ' + E(g) for g in good)))
    if bad:
        A(P(B('👎 아쉬운 점') + '<br>' + '<br>'.join('- ' + E(b) for b in bad)))
    one_p, court = split_price(p)
    rows = [('📍', p['addr']), ('🙋', '혼자: ' + one_p)]
    if court:
        rows.append(('🏟', '코트: ' + court))
    rows += [('🏓', '패들: ' + paddle_txt(p)), ('📲', '예약: ' + p['join'])]
    lab = {'📍': '주소', '🙋': '혼자', '🏟': '대관', '🏓': '패들', '📲': '예약'}
    A(P('<br>'.join('%s %s %s' % (ic, B(lab[ic] + ':'), E(tx.split(': ', 1)[1] if ic != '📍' else tx)) for ic, tx in rows)))
A(H('마치며'))
A(P('새로 가 보는 곳이 생기면 이 글에 계속 추가할게요. 다른 코트와 동호회까지 보고 싶으시면 블로그 공지의 전국 총정리 글이나 지도를 봐 주세요.'))
A(LINK())
RV = '\n'.join(r)

# ================= 글 3: 대회 일정 (새 글, 대회만. 강습 등 다른 일정은 넣지 않음) =================
import datetime
EV = json.load(open(os.path.join(HERE, '..', '_build', 'events.json'), encoding='utf-8'))
NOW = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)   # 한국 시간
NOWS = NOW.strftime('%Y-%m-%dT%H:%M')
TODAY = NOWS[:10]
WD = '월화수목금토일'


def ev_day(t):
    d = datetime.date.fromisoformat(t[:10])
    return '%d/%d (%s)' % (d.month, d.day, WD[d.weekday()])


def ev_when(e):
    s, en = e['start'], e.get('end') or e['start']
    if len(s) == 10:
        return ev_day(s) + ('' if en[:10] == s[:10] else ' ~ ' + ev_day(en))
    if en[:10] != s[:10]:
        return '%s %s ~ %s %s' % (ev_day(s), s[11:16], ev_day(en), en[11:16])
    return '%s %s~%s' % (ev_day(s), s[11:16], en[11:16])


def ev_deadline(e):
    r_ = e['reg_end']
    t = ev_day(r_) + (' ' + r_[11:16] if len(r_) > 10 else '')
    end = r_ if len(r_) > 10 else r_ + 'T23:59'
    return t + (' (마감)' if end < NOWS else '')


def ev_where(e, full=False):
    if e.get('place'):
        p = by[e['place']]
        return '%s, %s' % (short(p['name']), p['addr']) if full else short(p['name'])
    return e['where_ko'] if full else e['where_ko'].split(' (')[0]


TOUR = sorted([e for e in EV if e['type'] == 'tournament' and (e.get('end') or e['start'])[:10] >= TODAY],
              key=lambda x: x['start'])
assert TOUR and all(e['type'] == 'tournament' for e in TOUR)
months = []
for e in TOUR:
    m = int(e['start'][5:7])
    if m not in months:
        months.append(m)
MSPAN = '%d월~%d월' % (months[0], months[-1]) if len(months) > 1 else '%d월' % months[0]
FIRST = [e for e in TOUR if e.get('place') == 'gwangnaru']
TITLE_EV = '피클볼 대회 일정 %s: %d개 대회 접수 마감까지 정리 (%s 기준)' % (MSPAN, len(TOUR), DATE_SHORT)
TAGS_EV = '피클볼, 피클볼대회, 피클볼대회일정, 피클볼토너먼트, 한강리그, PnR, 피클볼동호인대회, 서울피클볼, 경기피클볼, 부산피클볼'
v = []
A = v.append
A(P(B('%s 기준 | 대회 %d개' % (DATE, len(TOUR))), 'color:%s;font-size:15px;' % GREEN))
A(P('피클볼 대회 정보는 카메라파이, 픽앤런, 협회 페이지에 흩어져 있어서 찾기가 번거롭더라고요. 주최 측 페이지에서 날짜, 장소, 참가비, 접수 마감을 확인한 대회만 모았어요.'))
A(SMALL('참가 자격(부수, DUPR)과 세부 규정은 대회마다 달라요. 신청 전에 각 대회 요강을 꼭 확인해 주세요. 주최 측 페이지에서 일시나 장소를 확인하지 못한 대회는 넣지 않았어요.'))
A(H('📅 한눈에 보기'))
for m in months:
    A(H3('%d월' % m))
    A(TABLE([[B(E(ev_when(e) if len(e['start']) == 10 else ev_day(e['start']))),
              B(E(e.get('short_ko') or e['ko'])) + SUB(E(ev_where(e))) + SUB(E('접수 마감 ' + ev_deadline(e)))]
             for e in TOUR if int(e['start'][5:7]) == m],
            ['날짜', '대회']))
A(H('🏓 대회별 안내'))
for k, e in enumerate(TOUR, 1):
    A(H3('%d. %s' % (k, E(e['ko']))))
    rows = [('일시', ev_when(e)), ('장소', ev_where(e, True)), ('주최', e.get('host') or '확인 필요'),
            ('참가비', e.get('fee_ko') or '확인 필요'),
            ('접수', '%s ~ %s' % (ev_day(e['reg_start']) + (' ' + e['reg_start'][11:16] if len(e['reg_start']) > 10 else ''), ev_deadline(e))),
            ('신청', e.get('reg_ko') or '확인 필요')]
    if e.get('note_ko'):
        rows.append(('참고', e['note_ko']))
    A(P('<br>'.join('%s %s' % (B('▪ ' + a + ':'), E(b)) for a, b in rows)))
    A(P('🔗 대회 페이지: <a href="%s" style="color:%s;">%s</a>' % (E(e['url']), BLUE, E(e['url'])), 'font-size:14px;'))
A(H('마치며'))
A(P('새 대회가 나오면 지도 사이트 대회 일정 달력에 먼저 올려요. 달력에서 날짜를 누르면 자세한 내용이 나오고, 접수 중인지도 바로 보여요. 빠진 대회는 댓글, 카카오톡 오픈채팅(' + KAKAO + '), 인스타 DM(@pickle.lab.korea)으로 알려 주세요.'))
A(P('📅 %s<br><a href="%sschedule.html" style="color:%s;">%sschedule.html</a>' % (B('피클볼 대회 일정 달력'), SITE, BLUE, SITE)))
A(SMALL(B('참고한 곳 (%s 기준)' % DATE) + '<br>' + E(', '.join(dict.fromkeys(e['src'] for e in TOUR))) + '. 접수 상태는 이 글을 쓴 시점 기준이에요.'))
EVP = '\n'.join(v)

# ================= 블로그 전체 구성 안내 =================
PROFILE = ('퇴근하면 피클볼 치는 직장인. 전국 피클볼장 %d곳 지도를 직접 만들어 운영해요. ' % TOTAL +
           '직접 가 본 코트 후기, 입문 팁, AI 비서 피클로 일 줄이는 이야기를 씁니다. '
           '지도 playpickleballkorea.com / 인스타 @pickle.lab.korea')
CATS = [
    ('피클볼', '상위 (묶음용)', ''),
    ('ㄴ 피클볼장 총정리', '하위', '글 1 (전국 %d곳), 공지로 고정' % TOTAL),
    ('ㄴ 피클볼장 방문 후기', '하위', '글 2 (내돈내산 5곳). 앞으로 한 곳 한 글'),
    ('ㄴ 피클볼 입문', '하위', '장비, 규칙, 패들 고르기 (다음 글 후보)'),
    ('ㄴ 피클볼 대회 일정', '하위', '글 3 (대회 일정, 대회만)'),
    ('ㄴ 동호회 탐방', '하위', '가 본 동호회 후기 (다음 글 후보)'),
    ('AI 비서 피클 실험', '상위', 'AI로 일 줄인 이야기'),
    ('직장인 생활 팁', '상위', '카카오톡 새 버전 글을 여기로'),
]
STEPS = '''
<ol>
<li><b>블로그 관리</b>에서 <b>메뉴, 글, 동영상 관리 &gt; 블로그</b>(카테고리 관리)로 가서 아래 표대로 카테고리를 만들어요. 지금 있는 '게시판'은 이름을 '피클볼장 총정리'로 바꾸면 기존 글이 그대로 들어가요. 하위 카테고리는 '피클볼'을 선택한 상태에서 추가해요.</li>
<li><b>기본 설정 &gt; 블로그 정보</b>의 소개글에 아래 소개글을 붙여 넣어요.</li>
<li>카카오톡 글은 <b>글 관리</b>에서 '직장인 생활 팁'으로 옮겨요.</li>
<li>글 1(전국 총정리)을 수정하고, 글 2(후기)와 글 3(대회 일정)을 새로 써요. 각 글 상자 안의 순서대로 하면 돼요.</li>
</ol>
<p class="s">관리 메뉴 이름은 제3자 안내 글 기준이라 실제 화면과 조금 다를 수 있어요.</p>'''


def post_section(n, title, cover, body, tagstr, how):
    return '''
<section><h2>글 %d</h2>%s
<div class="row"><b>사진</b> <a href="img/%s" download>%s</a> <span class="s">(따로 보내 드린 파일과 같아요)</span></div>
<div class="row"><b>제목</b> <span id="t%d">%s</span> <button onclick="cpt('t%d')">제목 복사</button></div>
<div class="row"><b>태그</b> <span id="g%d">%s</span> <button onclick="cpt('g%d')">태그 복사</button></div>
<div class="row"><button class="big" onclick="cpb('b%d')">본문 복사</button> <span class="s">버튼이 안 되면 아래 점선 상자 안을 클릭하고 Ctrl+A, Ctrl+C</span></div>
<div class="body" id="b%d" contenteditable="true" spellcheck="false">%s</div></section>''' % (n, how, cover, cover, n, E(title), n, n, E(tagstr), n, n, n, body)


HOW1 = '''<ol class="how"><li>블로그에서 기존 글 '피클볼 어디서 치지?'를 열고 <b>수정</b></li>
<li>본문을 한 번 클릭하고 <b>Ctrl+A</b>, <b>Delete</b>로 본문 지우기</li>
<li>본문 첫 줄에 <b>사진</b> 버튼으로 hub_cover.png 올리기 (첫 사진이 대표 이미지가 돼요)</li>
<li>사진 아래 줄을 클릭하고 <b>본문 복사</b> 한 것을 <b>Ctrl+V</b></li>
<li>제목 칸을 지우고 <b>제목 복사</b> 한 것을 붙여넣기</li>
<li><b>발행</b> 설정에서 카테고리 '피클볼장 총정리', 태그 넣기, <b>공지사항으로 등록</b> 체크 후 발행</li></ol>'''
HOW2 = '''<ol class="how"><li><b>글쓰기</b>로 새 글 열기</li>
<li>본문 첫 줄에 review_cover.png 올리고, 그 아래 줄에 <b>본문 복사</b> 한 것을 <b>Ctrl+V</b></li>
<li>제목 붙여넣기</li>
<li><b>발행</b> 설정에서 카테고리 '피클볼장 방문 후기', 태그 넣고 발행</li>
<li>직접 찍은 코트 사진이 있으면 각 코트 '기본 정보' 위에 넣으면 더 좋아요</li></ol>'''

HOW3 = '''<ol class="how"><li><b>글쓰기</b>로 새 글 열기</li>
<li>본문 첫 줄에 thumb_events.png 올리고 (대표 이미지, 차분한 쪽이 좋으면 events_cover.png), 그 아래 줄에 <b>본문 복사</b> 한 것을 <b>Ctrl+V</b></li>
<li>'한눈에 보기' 제목 바로 아래에 card_events_deadline.png (접수 마감 순서)</li>
<li>각 월 표(12월, 1월...) 바로 위에 card_events_월.png (예: card_events_12.png, card_events_1.png)</li>
<li>제목 붙여넣기</li>
<li><b>발행</b> 설정에서 카테고리 '피클볼 대회 일정', 태그 넣고 발행</li>
<li>접수 상태는 원고와 사진을 만든 시점 기준이에요. 발행이 늦어지면 make_blog.py와 make_images.py를 둘 다 다시 돌려 주세요 (사진의 대회 수, 마감 표시가 원고와 맞게)</li></ol>'''

cat_rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (E(a), E(b), E(c)) for a, b, c in CATS)
PAGE = '''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>블로그 개편 원고</title><style>
body{margin:0;background:#f2f3f5;font-family:-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;color:#222;line-height:1.7}
main{max-width:860px;margin:0 auto;padding:20px}section{background:#fff;border-radius:12px;padding:20px 22px;margin:0 0 20px}
h1{font-size:22px}h2{font-size:20px;margin:0 0 10px;color:#03a14a}.s{font-size:13px;color:#777}
table.c{border-collapse:collapse;width:100%;font-size:14px}table.c td,table.c th{border:1px solid #ddd;padding:7px 9px;text-align:left}table.c th{background:#f6f7f9}
.row{margin:8px 0;font-size:15px}.row>b{display:inline-block;width:44px}
button{background:#03c75a;color:#fff;border:0;border-radius:6px;padding:6px 10px;font-weight:700;cursor:pointer;margin-left:6px}button.big{font-size:16px;padding:10px 16px;margin:0}
.body{border:2px dashed #cfd4da;border-radius:10px;padding:16px;margin-top:10px;max-height:560px;overflow:auto;background:#fff;outline:none}
.how{font-size:15px;background:#f6f7f9;border-radius:8px;padding:10px 10px 10px 30px}
#msg{position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:#222;color:#fff;padding:8px 14px;border-radius:8px;display:none}
</style></head><body><main>
<h1>네이버 블로그 개편 원고 (''' + DATE + ''')</h1>
<section><h2>블로그 전체 구성</h2>''' + STEPS + '''
<table class="c"><tr><th>카테고리</th><th>종류</th><th>넣을 글</th></tr>''' + cat_rows + '''</table>
<div class="row" style="margin-top:12px"><b>소개</b> <span id="pf">''' + E(PROFILE) + '''</span> <button onclick="cpt('pf')">소개글 복사</button></div>
</section>''' + post_section(1, TITLE_HUB, 'hub_cover.png', HUB, TAGS_HUB, HOW1) + post_section(2, TITLE_RV, 'review_cover.png', RV, TAGS_RV, HOW2) + post_section(3, TITLE_EV, 'events_cover.png', EVP, TAGS_EV, HOW3) + '''
</main><div id="msg">복사됨</div><script>
function ok(){const m=document.getElementById('msg');m.style.display='block';setTimeout(()=>m.style.display='none',1500)}
function sel(el){const r=document.createRange();r.selectNodeContents(el);const s=getSelection();s.removeAllRanges();s.addRange(r);return s}
async function cpt(id){const t=document.getElementById(id).innerText;try{await navigator.clipboard.writeText(t);ok()}catch(e){const s=sel(document.getElementById(id));document.execCommand('copy');s.removeAllRanges();ok()}}
async function cpb(id){const el=document.getElementById(id);
try{await navigator.clipboard.write([new ClipboardItem({'text/html':new Blob([el.innerHTML],{type:'text/html'}),'text/plain':new Blob([el.innerText],{type:'text/plain'})})]);ok()}
catch(e){const s=sel(el);document.execCommand('copy');s.removeAllRanges();ok()}}
</script></body></html>'''
assert '·' not in PAGE
open(os.path.join(HERE, OUT), 'w', encoding='utf-8').write(PAGE)

# ================= 사진 (1080x1080) =================
IMG = os.path.join(HERE, 'img')
os.makedirs(IMG, exist_ok=True)
BASE = '''<html><head><meta charset="utf-8"><style>*{margin:0;box-sizing:border-box}
body{width:1080px;height:1080px;font-family:"Noto Sans CJK KR","Apple SD Gothic Neo",sans-serif;color:#fff;overflow:hidden}
.w{width:1080px;height:1080px;padding:90px 84px;position:relative;background:linear-gradient(160deg,#0b7d43 0%%,#04512b 100%%);overflow:hidden}
.k{display:inline-block;background:#d7f23a;color:#0b3d22;font-weight:900;font-size:34px;padding:10px 24px;border-radius:40px}
.t{font-size:96px;font-weight:900;line-height:1.18;margin-top:46px;letter-spacing:-2px}
.f{position:absolute;left:84px;right:84px;bottom:80px;font-size:34px;font-weight:700;display:flex;justify-content:space-between;opacity:.95}
.ball{position:absolute;right:-110px;top:-110px;width:400px;height:400px;border-radius:50%%;background:radial-gradient(circle at 40%% 60%%,#f4ff7a,#cfe12a)}
.ball i{position:absolute;width:40px;height:40px;border-radius:50%%;background:#a9bb1c}
%s</style></head><body><div class="w"><div class="ball"><i style="left:120px;top:240px"></i><i style="left:210px;top:300px"></i><i style="left:60px;top:170px"></i><i style="left:170px;top:170px"></i></div>%s</div></body></html>'''
hub_css = '''.n{display:flex;gap:22px;margin-top:64px}.n div{flex:1;background:rgba(255,255,255,.12);border-radius:22px;padding:26px 0;text-align:center}
.n b{display:block;font-size:84px;font-weight:900;color:#d7f23a;line-height:1.1}.n span{font-size:32px;font-weight:700}'''
hub_html = '''<span class="k">%s 업데이트</span><div class="t">피클볼<br>어디서 치지?</div>
<div style="font-size:46px;font-weight:800;margin-top:22px">전국 피클볼장, 동호회 %d곳 총정리</div>
<div class="n"><div><b>%d</b><span>유료 코트</span></div><div><b>%d</b><span>공공 코트</span></div><div><b>%d</b><span>동호회</span></div></div>
<div style="margin-top:52px;font-size:38px;font-weight:700">실내, 패들 무료, 오늘 여는 곳까지<br>지도에서 바로 골라 보세요</div>
<div class="f"><span>playpickleballkorea.com</span><span>@pickle.lab.korea</span></div>''' % (DATE_SHORT, TOTAL, NC, NP, NCL)
rv_css = '''.l{margin-top:36px}.l div{display:flex;justify-content:space-between;align-items:center;background:rgba(255,255,255,.12);border-radius:18px;padding:16px 28px;margin-bottom:14px;font-size:40px;font-weight:800}
.l em{font-style:normal;font-size:36px;letter-spacing:3px;color:#ffd84d}.l em u{text-decoration:none;opacity:.25}'''
rv_rows = ''.join('<div><span>%s</span><em>%s<u>%s</u></em></div>' % (E(short(by[i]['name'])), '★' * n, '★' * (5 - n)) for i, n, *_ in REVIEWS)
rv_html = '''<span class="k">내돈내산</span><div class="t" style="font-size:78px;margin-top:36px">피클볼장<br>직접 가 본 5곳 후기</div><div class="l">%s</div>
<div class="f"><span>pickle_lab</span><span>@pickle.lab.korea</span></div>''' % rv_rows
ev_rows = ''.join('<div><span>%s</span><em style="letter-spacing:0;color:#d7f23a">%s</em></div>' % (E(e.get('short_ko') or e['ko']), E(ev_day(e['start']).split(' ')[0])) for e in TOUR[:5])
ev_html = '''<span class="k">%s 기준</span><div class="t" style="font-size:78px;margin-top:36px">피클볼 대회 일정<br>%s %d개</div><div class="l">%s</div>
<div class="f"><span>playpickleballkorea.com</span><span>@pickle.lab.korea</span></div>''' % (DATE_SHORT, MSPAN, len(TOUR), ev_rows)
for name, css, body in [('hub_cover', hub_css, hub_html), ('review_cover', rv_css, rv_html), ('events_cover', rv_css, ev_html)]:
    open(os.path.join(TMP, '_%s.html' % name), 'w', encoding='utf-8').write(BASE % (css, body))
js = '''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1080}});
for(const n of ['hub_cover','review_cover','events_cover']){await p.goto('file://%s/_'+n+'.html');await p.screenshot({path:'%s/'+n+'.png'})}await b.close()})();''' % (TMP, IMG)
open(os.path.join(TMP, '_shot.js'), 'w').write(js)
subprocess.run(['node', os.path.join(TMP, '_shot.js')], check=True)
print('ok', len(PAGE), 'free', len(free_pad), 'paid', len(paid_pad))
