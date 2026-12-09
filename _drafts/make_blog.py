# 네이버 블로그 원고 + 디자인 제안서 생성기 (사이트 빌드와 무관)
# 사용: python3 _drafts/make_blog.py  ->  _drafts/blog_2026-12-09.html
import json, html, os

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, '..', '_build', 'data.json'), encoding='utf-8'))
E = html.escape
DATE = '2026년 12월 9일'
SITE = 'https://playpickleballkorea.com/'

NEW = {'jfield1977', 'landmark', 'pickleball_haus', 'team_charles', 'seongnam_cityhall',
       'gangdong_pickleball', 'c_gangpaddle', 'c_psick'}
# 블로그 기존 글에 적힌 주인 후기 그대로
REVIEW = {
    'spomotive': (5, '서울 코트 중 최고 (인스타에 자주 보임). 높은 층고의 개방감이 상쾌함'),
    'picklist': (5, '높은 층고 및 잘 관리된 시설'),
    'picklezone': (4, '깔끔한 시설, 아쉬운 교통편, 친절한 강사님'),
    'p316': (4, '시설 깔끔함. 만들어진 지 얼마 안 돼서 오픈플레이 구하기가 어려움'),
    'plab_morerally': (1, '층고 매우 낮음, 좌우 폭 매우 좁음. 신발, 패들 무료 대여. 편리한 매칭 시스템'),
}
# 블로그 기존 글의 메모 (주인이 쓴 문장)
EXTRA = {
    'hill': '같은 건물 \'클럽 롤러 힐\'이 12월 말 문 닫는다는 공지가 있어요. 피클볼 코트도 닫는지는 몰라서 예약 전에 꼭 물어보세요.',
    'picklist': '코트 4면에 샤워실까지 있는 전용 구장이라 대회도 자주 열려요. 12월 12일 피클볼 히어로즈 토너먼트.',
}
PADDLE = {'무료대여': '무료 대여', '유료대여': '유료 대여', '대여가능': '대여 가능 (무료/유료 확인 필요)',
          '개인 지참': '개인 지참', '확인 필요': '확인 필요'}


def tags(p):
    t = []
    if p['id'] in NEW:
        t.append('<span class="tg new">NEW</span>')
    io = p['inout']
    if io.startswith('실외'):
        t.append('<span class="tg out">실외</span>')
    elif '+' in io:
        t.append('<span class="tg out">일부 실외</span>')
    if p.get('unmanned'):
        t.append('<span class="tg">무인</span>')
    if p.get('lesson'):
        t.append('<span class="tg">레슨</span>')
    return ' '.join(t)


def stars(n):
    return '⭐' * n


def court_card(p):
    pr = p['price']
    one, court = (pr.split(' / 코트: ') + [''])[:2]
    one = one.replace('1인: ', '')
    rows = [('📍', p['addr'])]
    rows.append(('🙋', '혼자: ' + one))
    if court:
        rows.append(('🏟', '코트: ' + court))
    pad = PADDLE.get(p['paddle'], p['paddle'])
    nt = p.get('paddle_note', '')
    if nt.startswith(('유료 (', '무료 (')):
        pad = nt
    elif nt:
        pad += ' (' + nt + ')'
    rows.append(('🏓', '패들: ' + pad))
    rows.append(('📲', '예약: ' + p['join']))
    s = '<div class="card"><p class="nm"><b>%s</b> %s</p>' % (E(p['name']), tags(p))
    for ic, tx in rows:
        s += '<p class="ln">%s %s</p>' % (ic, E(tx))
    if p['id'] in EXTRA:
        s += '<p class="ln note">💡 %s</p>' % E(EXTRA[p['id']])
    if p['id'] in REVIEW:
        n, tx = REVIEW[p['id']]
        s += '<blockquote class="rv">내 후기 %s<br>%s</blockquote>' % (stars(n), E(tx))
    return s + '</div>'


