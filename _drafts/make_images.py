# 블로그용 이미지 생성 (사이트 빌드와 무관)
# 사용: python3 _drafts/make_images.py  ->  _drafts/img/*.png
# 폰트: Black Han Sans, Noto Sans KR (OFL, _drafts/fonts)
import os, subprocess, tempfile, json

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = 'file://' + os.path.join(HERE, 'fonts')
OUT = os.path.join(HERE, 'img')
TMP = tempfile.mkdtemp()
TOTAL = len(json.load(open(os.path.join(HERE, '..', '_build', 'data.json'), encoding='utf-8')))
DATE = '2026년 12월 11일'
os.makedirs(OUT, exist_ok=True)

FACES = ''.join(
    "@font-face{font-family:'%s';src:url('%s/%s') format('woff2');font-weight:%s;unicode-range:%s}" % (fam, FONT, f, w, ur)
    for fam, f, w, ur in [
        ('BHS', 'black-han-sans-korean-400-normal.woff2', 400, 'U+1100-11FF,U+3130-318F,U+AC00-D7AF'),
        ('BHS', 'black-han-sans-latin-400-normal.woff2', 400, 'U+0000-00FF,U+2000-206F'),
        ('NS', 'noto-sans-kr-korean-500-normal.woff2', 500, 'U+1100-11FF,U+3130-318F,U+AC00-D7AF'),
        ('NS', 'noto-sans-kr-korean-700-normal.woff2', 700, 'U+1100-11FF,U+3130-318F,U+AC00-D7AF'),
        ('NS', 'noto-sans-kr-korean-900-normal.woff2', 900, 'U+1100-11FF,U+3130-318F,U+AC00-D7AF'),
        ('NS', 'noto-sans-kr-latin-500-normal.woff2', 500, 'U+0000-00FF,U+2000-206F'),
        ('NS', 'noto-sans-kr-latin-700-normal.woff2', 700, 'U+0000-00FF,U+2000-206F'),
        ('NS', 'noto-sans-kr-latin-900-normal.woff2', 900, 'U+0000-00FF,U+2000-206F'),
    ])

BASE_CSS = FACES + '''
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'NS',sans-serif;overflow:hidden}
.c{position:relative;overflow:hidden}
.d{font-family:'BHS','NS',sans-serif;font-weight:400;letter-spacing:-1px}
.ball{position:absolute;border-radius:50%;background:radial-gradient(circle at 38% 35%,#f7ff8a,#d4e62c 70%,#b9cb17)}
.ball i{position:absolute;border-radius:50%;background:#a3b412}
.pill{display:inline-block;font-weight:900;border-radius:999px}
.foot{position:absolute;left:0;right:0;bottom:0;display:flex;justify-content:space-between;font-weight:700}
'''


def ball(size, x, y):
    h = size // 9
    holes = ''.join('<i style="width:%dpx;height:%dpx;left:%dpx;top:%dpx"></i>' % (h, h, int(size * a), int(size * b))
                    for a, b in [(.28, .22), (.55, .3), (.38, .5), (.65, .58), (.3, .74), (.55, .8)])
    return '<div class="ball" style="width:%dpx;height:%dpx;left:%dpx;top:%dpx">%s</div>' % (size, size, x, y, holes)


IMAGES = {}

# 1. 총정리 썸네일: 공짜로 치는 곳
IMAGES['thumb_free'] = (1080, 1080, '''
<div class="c" style="width:1080px;height:1080px;background:#ffe14d;padding:80px 76px">
''' + ball(520, 700, -150) + '''
<span class="pill" style="background:#111;color:#ffe14d;font-size:38px;padding:12px 30px">전국 ''' + str(TOTAL) + '''곳 총정리</span>
<div class="d" style="font-size:170px;line-height:1.08;color:#111;margin-top:54px">피클볼<br>
<span style="background:#ff3b30;color:#fff;padding:0 22px;display:inline-block;transform:rotate(-2deg);margin:10px 0">공짜로</span><br>치는 곳 있다</div>
<div style="position:absolute;left:76px;right:76px;bottom:70px;background:#111;color:#fff;border-radius:22px;padding:26px 34px;font-size:40px;font-weight:900;line-height:1.35">
무료 코트 5곳 <span style="color:#ffe14d">+ 시간당 1만원 코트</span>까지<br><span style="font-size:30px;font-weight:500;color:#cfcfcf">''' + DATE + ''' 업데이트 | playpickleballkorea.com</span></div>
</div>''')