def public_card(p):
    rows = [('📍', p['addr']), ('🏟', p['courts'] + ', ' + p['inout']), ('💰', p['price']),
            ('🕒', p['program']), ('📲', p['join'])]
    pad = PADDLE.get(p['paddle'], p['paddle'])
    rows.append(('🏓', '패들: ' + pad + (' (' + p['paddle_note'] + ')' if p.get('paddle_note') else '')))
    s = '<div class="card"><p class="nm"><b>%s</b> %s</p>' % (E(p['name']), tags(p))
    for ic, tx in rows:
        s += '<p class="ln">%s %s</p>' % (ic, E(tx))
    return s + '</div>'


def club_line(p):
    s = '<div class="club"><p class="nm"><b>%s</b> %s</p>' % (E(p['name']), tags(p))
    s += '<p class="ln">🗓 %s</p>' % E(p['program'])
    s += '<p class="ln">💰 %s</p>' % E(p['price'])
    s += '<p class="ln">🙋 %s</p>' % E(p['join'])
    if p['paddle'] == '무료대여':
        s += '<p class="ln">🏓 패들 무료 대여</p>'
    return s + '</div>'


courts = [p for p in D if p['kind'] == 'court']
pubs = [p for p in D if p['kind'] == 'public']
clubs = [p for p in D if p['kind'] == 'club']
assert (len(courts), len(pubs), len(clubs)) == (25, 7, 28), (len(courts), len(pubs), len(clubs))
LESSON_ONLY = {'dufox', 'ytennis'}
seoul_c = [p for p in courts if p['region'] == '서울' and p['id'] not in LESSON_ONLY]
other_c = [p for p in courts if p['region'] != '서울']
PUB_ORDER = ['gwangnaru', 'gangdong_pickleball', 'seongnam_cityhall', 'gwacheon', 'paju_sannae', 'suwon_seryu', 'yonsei']
pubs.sort(key=lambda p: PUB_ORDER.index(p['id']))
CAP = {'서울', '경기', '인천'}
club_groups = [('서울', [p for p in clubs if p['region'] == '서울']),
               ('경기, 인천', [p for p in clubs if p['region'] in ('경기', '인천')]),
               ('지방', [p for p in clubs if p['region'] not in CAP])]

by = {p['id']: p for p in D}
free_pad = [p['name'] for p in D if p['paddle'] == '무료대여']
paid_pad = [p['name'] for p in D if p['paddle'] == '유료대여']
bring_pad = [p['name'] for p in D if p['paddle'] == '개인 지참']


def short(n):
    return n.split(' (')[0]


# ---------------- 원고 ----------------
post = []
A = post.append
A('<p class="kicker">%s 업데이트 | 유료 코트 25, 공공 코트 7, 동호회 28</p>' % DATE)
A('<h1>피클볼 어디서 치지? 전국 코트, 동호회 60곳 지도와 직접 가 본 후기</h1>')
A('<p>피클볼 칠 곳을 찾다 보면 네이버 예약, 인스타, 당근, 오픈채팅을 다 뒤져야 하더라고요. 그래서 한 번에 모았어요. 글보다 지도가 편하신 분은 아래 링크부터 눌러 보세요. 실내만, 패들 무료만, 오늘 여는 곳만 골라 볼 수 있어요.</p>')
A('<p class="link">🗺 <b>전국 피클볼 코트 지도</b><br><a href="%s">%s</a></p>' % (SITE, SITE))
A('<p class="small">요금과 운영 시간은 자주 바뀌어요. 가기 전에 예약 페이지를 한 번 더 확인해 주세요.</p>')
A('<hr>')

A('<h2>📌 이번 업데이트 (12월 9일)</h2>')
A('<blockquote class="box"><b>새로 넣은 곳 8곳</b><br>'
  '유료 코트: 랜드마크 피클볼 역삼, 팀찰스 테니스 선릉점, 제이필드1977 송도, 피클볼 하우스 하남 감일<br>'
  '무료 코트: 강동구 피클볼 전용구장 (7면), 성남시청공원 피클볼장<br>'
  '동호회: 깡패들 클럽, 피식클럽 (둘 다 강동 전용구장, 일요일)<br><br>'
  '<b>바뀐 내용</b><br>'
  '플랩 모어랠리 홍대: 패들 유료에서 무료 대여로 (12월까지)<br>'
  '고양 행주 피클볼장: 9면, 매일 07~22시 무료 자유 이용, 조명 있음<br>'
  '오늘부터 피클볼: 장소를 성진학교로 바로잡고 수요일 저녁 추가<br>'
  'piki pickleball club: 게스트 1만원<br>'
  '피클존 영등포: 코트 1면<br>'
  '연세대: 학생 동아리 연클 정보 추가</blockquote>')

A('<h2>⚡ 30초 요약: 상황별로 고르기</h2>')
A('<table class="sum"><tr><th>이럴 때</th><th>여기로</th></tr>'
  '<tr><td>혼자 가요</td><td>오픈플레이 하는 곳: 스포모티브, 피클존, 해피클, 플랩 모어랠리 홍대, 피클히어 영종</td></tr>'
  '<tr><td>넷이서 쳐요</td><td>코트 대관: 세컨드랠리 (심야 시간당 1만원), 해피클, 피클박스, 휠라</td></tr>'
  '<tr><td>돈 안 쓰고 싶어요</td><td>실외: 강동구 전용구장 (평일 오픈플레이), 고양 행주, 과천 / 실내: 파주 산내 체육관 (예약). 성남시청공원은 겨울엔 스케이트장</td></tr>'
  '<tr><td>패들이 없어요</td><td>무료 대여: 휠라, 피클박스, 세컨드랠리, 공터, 모어랠리 (12월까지)</td></tr>'
  '<tr><td>겨울이에요</td><td>실내 코트로. 광나루는 11월부터 07~18시, 조명 없음</td></tr>'
  '<tr><td>외국인 친구와</td><td>영어 지도: playpickleballkorea.com/en/</td></tr></table>')
A('<hr>')

A('<h2>⭐ 직접 가 본 곳 5</h2>')
A('<p>내돈내산으로 쳐 본 곳만 별점을 달았어요.</p>')
for pid in ['spomotive', 'picklist', 'picklezone', 'p316', 'plab_morerally']:
    n, tx = REVIEW[pid]
    A('<p class="ln"><b>%s</b> %s<br>%s</p>' % (E(short(by[pid]['name'])), stars(n), E(tx)))
A('<hr>')

A('<h2>1. 서울 유료 코트 (%d곳)</h2>' % len(seoul_c))
A('<p>대부분 코트 1~2면이라 예약은 필수예요. 레슨 위주로는 논현동 듀폭스 피클볼 아카데미, 연희동 Y테니스아카데미 피클볼센터도 있어요.</p>')
for p in seoul_c:
    A(court_card(p))
A('<hr>')
A('<h2>2. 경기, 인천, 지방 유료 코트 (%d곳)</h2>' % len(other_c))
for p in other_c:
    A(court_card(p))
A('<hr>')
A('<h2>3. 무료, 공공 코트 (%d곳 + 고양 행주)</h2>' % len(pubs))
A('<p>고양 행주 피클볼장 (9면, 매일 07~22시, 무료 자유 이용)은 고양시피클볼협회가 쓰는 곳이라 동호회 쪽에 함께 적었어요.</p>')
for p in pubs:
    A(public_card(p))
A('<p>광진구민체육센터처럼 구 시설관리공단에서 피클볼 강좌를 여는 곳도 늘고 있어요. 동네 시설관리공단 예약 사이트에서 \'피클볼\'로 검색해 보세요. 이런 강좌는 패들 지참인 곳이 많아요.</p>')
A('<hr>')
A('<h2>4. 동호회와 오픈채팅 (%d곳)</h2>' % len(clubs))
A('<p>피클볼은 복식이 기본이라 처음 보는 사람과 섞여 치는 게 자연스러워요. 같이 칠 사람이 없으면 동호회부터 들어가 보세요.</p>')
for g, lst in club_groups:
    A('<h3>%s</h3>' % g)
    for p in lst:
        A(club_line(p))