# 2. 총정리 썸네일: 혼자, 패들 없어도
IMAGES['thumb_solo'] = (1080, 1080, '''
<div class="c" style="width:1080px;height:1080px;background:#0d3b26;padding:86px 76px;color:#fff">
''' + ball(300, 770, 560) + '''
<div style="font-size:44px;font-weight:900;color:#d7f23a">피클볼 처음인데...</div>
<div class="d" style="font-size:132px;line-height:1.22;margin-top:40px">
<div>혼자 가도 <span style="background:#d7f23a;color:#0d3b26;padding:0 18px;border-radius:14px">OK</span></div>
<div>패들 없어도 <span style="background:#d7f23a;color:#0d3b26;padding:0 18px;border-radius:14px">OK</span></div></div>
<div style="margin-top:56px;font-size:46px;font-weight:700;line-height:1.5">오픈플레이 하는 곳, 패들 무료로<br>빌려주는 곳만 골라 봤어요</div>
<div class="foot" style="padding:0 76px 70px;font-size:34px"><span>전국 ''' + str(TOTAL) + '''곳 지도</span><span style="color:#d7f23a">playpickleballkorea.com</span></div>
</div>''')

# 3. 총정리 썸네일: 시간당 1만원
IMAGES['thumb_10k'] = (1080, 1080, '''
<div class="c" style="width:1080px;height:1080px;background:#111;padding:86px 76px;color:#fff">
''' + ball(380, 760, -90) + '''
<span class="pill" style="background:#ff3b30;color:#fff;font-size:38px;padding:12px 30px">서울 실내 코트</span>
<div class="d" style="font-size:118px;line-height:1.1;margin-top:60px">피클볼 코트가</div>
<div class="d" style="font-size:230px;line-height:1.05;color:#ffe14d">시간당<br>1만원?</div>
<div style="margin-top:34px;font-size:52px;font-weight:900">6명이 나누면 <span style="color:#ffe14d">1인 약 1,700원</span></div>
<div class="foot" style="padding:0 76px 66px;font-size:26px;font-weight:500;color:#aaa"><span>세컨드랠리 용산점 심야(24~06시) 기준, ''' + DATE + '''. 인원 제한은 예약 때 확인</span></div>
</div>''')

# 4. 본문 카드: 무료 코트 5곳 (1080x1350)
FREE = [
    ('고양 행주 피클볼장', '실외 9면', '매일 07~22시 자유 이용, 조명 있음'),
    ('강동구 피클볼 전용구장', '실외 7면', '평일 현장 오픈플레이, 주말은 클럽 초대. 야간 조명'),
    ('과천 문원꿈나라체육소공원', '실외 3면', '2027년 6월 30일까지 무료, 그 뒤 유료 예정'),
    ('파주 금이동네공원 전용구장', '실외 4면', '매일 07~22시 예약 없이 자유 이용 (우천, 폭염 시 제한)'),
    ('파주 산내 실내체육관', '실내 1면', '월, 목, 토 2시간 타임제. 파주시청 예약, 패들 지참'),
]
rows = ''.join('''<div style="background:#fff;border-radius:26px;padding:22px 36px;margin-bottom:18px;display:flex;gap:28px;align-items:center">
<div class="d" style="font-size:76px;color:#03a14a;width:70px;text-align:center">%d</div>
<div><div style="font-size:44px;font-weight:900;color:#111">%s <span style="font-size:30px;color:#fff;background:%s;border-radius:10px;padding:2px 14px;vertical-align:6px">%s</span></div>
<div style="font-size:31px;font-weight:500;color:#444;margin-top:6px;line-height:1.4">%s</div></div></div>''' % (
    i, n, '#0a5fa8' if c.startswith('실외') else '#03a14a', c, t) for i, (n, c, t) in enumerate(FREE, 1))
IMAGES['card_free'] = (1080, 1350, '''
<div class="c" style="width:1080px;height:1350px;background:#e9f7ee;padding:76px 64px">
<div class="d" style="font-size:96px;line-height:1.15;color:#111">돈 안 내고 치는<br><span style="color:#03a14a">피클볼장 5곳</span></div>
<div style="margin-top:34px">''' + rows + '''</div>
<div style="font-size:25px;color:#555;line-height:1.5;margin-top:10px">성남시청공원(실외 4면, 무료)은 겨울엔 스케이트장으로 바뀌어요.<br>
강동구 무료는 제3자 자료 기준(공식 요금표 확인 안 됨), 고양 행주는 유료화 조례 유예 중.<br>''' + DATE + ''' 기준 | playpickleballkorea.com</div>
</div>''')