A('<p>우리 동네가 없으면 토픽(totalpickleball.kr) 클럽 찾기나 카톡 오픈채팅에서 \'동네 이름 + 피클볼\'로 검색해 보세요.</p>')
A('<hr>')
A('<h2>5. 패들 없어도 되는 곳</h2>')
A('<p><b>무료 대여 (%d곳)</b><br>%s</p>' % (len(free_pad), E(', '.join(short(n) for n in free_pad))))
A('<p><b>유료 대여 (%d곳)</b><br>%s</p>' % (len(paid_pad), E(', '.join(short(n) for n in paid_pad))))
A('<p><b>꼭 챙겨 갈 곳</b><br>%s, 구민체육센터 강좌</p>' % E(', '.join(short(n) for n in bring_pad)))
A('<p class="small">시설 안내나 예약 화면에 적힌 것만 모았어요. 랜드마크 피클볼은 2025년 방문기 기준이에요. 나머지는 예약할 때 물어보세요.</p>')
A('<hr>')
A('<h2>6. 처음 가기 전 체크리스트</h2>')
A('<p class="ln">☑ 혼자면 오픈플레이, 넷이면 대관</p>'
  '<p class="ln">☑ 실내화 (밖에서 신던 운동화 안 되는 곳이 있어요)</p>'
  '<p class="ln">☑ 패들과 공 (위 5번 확인)</p>'
  '<p class="ln">☑ 공공 코트 예약 열리는 시간 (광나루는 14일 전 10시 선착순)</p>'
  '<p class="ln">☑ 겨울엔 실내로. 실외는 바람에 공이 날아가요</p>'
  '<p class="ln">☑ 취소 규정 (당일 취소 환불 안 되는 곳이 많아요)</p>')
A('<hr>')
A('<h2>마치며</h2>')
A('<p>정리하는 동안에도 새 코트가 계속 생겨서 업데이트할 때마다 맨 위 \'이번 업데이트\'에 적어 둘게요. 빠진 코트나 모임은 댓글이나 인스타 DM(@pickle.lab.korea)으로 알려 주세요. 확인하고 지도랑 같이 고쳐 둘게요.</p>')
A('<p class="link">🗺 지도로 다시 보기: <a href="%s">%s</a></p>' % (SITE, SITE))
A('<p class="small"><b>참고한 곳 (%s 기준)</b><br>'
  '각 시설 네이버 예약 화면과 공식 사이트, 서울시 공공서비스예약, 미래한강본부, 과천시, 수원시, 파주시, 고양시, 성남도시개발공사, 강동구체육회 안내, 토픽, 스포츠클럽포털, 당근 모임, 라켓타임, 365d24h, 각 클럽 인스타그램과 오픈채팅 소개글, Pickleball in Korea 노션, 언론 기사</p>' % DATE)
A('<p class="small">#피클볼 #피클볼코트 #피클볼장 #서울피클볼 #실내피클볼 #피클볼동호회 #피클볼오픈채팅 #피클볼패들대여 #광나루피클볼장 #강동구피클볼장 #무료피클볼장 #피클볼대관</p>')
POST = '\n'.join(post)

# ---------------- 제안서 ----------------
PROPOSAL = '''
<h1>네이버 블로그 개편 제안 (%s)</h1>
<p class="small">아래 오른쪽(모바일에서는 아래쪽) 원고는 data.json 기준으로 자동 생성했어요. '원고 복사'를 누른 뒤 스마트에디터에 붙여 넣으면 됩니다.</p>

<h2>A. 지금 글에서 바꾸면 좋은 점</h2>
<table class="sum">
<tr><th>지금</th><th>문제</th><th>제안</th></tr>
<tr><td>본문 "전국 50곳", 링크 카드 "60곳"</td><td>숫자가 서로 달라 신뢰도가 떨어짐</td><td>맨 위 한 줄에 "유료 25, 공공 7, 동호회 28" 고정</td></tr>
<tr><td>"색깔 보는 법" 범례 3번 반복</td><td>모바일 앱에서는 셀 색이 잘 안 보이고, 범례를 읽어야 표가 이해됨</td><td>색 대신 글자 태그 [실외] [NEW] [무인] [레슨]</td></tr>
<tr><td>4칸짜리 표 (이름/주소, 요금 2줄, 후기)</td><td>휴대폰 화면에서 칸이 좁아 글자가 세로로 쪼개짐</td><td>한 곳당 카드 1개: 이름, 📍주소, 🙋혼자, 🏟코트, 🏓패들, 📲예약 줄</td></tr>
<tr><td>후기 별점이 표 안에 흩어짐</td><td>제목의 "내돈내산 후기"가 어디 있는지 안 보임</td><td>"⭐ 직접 가 본 곳 5"를 목록 앞에 따로 두고, 카드 안에는 인용구로</td></tr>
<tr><td>목록부터 시작</td><td>읽는 사람은 "나는 어디 가야 하지"가 먼저 궁금함</td><td>"30초 요약: 상황별로 고르기" 표를 목록 앞에</td></tr>
<tr><td>패들 표가 따로 길게 있음</td><td>같은 내용이 카드와 중복</td><td>카드에 패들 줄을 넣고, 5번은 이름만 한 줄씩 요약</td></tr>
<tr><td>업데이트 날짜만 있음</td><td>뭐가 바뀌었는지 다시 온 사람이 알 수 없음</td><td>맨 위 "📌 이번 업데이트" 상자 (새로 넣은 곳, 바뀐 곳)</td></tr>
<tr><td>지도 링크가 앞에 한 번</td><td>긴 글 끝에서 다시 위로 올라가야 함</td><td>글 처음과 끝에 지도 링크 카드 2번</td></tr>
</table>

<h2>B. 스마트에디터에서 이렇게 만드세요</h2>
<table class="sum">
<tr><th>원고 요소</th><th>에디터에서 쓸 것</th></tr>
<tr><td>큰 제목 (1. 서울 유료 코트 등)</td><td>본문 '소제목' 스타일, 앞에 이모지 하나</td></tr>
<tr><td>📌 이번 업데이트</td><td>인용구 '버티컬 라인' 또는 '박스' 스타일</td></tr>
<tr><td>카드 사이 구분</td><td>구분선 (짧은 선 스타일), 큰 단락 사이에만</td></tr>
<tr><td>내 후기</td><td>인용구 '따옴표' 스타일, 별점 이모지</td></tr>
<tr><td>지도 링크</td><td>주소를 붙여 넣으면 자동으로 링크 카드가 생겨요 (글 처음과 끝)</td></tr>
<tr><td>주소</td><td>'장소' 첨부를 쓰면 지도 썸네일이 생기지만 글이 길어져서, 직접 가 본 5곳만 추천</td></tr>
<tr><td>태그 [실외] [NEW]</td><td>글자 배경색 (실외는 하늘색, NEW는 연두색) 2색만</td></tr>
<tr><td>대표 이미지</td><td>지도 화면 캡처 + 큰 글씨 "전국 60곳 지도 | 12월 업데이트"</td></tr>
</table>

<h2>C. 블로그 전체 구성</h2>
<table class="sum">
<tr><th>항목</th><th>제안</th></tr>
<tr><td>카테고리</td><td>📍 피클볼 코트 지도 (이 글, 공지로 고정)<br>🏓 코트 방문 후기 (한 곳 한 글)<br>🔰 피클볼 입문 (장비, 규칙, 패들 고르기)<br>👥 동호회 탐방<br>🤖 AI 비서 피클 실험<br>💼 직장인 생활 팁 (카카오톡 글은 여기로)</td></tr>
<tr><td>공지</td><td>이 글을 공지로 등록해서 블로그 첫 화면 맨 위에 고정</td></tr>
<tr><td>프로필 소개 첫 줄</td><td>"전국 피클볼 코트 60곳 지도 운영 중 playpickleballkorea.com" (블로그에 들어온 사람이 바로 지도로 가게)</td></tr>
<tr><td>시리즈 글</td><td>이 글은 '허브'로 두고, 직접 가 본 곳마다 후기 글을 따로 써서 이 글 카드 아래에 링크. 후기 글 끝에는 "전국 지도와 다른 코트는 여기" 링크로 다시 허브로</td></tr>
<tr><td>검색 키워드 글 (나중에)</td><td>서울 실내 피클볼장, 무료 피클볼장, 피클볼 패들 대여, 피클볼 동호회처럼 검색어 하나에 글 하나. 내용은 지도 데이터에서 그대로 뽑기</td></tr>
<tr><td>제목</td><td>"피클볼 어디서 치지? 전국 코트, 동호회 60곳 지도와 직접 가 본 후기" (지금 제목의 '소모임', '총정리 및'은 빼서 짧게)</td></tr>
</table>
<p class="small">기존 글의 주소(URL)와 공감, 조회수를 살리려면 새 글을 쓰지 말고 지금 글을 '수정'해서 원고를 바꿔 넣는 걸 추천해요.</p>
''' % DATE