# 5. 본문 카드: 상황별 고르기 (1080x1350)
PICK = [
    ('🙋', '혼자 가요', '오픈플레이 하는 곳', '스포모티브, 피클존, 모어랠리 홍대, 피클히어, 316 피클볼'),
    ('👥', '6명 이상 모였어요', '코트 대관', '세컨드랠리, 해피클, 휠라, 루트 하남 (인원 제한은 예약 때 확인)'),
    ('💸', '돈 안 쓰고 싶어요', '무료 코트', '강동 전용구장, 고양 행주, 과천, 파주 금이, 파주 산내'),
    ('🏓', '패들이 없어요', '무료 대여', '휠라, 피클박스, 세컨드랠리, 공터, 모어랠리(12월까지)'),
    ('❄️', '겨울이에요', '실내 코트로', '광나루는 11월부터 07~18시, 조명 없음'),
]
prow = ''.join('''<div style="border-bottom:3px solid #222;padding:20px 0;display:flex;gap:26px;align-items:flex-start">
<div style="font-size:64px;line-height:1">%s</div><div><div style="font-size:44px;font-weight:900">%s <span style="color:#ffe14d">→ %s</span></div>
<div style="font-size:31px;font-weight:500;color:#cfcfcf;margin-top:6px;line-height:1.4">%s</div></div></div>''' % r for r in PICK)
IMAGES['card_pick'] = (1080, 1350, '''
<div class="c" style="width:1080px;height:1350px;background:#111;color:#fff;padding:76px 70px">
<span class="pill" style="background:#ffe14d;color:#111;font-size:34px;padding:10px 28px">30초 요약</span>
<div class="d" style="font-size:88px;line-height:1.12;margin-top:24px">나한테 맞는<br>피클볼장 고르기</div>
<div style="margin-top:30px">''' + prow + '''</div>
<div class="foot" style="padding:0 70px 60px;font-size:30px"><span style="color:#aaa">지도에서 필터로 바로 찾기</span><span style="color:#ffe14d">playpickleballkorea.com</span></div>
</div>''')

# 6. 후기 썸네일: 별점 1개 (이름은 가림)
STARS = [5, 5, 4, 4, 1]
srow = ''.join('''<div style="display:flex;justify-content:space-between;align-items:center;background:%s;border-radius:20px;padding:10px 30px;margin-bottom:12px">
<span style="font-size:44px;font-weight:900;filter:blur(13px);color:#111">%s</span><span style="font-size:50px;letter-spacing:4px;color:#ffb800">%s<span style="color:#d5d5d5">%s</span></span></div>''' % (
    '#fff' if n > 1 else '#ffe3e1', 'OOOOO 피클볼', '★' * n, '★' * (5 - n)) for n in STARS)
IMAGES['thumb_review'] = (1080, 1080, '''
<div class="c" style="width:1080px;height:1080px;background:#ffe14d;padding:70px 76px">
<span class="pill" style="background:#111;color:#ffe14d;font-size:36px;padding:10px 28px">내돈내산 5곳</span>
<div class="d" style="font-size:112px;line-height:1.1;color:#111;margin-top:26px">별점 <span style="color:#ff3b30">1개</span> 준 곳<br>솔직히 말할게요</div>
<div style="margin-top:30px">''' + srow + '''</div>
<div style="position:absolute;right:50px;top:150px;transform:rotate(12deg);border:8px solid #ff3b30;color:#ff3b30;border-radius:20px;padding:6px 20px;font-size:46px;font-weight:900;background:rgba(255,255,255,.6)">솔직 후기</div>
</div>''')

for name, (w, h, body) in IMAGES.items():
    assert '·' not in body
    html = '<!DOCTYPE html><html><head><meta charset="utf-8"><style>%s</style></head><body style="width:%dpx;height:%dpx">%s</body></html>' % (BASE_CSS, w, h, body)
    open(os.path.join(TMP, name + '.html'), 'w', encoding='utf-8').write(html)

js = '''const {chromium}=require('playwright');const L=%s;(async()=>{const b=await chromium.launch();
for(const [n,w,h] of L){const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://%s/'+n+'.html');
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);await p.screenshot({path:'%s/'+n+'.png'});await p.close()}
await b.close()})();''' % (json.dumps([[n, w, h] for n, (w, h, _) in IMAGES.items()]), TMP, OUT)
open(os.path.join(TMP, 'shot.js'), 'w').write(js)
subprocess.run(['node', os.path.join(TMP, 'shot.js')], check=True)
print('ok', list(IMAGES))