CSS = '''
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;background:#f2f3f5;color:#222;line-height:1.7}
.wrap{display:flex;gap:24px;max-width:1200px;margin:0 auto;padding:24px;align-items:flex-start}
.prop{flex:1;min-width:0;background:#fff;border-radius:12px;padding:24px}
.phone{width:420px;flex:none;position:sticky;top:12px}
.bar{display:flex;gap:8px;align-items:center;margin-bottom:8px}.bar button{background:#03c75a;color:#fff;border:0;border-radius:8px;padding:10px 14px;font-size:15px;font-weight:700;cursor:pointer}
#msg{font-size:13px;color:#555}
#post{background:#fff;border-radius:12px;padding:20px 18px;max-height:calc(100vh - 80px);overflow:auto;font-size:15px}
h1{font-size:22px;line-height:1.4;margin:6px 0 12px}h2{font-size:18px;margin:26px 0 10px}h3{font-size:16px;margin:20px 0 8px;color:#03a14a}
table.sum{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0}table.sum th,table.sum td{border:1px solid #ddd;padding:8px;vertical-align:top;text-align:left}table.sum th{background:#f6f7f9}
.kicker{font-size:13px;color:#03a14a;font-weight:700;margin:0}.small{font-size:13px;color:#666}
.link{background:#f6f7f9;border:1px solid #e3e5e8;border-radius:8px;padding:12px}
.box{border-left:4px solid #03c75a;background:#f3fbf6;margin:8px 0;padding:12px 14px;font-size:14px}
.card,.club{border-top:1px solid #eee;padding:12px 0}.card p,.club p{margin:2px 0}.nm{font-size:16px}
.ln{font-size:14px}.note{color:#8a5a00}
.rv{margin:8px 0 0;padding:10px 12px;background:#fff8e1;border-left:4px solid #f5b400;font-size:14px}
.tg{display:inline-block;font-size:11px;font-weight:700;padding:1px 6px;border-radius:4px;background:#eef0f3;color:#444;vertical-align:2px}
.tg.out{background:#dff1ff;color:#0a5fa8}.tg.new{background:#e2f7e9;color:#027a37}
hr{border:0;border-top:2px solid #e3e5e8;margin:22px 0}
@media(max-width:900px){.wrap{flex-direction:column;padding:12px}.phone{width:100%;position:static}#post{max-height:none}}
'''

JS = '''
async function cp(){const el=document.getElementById('post');const h=el.innerHTML,t=el.innerText;
try{await navigator.clipboard.write([new ClipboardItem({'text/html':new Blob([h],{type:'text/html'}),'text/plain':new Blob([t],{type:'text/plain'})})]);ok()}
catch(e){const r=document.createRange();r.selectNodeContents(el);const s=getSelection();s.removeAllRanges();s.addRange(r);document.execCommand('copy');s.removeAllRanges();ok()}}
function ok(){document.getElementById('msg').textContent='복사됨. 스마트에디터 본문에 붙여 넣으세요.'}
'''

out = '''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>블로그 개편 제안과 원고</title><style>%s</style></head><body>
<div class="wrap"><div class="prop">%s</div>
<div class="phone"><div class="bar"><button onclick="cp()">원고 복사</button><span id="msg">모바일 화면 너비로 본 원고</span></div>
<div id="post">%s</div></div></div><script>%s</script></body></html>''' % (CSS, PROPOSAL, POST, JS)
assert '·' not in out
open(os.path.join(HERE, 'blog_2026-12-09.html'), 'w', encoding='utf-8').write(out)
print('ok', len(out), 'free', len(free_pad), 'paid', len(paid_pad), 'bring', bring_pad)
