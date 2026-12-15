# 인계 메모 (2026-12-10 기준)

claude.ai 채팅에서 하던 사이트 작업을 Claude Code로 넘기면서 남기는 메모. 작업 규칙은 CLAUDE.md를 따른다.

## 현재 상태
- 사이트: https://playpickleballkorea.com/ (GitHub Pages, main 브랜치 루트에서 배포). 도메인은 2026-12-09 Cloudflare에서 구입. Cloudflare DNS에 GitHub Pages A 레코드 4개와 www CNAME(dwsy2359-byte.github.io), GitHub 소유 확인 TXT 레코드가 있고 모두 DNS only(회색 구름)여야 한다. 루트의 CNAME 파일은 지우지 말 것
- 데이터: 146곳 (유료 코트 26, 공공 코트 10, 동호회 110). 영어 지도 99곳 (2026-12-11 data.json과 빌드 결과로 확인). 코트 상세 페이지 수와 전체 페이지 수는 빌드 출력과 sitemap.xml에서 확인할 것 (예전 값 60곳, 80페이지는 오래됨)
- 영어 가이드: en/guide/visitors.html, en/guide/seoul.html, en/guide/outside-seoul.html
- 사이트 배포: .nojekyll 없이 GitHub Pages 기본 Jekyll로 올린다 (2026-12-09부터). 밑줄로 시작하는 폴더(_build, _drafts)와 _config.yml의 exclude(CLAUDE.md, HANDOFF.md)는 사이트에 안 올라간다. 생성 HTML에 front matter를 넣지 말 것 (넣으면 Jekyll이 내용을 바꾼다). 새 내부 파일을 루트에 두면 _config.yml exclude에 추가할 것
- SEO: canonical, hreflang, sitemap.xml, robots.txt, JSON-LD (SportsActivityLocation) 들어가 있음
- 대회별 페이지 (2026-12-11 추가): SCHED의 tournament마다 events/{id}.html, en/events/{id}.html (build.py event_page). 구글 행사 표시는 행사 하나당 주소 하나인 페이지만 대상이라 만들었다. 각 페이지에 Event 구조화 데이터(이름, 시작/종료 한국 시간 +09:00, 장소 이름과 주소, 주최, 신청 링크 offers.url, 접수 시작 validFrom). 장소는 place가 있으면 data.json 이름과 주소, 없으면 where_ko의 "장소 (주소)"와 where_en의 "장소, 주소" 앞부분. 가격은 참가비 문구가 제각각이라 넣지 않았다. 끝난 대회는 SCHED에서 빠지면서 페이지도 지워진다 (그 주소는 404). 일정 페이지 목록의 대회 이름이 이 페이지로 연결된다. class(원데이 클래스)는 만들지 않는다. 구글에 행사로 뜨는지는 서치콘솔의 리치 결과(이벤트) 보고서와 실제 검색으로 확인 필요
- 검색 결과 모양 (2026-12-11 추가): 한국어 첫 페이지(index.html)에만 WebSite 구조화 데이터(name pickle_lab, alternateName Play Pickleball Korea, playpickleballkorea.com; build.py website_ld). 구글은 도메인당 사이트 이름 하나만 쓴다. 아이콘은 48px과 192px 두 개를 head에 연결하고, 루트 favicon.ico(16/32/48, _build/tools/make_icons.py가 _build/icons에 그림, 빌드가 루트로 복사)를 둔다. 지도 페이지의 목록, 날짜 띠, 대회 상자, 검색/칩, 지도 영역에는 data-nosnippet을 붙였다 (구글이 메모 문구 'Pickleball in Korea 기준' 같은 카드 글자를 검색 설명으로 잘라 쓰던 문제). data-nosnippet은 span/div/section에만 되고 JS로 붙이거나 떼면 안 된다. 영어 지도 제목은 'Where to play pickleball in Korea: ...'. 구글 반영 여부는 서치콘솔과 실제 검색으로 확인 필요
- 네이버 서치어드바이저: 소유확인 메타 태그(build.py NAVER_VERIFY, head_common)가 모든 페이지 head에 있음 (2026-12-11). 소유확인 버튼과 사이트맵 제출은 주인이 서치어드바이저에서 해야 함
- 구글 서치콘솔: 소유권 확인 메타 태그가 모든 페이지 head에 들어가 있음 (build.py의 shell 함수와 template.html). 서치콘솔 화면에서 소유권 확인을 마쳤는지는 확인 필요
- 방문자 집계: GoatCounter (사이트 코드 picklelab, 대시보드 picklelab.goatcounter.com). 스크립트는 build.py의 shell 함수와 template.html 두 곳에 있다. 새 페이지를 다른 방식으로 만들면 이 스크립트도 넣을 것. 집계가 실제로 되는지는 주인이 대시보드에서 확인 필요
- 방문 분석: Google 애널리틱스 4 (측정 ID G-FFDBVMX7G6, 속성/스트림 이름 pickle_lab). 태그는 build.py의 GA_ID와 ga_tag()가 head_common으로 모든 페이지 head에 넣는다 (지도 페이지 포함). GA_ID를 비우고 빌드하면 태그가 빠진다. 재방문은 GA 보고서 > 유지, 탐색 > 동질 집단 탐색 분석(포함 조건 최초 터치, 재방문 조건 모든 이벤트)에서 본다. 태그는 2026-12-11 설치. 실시간 보고서에 방문이 잡히는지는 주인이 확인 필요. 개인정보처리방침 페이지는 아직 없다.

## 이 저장소 밖에 있는 것 (Claude Code에서 못 고침)
- 네이버 블로그 글, 인스타 카드뉴스, claude.ai 지도 아티팩트. 이것들은 claude.ai 채팅에서 관리한다.
- data.json을 바꾸면 블로그 표와 카드뉴스는 자동으로 안 바뀐다. 바뀐 내용을 작업 끝에 주인에게 알려 줄 것.
- 네이버 블로그 원고와 사진은 `_drafts/`에서 만든다 (2026-12-09부터, 12월 11일 기준으로 갱신). `python3 _drafts/make_blog.py`는 data.json으로 붙여넣기용 원고(blog_2026-12-11.html: 총정리 글 1, 후기 글 2, 블로그 구성 안내)를, `python3 _drafts/make_images.py`는 썸네일과 본문 카드(_drafts/img)를 만든다. 사이트 빌드와 무관하고 사이트에는 안 올라간다.
- 블로그, 사진, 가이드에서 코트 대관 추천은 "6명 이상 모이면 대관"으로 쓰고 1인 요금도 6명으로 나눈다 (주인 기준). 최대 4명인 곳(피클박스)은 대관 추천에서 뺀다.

## 재방문 기능 (2026-12-10 추가)
- 제보 수단: 카카오톡 오픈채팅 https://open.kakao.com/o/sFnSYM0i 과 인스타그램 DM. 모든 페이지 하단, 지도 위 안내 상자, 코트 페이지 '정보가 바뀌었나요?' 상자, contact.html (KO/EN)에 있다. 주소는 build.py 위쪽 KAKAO_URL, IG_URL.
- 이메일 pickle_lab@naver.com 은 제보용으로 쓰지 않는다 (주인 요청, 2026-12-10). contact.html의 제휴 문의와 이용 안내의 데이터 이용 문의에만 남아 있다.
- data.json 새 필드: checked (마지막 확인일, 모든 장소 필수, 처음 값은 src에 적힌 가장 늦은 날짜), added (사이트 공개 2026-12-08 이후 추가된 곳만, git 이력 기준). 장소 정보를 고치면 checked를 그 날짜로 바꾸고 _build/changes.json에 한 줄 (date, ids, ko, en) 추가할 것. 새 장소는 added를 넣는다. 빌드가 형식을 확인한다.
- 새 소식 페이지 (updates.html, en/updates.html): 최근 추가된 곳(added), 바뀐 정보(changes.json), 확인한 지 오래된 코트 8곳, 제보 안내. 지도 위 '이번 주 새로 추가된 곳'은 방문자 브라우저 날짜 기준 7일 안 added, 없으면 최근 추가 8곳. 카드의 '새로 추가' 태그는 14일.
- 대회 일정: _build/events.json (2026-12-10에 11건 입력: 대회 10, 강습 1). 비어 있으면 일정 페이지와 캘린더 파일을 만들지 않는다. 있으면 schedule.html, en/schedule.html, schedule.ics, en/schedule.ics가 생기고 메뉴에 '대회 일정'이 붙는다. 지도에서 '대회' 칩은 tournament만 센다. class(원데이 클래스)는 레슨으로 보고 청록 별로 찍으며 '레슨/원데이 클래스' 칩에만 들어간다 (소유자 지시 2026-12-10: 대회와 강습을 합치지 말 것). 일정 페이지(schedule.html, 월간 달력, 목록)와 .ics 구독 파일에도 class는 넣지 않는다. build.py의 SCHED(EVENTS에서 class를 뺀 목록)만 쓴다 (2026-12-10 소유자 재지시: 달력에 노원 원데이 클래스가 들어가 있었음). 빌드한 날(한국 날짜)을 기준으로 이미 끝난 일정은 빠지고, 그날부터 1년(365일) 안에 시작하는 일정만 들어간다. 다음 빌드 전에 끝나는 일정은 브라우저에서 숨긴다.
  - 지도: 일정이 '대회' 종류(보라색 별 핀)로 함께 표시된다. '대회' 칩만 고르면 날짜순으로 정렬되고, index.html#events (영어 en/#events) 주소로 들어오면 대회만 보인다. 일정 페이지에서 '지도에서 대회만 보기'로 연결된다.
  - 일정 페이지 맨 위에 구글 캘린더 모양의 월간 달력이 있다 (2026-12-10 소유자 요청). 한 달씩 넘겨 보고, 일정 칸을 누르면 아래 목록의 상세 내용이 팝업으로 뜬다. 빌드 날짜의 달부터 마지막 일정이 끝나는 달까지 만든다. 일정의 확인 날짜는 일정 페이지와 지도 대회 카드에 보이지 않는다 (소유자 요청, events.json의 checked는 그대로 필수). 지도 카드(코트, 클럽)에서도 '확인 날짜 | 틀린 정보 제보' 줄을 뺐다 (2026-12-10 소유자 요청, PC와 클럽 카드에 남아 있었음). 코트 페이지의 마지막 확인일은 그대로 보인다.
  - 접수 상태(접수 전, 접수 중, 접수 마감)는 reg_start/reg_end와 방문자 시각(한국 시간)으로 지도 카드와 일정 페이지에서 계산한다.
  - 형식: {"id", "type"(tournament/openplay/class/recruit), "place"(data.json id 또는 ""), "ko", "en", "start"/"end"("2027-01-05T19:00" 한국 시간, 또는 하루 종일이면 "2027-01-22"), "rrule"(선택), "where_ko"/"where_en"(place 없을 때), "host", "fee_ko"/"fee_en", "reg_start"/"reg_end"("2026-12-10T15:00" 한국 시간), "reg_ko"/"reg_en"(접수 방법), "note_ko"/"note_en", "short_ko"/"short_en"(선택, 달력 칸에 보이는 짧은 이름, 없으면 전체 이름), "src", "url", "checked"}. place가 없으면 "lat", "lng", "region", "geo_src"(좌표 출처), "approx"(대략 위치면 true)도 넣는다. src, url, checked, reg_start, reg_end 필수 (빌드가 확인).
  - 좌표: 카메라파이 페이지의 latitude/longitude, 없으면 OpenStreetMap Nominatim. 안산 PnR TOUR Winter Open은 거리 수준 대략 위치(approx). 부산 협회장기는 주최 측 주소(체육공원로 339번길 324)와 OSM의 스포원파크(체육공원로399번길)가 달라 주최 측 표기를 그대로 두고 핀은 OSM 스포원파크에 찍었다.
  - 출처는 주최 측 페이지만 쓴다: 카메라파이 스튜디오 대회 페이지(studio.camerafi.com, 페이지 안 __NEXT_DATA__에 일시, 장소, 접수 마감이 있다), PnR TOUR(pnr-tour.com, 픽앤런 접수), 협회 페이지. 토픽(totalpickleball.kr), pickleball.fashion 은 대회를 찾는 목록으로만 쓰고 값은 주최 측 페이지에서 확인한다 (두 목록은 날짜가 서로 다른 경우가 있었다).
  - 넣지 않은 것 (2026-12-10): 가평군피클볼협회 교류전 12-19 (협회 소속 회원만), 피클볼 히어로즈 토너먼트 12-12 (접수 마감, 제복 근무자만), PnR CUP 2월 이후 일정 (장소 미정), 2027 강원 에듀 피클볼 페스티벌 1-30 (주최 측 페이지를 못 찾음).
  - 클라우드 환경 pickle_korea 네트워크에 2026-12-10 추가한 곳: totalpickleball.kr, pickleball.fashion, pnr-tour.com, www.pickleballkoreafederation.org, studio.camerafi.com, busan-pickleball.netlify.app, picknrun.co.kr, nominatim.openstreetmap.org.
- 즐겨찾기: 지도 카드의 별과 코트 페이지의 '자주 가는 곳에 저장'. 브라우저 localStorage(pl_fav)에만 저장된다.
- 홈 화면 앱(PWA): manifest.webmanifest, en/manifest.webmanifest, sw.js (페이지는 네트워크 먼저, 오프라인이면 저장본), 아이콘은 _build/icons (_build/tools/make_icons.py로 그림). 하단의 '홈 화면에 추가' 버튼은 안드로이드 크롬에서만, 아이폰은 안내 문장이 나온다. 공통 스크립트는 _build/site.js.
- 지역 페이지 (한국어만): region/seoul.html, gyeonggi.html, incheon.html (구, 시별 코트와 동호회). 코트 페이지의 '가까운 코트'는 직선거리 가까운 6곳.
- 정보 보호: 모든 페이지 하단 저작권 문구와 contact.html#rights 이용 안내, robots.txt에서 AI 학습 수집기(GPTBot, ClaudeBot, CCBot, Google-Extended 등, build.py의 AI_TRAIN) 차단, 80자 넘게 복사하면 출처 주소가 붙는다. 검색 엔진과 AI 검색 도구는 막지 않았다. robots.txt는 지키지 않는 수집기에는 효과가 없다.

## 남은 작업
- 광고 가격 정하기 (보류). 2026-12-10 소유자 요청으로 연락처 페이지 '제휴와 광고'를 '제휴 문의'(contact.html#partner) 한 줄로 줄였다: 대회, 코트, 레슨, 용품 관련 제휴 문의를 이메일, 카카오톡 오픈채팅, 인스타그램 DM으로 받는다는 내용만 있음. 예전 전체 문구(광고가 바꾸지 않는 것, 광고 자리, 받지 않는 광고)는 이 변경 직전 커밋의 _build/build.py contact 함수에 있다. 광고를 다시 받기로 하면 거기서 되살린다. 판단에 쓸 숫자: GoatCounter(picklelab.goatcounter.com)의 최근 30일 방문자와 페이지뷰, 페이지별 조회수, 유입 경로. 바닥글 '누적 방문자'는 GoatCounter TOTAL 값이고 방문자인지 페이지뷰인지 미확인. 광고 칸은 아직 어느 페이지에도 없다. 모든 페이지 HTML에 '<!-- AD SLOT: 광고 단위 코드를 여기에 -->' 주석이 있다 (build.py shell, 화면에는 안 보임).
- 상단 메뉴: 한국어 '제보/제휴', 영어 'Contact'. 제휴 문의만 이메일을 받고, 코트 제보는 카카오톡과 인스타그램만.
- 매주: events.json에 새 대회 추가 (위 출처 순서대로 확인). 빌드만 다시 돌려도 끝난 대회는 빠진다.
0. 2027년 3월 말: 오크밸리 피클볼 파크 재개장(2027-03-26 예정) 뒤 요금과 운영을 다시 확인하고 추가 여부 판단. 성남시청공원 코트는 겨울에 스케이트장으로 바뀌니 봄에 운영 재확인.
1. 2027년 1월 초: 플랩 모어랠리 홍대 패들 무료 대여는 2026년 12월까지. 주인에게 1월 이후 요금을 받아서 data.json과 en_data.py 수정.
2. 영어 가이드 추가 후보: 외국인 검색어 기준 (예: Gangnam, Jamsil 단독 페이지). 데이터에 있는 사실만 쓸 것.
3. 도메인 연결 마무리: SITE_URL은 새 도메인으로 바꿈. 남은 것: 저장소 Settings > Pages의 Enforce HTTPS 체크(인증서 발급 뒤), 옛 github.io 주소가 새 도메인으로 넘어가는지 확인, 서치콘솔에 새 도메인 등록과 사이트맵 제출, GoatCounter 사이트 설정의 도메인 확인 (모두 확인 필요).
4. 애드센스 신청 전 준비 (2026-12-12): 개인정보처리방침(privacy.html, en/privacy.html), 소개(about.html, en/about.html), 영어 강남/서초 가이드(en/guide/gangnam.html)를 build.py에 추가했고, 모든 페이지 바닥글 rights 줄에 두 페이지 링크가 있다. 소유자 결정 (2026-12-12): 소개 페이지에는 운영자를 브랜드 이름(pickle_lab)만 적는다. 제보와 문의 메시지는 처리 뒤 최대 1년까지 보관할 수 있다고 적었다 (2026-12-12 소유자 변경, 처음에는 바로 삭제였음). 애드센스 광고 쿠키 안내는 '넣을 예정' 형태로 미리 넣었다. 영어 지역 가이드는 강남/서초만 (잠실/송파는 코트 2곳뿐이라 보류, 코트가 늘면 추가). 개인정보처리방침 내용(쓰는 도구, 저장 항목)을 바꾸면 build.py의 PRIVACY_DATE도 바꾼다. 2026-12-12: 애드센스 소유권 확인용 head 코드(ca-pub-2866912670360412)를 build.py shell과 template.html head에 넣었고, build.py가 ads.txt를 만든다. 남은 것: 애드센스 화면에서 확인과 검토 요청 (소유자가 직접).
5. 애드센스 승인 뒤: head 코드는 이미 있음 (2026-12-12). 광고 단위 코드는 아래 광고 자리에 넣는다. 광고 자리 (2026-12-11 소유자 결정, 지금은 '미래의 광고주님을 기다려요' 자체 안내 칸): 지도 목록 5번째 카드 다음(800px 이하와 801~1000px), 모바일은 15번째 다음에도 하나 더(장소가 16곳 넘을 때만, template.html render의 adCard), PC는 왼쪽 필터 칸 아래(.pslot), 코트 페이지는 '참여 방법'과 '찾아오는 길' 사이(build.py court_body의 a.hbox, 'AD SLOT (코트 페이지)' 주석, 모든 폭). 하단 탭, 필터 버튼과 시트, 코트 페이지 아래 고정 버튼 줄 근처에는 광고를 두지 않는다 (잘못 누르기 쉬움). 지도 페이지(index.html, en/index.html)는 _build/template.html의 head 주석과 AD SLOT 주석 자리에 따로 넣는다. 쿠팡 파트너스: guide/paddle.html의 숨긴 section(aff)에 링크 넣고 hidden 제거. 대가성 문구는 이미 있음. 광고 칸 클래스 이름(pslot, pwrap, pcard, hbox)에 ad로 시작하는 이름을 쓰지 않는다: 2026-12-11 광고 차단기(EasyList)가 .adslot, .adwrap, .adcard를 숨겨 PC 왼쪽 칸과 목록 안 안내 칸이 사라졌었다.

## 오픈플레이 모집판 1단계 (2026-12-15, PR 대기)
- 설계서: claude.ai Claude Doc "오픈플레이 모집판 설계서". 지시서(12월 15일 소유자 기준)가 설계서보다 우선.
- 설정은 _build/openplay.json 한 곳: supabase_url, publishable_key(지금은 빈 자리표시자), courts(모집판 코트). 비어 있으면 신청 화면은 "지금 신청을 받을 수 없어요"와 참여 방법만 보여 준다. secret 키는 넣지 않는다 (빌드가 막음).
- 예시 화면 (2026-12-15 소유자 요청, 코트 주인에게 보여 드리기용): openplay/picklezone.html, openplay/p316.html (영어판도). openplay.json의 sample 값으로 브라우저 안에서만 신청/취소를 흉내 내고 Supabase에 연결하지 않으며 아무것도 저장하지 않는다. 피클존 칸은 오픈채팅 12/5~6 공지(토/일 18~20 초중급, 20~22 중상급, 정원 7, 2만원), 316 칸은 12/12~14 카톡 투표(정원 12와 참가비는 확인 필요라 예시 값). 인원 수는 예시. 허락을 받으면 sample을 지우고 Supabase에 코트를 등록한다.
- 대기 중인 신청은 시작 3시간 안에 취소해도 무료 (2026-12-15 소유자 결정). 늦은 취소는 확정된 신청만.
- 지금은 예시 코트(optest, demo: true)만 실제 모집판(Supabase) 대상. demo: true면 신청/관리 화면 위에 "예시 화면" 표시. 피클존, 316 피클볼(p316)은 회장님 허락 뒤 소유자가 말할 때 courts에 넣는다 (box: true면 코트 페이지와 guide/solo.html에 '이번 주 오픈플레이' 칸).
- 데이터베이스: supabase/schema.sql (소유자가 SQL Editor에서 실행, 파일 끝 주석이 SY 키 만들기). 브라우저는 함수로만 쓰고, op_signups, op_admins, op_audit, op_site_keys, op_court_pay는 anon 정책 없음.
- 화면: openplay/<id>.html, en/openplay/<id>.html (신청, noindex, robots Disallow, sitemap 제외), openplay/admin.html#관리키 (코트 관리, 한국어), openplay/site-admin.html#SY키 (SY 전용). 관리 화면에는 GA4, 광고, 외부 글꼴 없음.
- 스크립트: _build/op.js(신청), _build/op-admin.js(관리 두 곳), site.js의 data-op-box 부분(코트 페이지 칸). .github/workflows/openplay-ping.yml이 매일 04:17(한국 시간) op_ping 호출.
- 실제 Supabase로는 아직 시험 못 함 (로컬 Postgres 16 + PostgREST로만 시험). 키를 받은 뒤 확인할 것: publishable 키를 apikey 헤더만으로 보내는 방식, pgcrypto가 extensions 스키마에 있는지, 기본 권한, view 경고.

## 지도 페이지 구조 (2026-12-09 새 디자인)
- 2026-12-11 화면 개편 (소유자 요청: 플랩 피클볼 앱처럼, 모바일은 대회를 줄이고 오픈플레이 중심으로):
  - 날짜 띠(#dates): '전체' + 오늘부터 31일 (한국 날짜, 2026-12-14 소유자 요청으로 14일에서 늘림). 날짜를 고르면 장소는 그 요일(days)로, 대회는 시작일~종료일로 거른다 (st.date, onDate). 칸 아래 숫자는 다른 필터를 적용한 장소 수, 보라 점은 그날 대회. 예전 '요일' 선택 상자는 없앴다.
  - 날짜를 골랐을 때 days가 없는 곳은 목록 맨 아래 접힌 상자(#nodays) '운영 요일을 확인하지 못한 곳 N곳'에 모은다 (지도 핀에는 안 나옴).
  - 대회 상자(#evbox): 날짜가 없으면 다가오는 대회, 있으면 그날 대회. 접수 중/접수 전이 접수 마감보다 먼저. 1001px 이상은 카드 줄, 801~1000px은 3줄, 모바일(800px 이하)은 1줄. 'N개 모두 보기'는 필터를 초기화하고 '대회'만 보여 준다.
  - 모바일 목록에는 대회 카드를 넣지 않는다 ('대회' 칩이나 #events로 들어오면 나온다). 모바일 목록 순서: 오픈플레이 되는 피클볼장, 나머지 피클볼장, 공공 코트, 동호회 (가까운 순을 켜면 거리순). PC 목록은 전과 같다.
  - 칩 순서 (2026-12-11 소유자 결정): 지역, 오픈플레이(연두), 게스트 가능, 무료 패들, 레슨, 종류, 실내/실외, 자주 가는 곳. 모바일 칩 줄은 지역, 오픈플레이, 게스트 가능, 무료 패들, 클럽, 대회만 보이고 (2026-12-11 '동호회'를 화면 문구 전체에서 '클럽'으로 바꿈, 고유 이름 '법원동호회'만 그대로) (레슨, 피클볼장, 공공 코트, 실내/실외는 필터 시트에서, 켜면 칩 줄에도 보임), '자주 가는 곳'은 하단 탭의 '저장'으로 쓴다. 방문자를 입문자, 대회 보는 사람, 다른 클럽 게스트로 가려는 경험자, 오픈플레이 찾는 사람으로 보고 정했다. 입문자는 따로 칩을 두지 않고 '게스트 가능'으로 간다 (클럽 간부진이 알려 주는 문화라는 소유자 판단).
  - 모바일 하단 탭(build.py map_page의 tabbar): 목록, 지도, 대회 일정(SCHED가 있을 때만), 저장. 예전 목록/지도 버튼(.vtabs)은 화면에서 숨겼고 코드는 남아 있다.
  - 모바일 2차 개편 (2026-12-11 소유자 승인, 시안 1번과 4번. 800px 이하만, 801px 이상은 그대로):
    - 지도 페이지 상단 메뉴 줄은 '메뉴' 버튼(.mnav, build.py map_page의 mbtn) 뒤로 접는다. 누르면 .bar.open으로 펼쳐진다. 다른 페이지 메뉴는 그대로.
    - 순서: 제목과 안내(작게) > 검색 + 필터 버튼(#fbtn, 켠 필터 수 배지) > 칩 > 날짜 띠 > 대회 한 줄 > 목록. '이번 주 새로 추가된 곳' 띠는 모바일에서 숨김 (카드의 '새로 추가' 태그와 새 소식 페이지로 대신).
    - 칩 줄에는 지역, 오픈플레이, 레슨, 무료 패들, 게스트 가능만 보이고, 종류와 실내/실외 칩은 켜졌을 때만 보인다.
    - 필터 시트(#fsheet): 지역(전체, 수도권, 지역별), 참여 방법, 종류, 실내/실외. 누르는 즉시 목록에 반영되고, 맨 아래 버튼에 결과 수('N개 보기', TX fShow). 새 문구 TX filters, fShow, map_page menu.
    - 목록 카드는 PC와 같은 짧은 카드(ccard)를 쓴다: 이름, 종류 | 지역 | 실내외, 첫 요금 줄, 태그 3개. 카드를 누르면 전처럼 지도 팝업으로 간다. 영어 카드의 한국어 주소 복사 버튼은 짧은 카드에 없다 (지도 팝업에는 한국어 표기가 있음).
    - 카드를 누르면 지도 팝업으로 간다는 위 설명은 아래 3차 개편으로 바뀌었다.
  - 모바일 3차 개편 (2026-12-11 소유자 요청, 시안 2번과 3번. 800px 이하만):
    - 상세 시트(#dsheet): 목록 카드나 지도 아래 카드를 누르면 열린다. 종류와 태그, 이름, 주소, (영어) 한국어 표기와 복사, 요금, 운영/모임 요일(오늘은 노란 테두리, days 없으면 '요일 확인 필요'), 패들, 운영, 참여, 주차, 같은 곳 동호회(누르면 그 동호회 시트), ★ 저장, '지도에서 보기'(목록에서 열었을 때만), 자세히 보기(코트 페이지), 네이버/구글 지도. 대회 카드는 일시, 장소, 접수, 주최와 신청 링크. 목록 스크롤 위치는 그대로다.
    - 시트(필터, 상세)는 열 때 history.pushState를 해서 휴대폰 뒤로 가기로 닫힌다 (template.html의 MOD, mOpen, mClose). Esc와 바깥 누르기로도 닫힌다.
    - 지도 탭: 위 메뉴 줄을 숨기고 검색, 필터, 칩이 지도 위에 뜬다. 범례 상자는 모바일에서 숨김 (카드에 종류가 적혀 있음). 지도 출처 표기는 오른쪽 위로 옮겼다 (OSM 표기 유지 필수).
    - 지도 아래 카드 줄(#mcar): 검색창 아래부터 카드 줄 위까지 보이는 곳 중 필터에 맞는 곳을 지도 가운데에서 가까운 순으로 최대 40개. 옆으로 넘기면 그 핀이 커지고, 핀을 누르면 그 카드로 간다 (모바일 지도 탭에서는 핀 팝업 대신). 같은 구장에 묶인 동호회(g)는 카드 줄에 따로 안 나오고 구장 상세 시트에 나온다.
    - 핀 팝업을 막으려고 Leaflet 1.9의 내부 함수 m._openPopup 클릭 연결을 끊었다. Leaflet 버전을 올리면 이 부분을 확인할 것. 801px 이상은 핀과 카드 모두 전처럼 팝업.
  - PC (1001px 이상, 2026-12-11 소유자 지적: 시안 F와 달랐음): 3칸 화면. 왼쪽 필터 칸(#fside: 종류, 참여 방법, 실내/실외, 지역, 정렬, 필터 초기화), 가운데 검색, 다가오는 대회 카드 줄(최대 8개), 날짜 띠, 2~3열 짧은 카드(ccard: 색 띠, 이름의 괄호 앞부분, 지역 구, 첫 요금 줄, 태그 3개), 오른쪽 지도. 대회 카드는 '대회' 칩을 눌렀을 때만 목록에 나온다. 카드를 누르면 지도 팝업에 자세히 보기, 지도 링크, 동호회 참여 방법이 나온다. 801~1000px은 예전 2칸 화면(목록 + 지도) 그대로.
  - 첫 설명 문단과 제보 안내는 모든 폭에서 '이 지도 안내와 제보 방법'(#about)으로 접힌다. '이번 주 새로 추가된 곳'은 모든 폭에서 한 줄 가로 스크롤 (801~1000px에서 8줄로 늘어나 목록을 밀어내던 문제, 2026-12-11).
  - 확인한 화면: 크롬 기준 아이폰 13, 픽셀 7, 갤럭시 S9+ 크기, 800, 801, 820, 900, 1000, 1280, 1440px, 다크 모드. 실제 사파리(WebKit)는 클라우드 환경에 없어 확인 못 함.
  - 카드 왼쪽에 종류 색 띠. 새 문구는 TX의 guest, anyDate, unit, dateL, evUp, evOn, evMore, evMoreS, noDays, noDaysP, countDay.
- _build/template.html 하나로 KO/EN 지도 페이지를 만든다. 정적 문구는 {{키}} 자리표시, 화면 문구는 build.py의 TX, 메모 문단은 NOTES에 있다.
- '오픈플레이' 필터는 en_data.py의 1인 요금 줄(EN[id][5])에 open play가 있고 "No open play", "open play not confirmed"가 아닌 피클볼장이다. 이 줄을 고치면 필터 결과도 바뀐다.
- 구글 지도 링크: 코트는 도로명 주소(층, 호수, 괄호 메모 제외), 동호회는 핀 좌표로 검색한다 (build.py의 gmap).
- 지하철 노선, 역 이름, 한강 (2026-12-09 추가): OpenStreetMap 데이터(ODbL, 지도 출처에 표기 필수)를 _build/tools/osm_rail.py로 줄여 _build/geo/subway.json, han.json에 넣었다. 빌드는 인터넷을 쓰지 않는다. 데이터를 새로 받으려면 osm_rail.py 맨 위 설명의 Overpass 질의로 rail.json, han.json, stations.json을 받아 한 폴더에 두고 실행한다. Overpass 서버(overpass-api.de, overpass.kumi.systems, overpass.private.coffee)는 이 저장소 클라우드 환경에서 자주 실패해서 여러 번 재시도해야 했다. 영어 이름이 없는 역(부천시청)은 한국어로 보인다.
- 2026-12-09 추가 (참고 사이트 Pickleball in Korea 노션 검토 후):
  - data.json 새 필드: days (운영/모임 요일, 출처에 요일이 적힌 곳만), lesson, guest, kphone (한국 번호 필요), unmanned (무인 운영), beginner (초보 환영 태그: 동호회 운동 안내에 초보/입문자 환영, 초보 지도, 초보 코트처럼 직접 적힌 곳만. '초보~'처럼 요일 일부만 되는 c_tts, '초보 체험 문의'만 있는 c_yuseong은 뺐다), foreign (외국인 예약 참고), surface (바닥), space (층고, 여유 공간).
  - 지도: 요일 선택(2026-12-11에 날짜 띠로 바뀜, 아래 참고), 레슨 필터, 게스트 참여/무인 운영/한국 번호 필요 태그, 위쪽 인스타 DM 안내 상자.
  - 영어 지도에 guest가 true인 동호회 11곳이 나온다. 영어 문구는 en_data.py의 CLUB_EN과 CLUB_PROG_EN.
  - foreign, surface, space의 영어는 en_data.py의 EXTRA_EN. 빌드가 키가 맞는지 확인한다. 상세 페이지에서 값이 없으면 "확인 필요"로 나온다.
  - 노션 사이트(pickleballkorea.notion.site)는 제3자 자료라서 값마다 "(Pickleball in Korea 기준/평가)"로 출처를 붙였다.
- 2026-12-09 노션에만 있던 곳 반영 (조사: 피클):
  - 추가: jfield1977, landmark, pickleball_haus, team_charles, seongnam_cityhall, gangdong_pickleball, c_gangpaddle, c_psick.
  - 연클(Yonkle)은 핀을 따로 만들지 않고 yonsei 항목에 함께 적었다. 행주IC 피클볼장은 c_goyang과 같은 곳이라 그 항목에 무료 정보만 보강했다.
  - 제외: 반얀트리 클럽 앤 스파 (투숙객/회원 전용, 2026-09-02부터 코트 이용 중단), 오크밸리 피클볼 파크 (동계 휴장 2026-11-30 ~ 2027-03-26).
  - 거의 같은 위치(약 60m 안)의 핀은 좌표는 그대로 두고 지도에서만 아이콘을 18px씩 옆으로 옮긴다 (build.py map_rows의 off, template.html의 OFF).

- 2026-12-10 모바일 (800px 이하):
  - 지도 페이지는 기본으로 목록이 먼저 뜬다. 주소 끝에 #map을 붙이면(예: https://playpickleballkorea.com/#map) 지도 화면으로 바로 열린다. 인스타 링크용.
  - 방문자가 '지도' 탭을 고르면 localStorage pl_view에 기억해서 다음 방문 때 지도로 연다. 카드를 눌러 지도로 넘어간 것은 기억하지 않는다. '목록' 탭을 누르면 pl_view=list로 바뀌고 주소의 #map도 지운다.
  - 언어 버튼(English/한국어)은 build.py topbar에서 nav 밖으로 뺐다. 모바일에서는 pickle_lab 바로 옆, PC에서는 메뉴 오른쪽 끝(이전과 같은 자리).

## 코트 상세 페이지 구조 (2026-12-11 개편)
- courts/*.html, en/courts/*.html 본문은 build.py의 court_body(lang, d)가 만든다. 스타일은 site.css의 .cp 블록, 동작은 site.js(오늘 요일 표시, data-copy 주소 복사).
- 순서: 경로 > 종류 배너(코트 그림 SVG) > 이름, 지역 > 태그 > 요금 상자 > 버튼 줄(★ 저장, 길찾기, 주 버튼) > 운영 요일(오늘은 노란 테두리) > 시설 정보 카드 > 참여 방법(#join) > 찾아오는 길(#way, 주소 복사, 네이버/구글 지도) > 운영 클럽 > 내 후기 > 가까운 코트(가로 스크롤) > 제보 > 마지막 확인일.
- 주 버튼 규칙(build.py book_link): join 안에 도메인이 '네이버 예약'보다 앞에 있으면 그 주소로 연결. open/pf.kakao.com이면 '카카오톡으로 문의', join에 '전화'가 있으면 '홈페이지 열기', 그 외는 '예약 페이지 열기'. '네이버 예약'이면 네이버 지도 링크('네이버 지도에서 예약'). 둘 다 없으면 #join('참여 방법 보기').
- 시설 카드 값이 없으면 '확인 필요'로 흐리게 보인다. 값이 길면(KO 28자, EN 48자 초과) 한 줄 전체를 쓴다(.am.wide).
- 800px 이하에서는 버튼 줄이 화면 아래에 고정되고, 푸터 아래쪽 여백을 110px 늘렸다.
- open_play()가 코트 반복문보다 뒤에 정의돼 있어서 court_body 안에서는 같은 규칙의 _op()를 쓴다. 오픈플레이 판단 규칙을 바꾸면 둘 다 고칠 것.
- 넣지 않은 것: 카카오맵 버튼(링크 형식 확인 못 함), 페이지 안 작은 지도(코트 페이지에 Leaflet을 새로 불러와야 함).

## 검색 노출 (2026-12-11 빠른 수정)
- 코트 목록(courts/, en/courts/)의 지역 제목과 개수는 data.json에서 KO_REGIONS 순서로 만든다. 새 지역 코트가 생겨도 목록에서 빠지지 않는다(이전에는 광주 2곳이 빠져 있었음).
- 홈(한/영) 지도 아래 nav.dir에 지역별 코트 상세 페이지 링크를 정적 HTML로 넣었다(지도 위 목록은 스크립트로 그려져서 검색엔진이 링크를 못 따라감). 모바일 지도 화면에서는 숨긴다.
- 영어 코트 페이지 title: 60자 안에서 "{이름}: pickleball prices, booking"(이름에 Pickleball이 있으면 "{이름}: prices, booking"), 길면 괄호를 빼고 줄인다(court_title_en). 영어 코트 title에는 pickle_lab을 넣지 않는다. 한국어는 "{이름} 요금, 패들 대여, 예약 방법 | 피클볼 지도" 그대로. (사장님 결정 2026-12-11: 이 방식 유지. 영어는 브랜드를 붙이면 36곳 중 31곳이 60자를 넘음)
- description(court_desc): 확인 필요 / Not confirmed 값은 빼고 문장 단위로 155자 안에서 끝낸다.
- 짝이 있는 모든 페이지에 hreflang x-default(한국어 페이지)를 넣는다(head_links).
- 코트 페이지 JSON-LD: SportsActivityLocation(PostalAddress, 좌표, priceRange는 확인된 요금 100자 이하일 때만, ReserveAction은 주 버튼이 예약 페이지나 네이버 예약일 때만) + BreadcrumbList(지도 > 코트 목록 > 코트).
- data.json의 선택 필드 nearest_station: {name_ko, name_en, line, line_en, exit, walk_min, verified}. verified가 true일 때만 찾아오는 길에 "가까운 역" 줄이 보이고, 없는 값은 그 부분만 빠진다. line이 숫자면 "2호선"/"Line 2"로 보인다. 사장님이 확인한 값만 넣을 것(지금은 넣은 곳 없음).
- 빌드 끝에 경고를 출력한다(빌드는 계속됨): title 60자 초과, description 155자 초과, description에 확인 필요, 코트 목록이나 홈에 링크 없는 코트 페이지. 2026-12-11 기준 32개, 모두 코트 페이지가 아닌 곳(대회 페이지, 영어 홈, 영어 가이드/목록/일정 title).
- 대회 페이지 Event JSON-LD(2026-12-12, 서치콘솔 '심각하지 않은 문제' 대응): offers는 fee_ko에서 금액 하나를 읽을 수 있을 때만 넣는다(ev_price: 첫 금액, 팀 요금이 먼저면 팀 요금, '무료'는 0, '다름'/'확인 필요'면 offers 없음). availability는 빌드 시각 기준 접수 전 PreOrder, 접수 중 InStock, 마감 SoldOut이고 validFrom/validThrough에 접수 기간을 넣는다. organizer.url은 events.json의 host_url이 있으면 그것, 없으면 대회 url. performer는 넣지 않는다. image는 사이트 아이콘 https://playpickleballkorea.com/assets/icons/icon-512.png (512x512, 2026-12-12 서치콘솔 'image 누락' 대응). 사이트에 대회 포스터나 공통 OG 이미지가 없어서 이것을 썼다. 1200px 이상 공통 OG 이미지를 만들면 바꾸는 게 좋다.
- 대회 참가비가 부수별로 다르면 events.json에 "offers": [{ko, en, price}]를 넣는다(그 그룹마다 Offer 하나, name은 ko/en, 금액은 원문에 나온 팀 입금액). 그 요금이 접수 시작보다 늦게 적용되면 "fee_from"(예: 얼리버드 뒤 일반 요금 시작 시각)이 validFrom이 된다. 출처는 "fee_src"에 적는다. 첫 사례: pnr-winter-open-2027 (대회 요강 PDF 3장 참가비 표, 2026-12-12 확인, 6개 요금 그룹).
- 홈 "다가오는 대회" 칸(2026-12-12 오너 선택 'A + 태블릿'): PC, 태블릿, 모바일 모두 같은 한 줄 띠(대회 배지, D-day, 이름, 접수 상태, 옆으로 넘김, 최대 8개, 'N개 ›' 링크), 날짜 칸 아래. 마우스 화면은 띠 양쪽에 화살표 자리. 대회는 모든 폭에서 아래 장소 목록에 넣지 않는다(대회 칩을 켰을 때만 목록에 나옴). 2026-12-12 화면 수정(PR A): PC(1001px 이상)는 띠 왼쪽에 '대회' 표시를 한 번만 두고 항목마다 배지를 빼서 기본 폭에서 2개가 보이게(항목 최소 150px). 목록 칸이 좁으면(대회 띠 폭 470px 이하, 목록 칸 약 520px 미만, 1024 화면 포함) 띠 항목의 '접수 중' 표시를 빼고 두 개를 반씩 나눠 보여 줌(2026-12-12 소유자 결정, 컨테이너 쿼리). 마우스 화면은 날짜 칸, 대회 띠, '이번 주 새로 추가된 곳' 줄의 화살표가 모두 양옆 전용 자리에 있어 항목과 겹치지 않음('새 소식' 줄은 2026-12-12 소유자 결정으로 추가, 태블릿 폭 포함).
- 대회 일정 달력(2026-12-12, 네이버 항공권식): 이번 달부터 마지막 대회 달까지 모든 달을 한 번에 보여 줌(최소 이번 달과 다음 달). 화면 900px 이상은 두 달씩 나란히(달력 폭 최대 1120px로 본문보다 넓게), 그보다 좁으면 세로로 쌓임. 이전/다음/오늘 버튼과 밀어서 넘기기는 없앰. 대회 칩을 누르면 상세 창(그대로).
- 사용 설명 팝업(2026-12-12): 지도 페이지 첫 방문 때 0.7초 뒤 한 번 뜸(5장, 문구는 build.py TX의 guide, 한/영). 닫으면 localStorage 'pl_guide'로 기억. 인트로 오른쪽 위 '?' 버튼으로 다시 열기. 검색 로봇 이름이 들어간 브라우저에서는 자동으로 안 뜸. 기존 about 안내와 '이 지도 안내와 제보 방법'은 그대로. 기능이 바뀌면 guide 문구도 같이 고칠 것.
- 카카오맵(2026-12-12, 소유자 결정: 한국어와 영어 지도 모두 카카오맵): build.py 맨 위 KAKAO_JS_KEY(JavaScript 키, 공개용이라 코드에 둬도 됨, REST/Admin 키는 절대 넣지 않음)와 KAKAO_EN. 키를 비우면 두 지도 모두 예전 지도(Leaflet, 우리 경계/지하철 데이터), KAKAO_EN = False면 영어 지도만 예전 지도. 카카오가 막히거나(등록 안 된 도메인, 스크립트 실패) 8초 안에 안 뜨면 페이지가 알아서 예전 지도로 바꿈(assets/mapbase-ko.js, mapbase-en.js를 그때 불러옴). 카카오 등록 도메인: playpickleballkorea.com, www.playpickleballkorea.com, dwsy2359-byte.github.io (도메인이 바뀌면 Kakao Developers에 추가). 카카오 지도 API는 외국어 지도를 지원하지 않아 영어 지도는 배경 글자가 한글이고, 지하철역 영어 이름(OSM 데이터)을 확대 14 이상(카카오 레벨 6 이하)에서 역 아래에 덧붙임(오른쪽 아래 OSM 출처 표시). 핀, 팝업, 범례, 확대 버튼은 우리 것(카카오 도로가 주황이라 핀에 진한 테두리). 카카오 로고는 가리면 안 됨: PC는 왼쪽 아래(범례는 그 위), 휴대폰 지도 화면은 지도가 하단 탭 위에서 끝나고 카드 줄을 로고 위로 올림. 카카오 무료 한도: 첫 앱 기준 JS SDK 하루 30만 회(2026-12 확인, 넘으면 확인 필요). template.html의 지도 코드는 map 객체(fit, view, zoom, pin 등)로만 지도를 다뤄 카카오와 예전 지도가 같은 코드로 돎.
- 레슨 페이지(2026-12-15): guide/lessons.html, en/guide/lessons.html. data.json에서 "lesson": true인 곳 전부(코트와 클럽)를 지역별로 자동 정리. 영어판은 게스트 클럽만 클럽 페이지 링크, 나머지 클럽은 이름만. 영어 메뉴에 Lessons 추가, 한국어는 메뉴 대신 코트 목록, 오픈플레이, 지도 아래 링크에서 연결.
- 영어 코트 페이지 title/description(2026-12-15, 서치콘솔 영어 검색어 기준): title은 이름, 도시, 그다음 open play / lessons / prices / booking(데이터에 있는 것만, 60자 넘으면 prices, booking, open play, 도시 순으로 뺌). description은 이름, 지역, 실내/실외, 할 수 있는 것, 그다음 요금. 한국어 페이지는 그대로.
- 후기 별점(2026-12-15): REVIEW_KO/EN의 별에 숫자(예: 4.5)를 넣으면 별 이모지와 반 개 별로 그려짐(.stars .half). 기존 이모지 문자열도 그대로 됨.
- 색(2026-12-12, 소유자 방향 '밝은 바탕에 포인트 색 하나, 절제'): 위 메뉴 줄은 흰 바탕(다크 모드는 카드 색)에 아래 가는 선, 지금 페이지 메뉴만 코트 블루. 노랑(--ball)은 로고 점과 피클볼장 핀/칩 점 테두리에만 남기고, 오픈플레이 태그, 접수 중, 주요 버튼, 포커스 테두리는 코트 블루와 옅은 파랑 틴트(--court2)로 바꿈(--acc는 글자/테두리용, 다크 모드에서 밝은 파랑). 목록 카드 위 띠와 코트 페이지 머리 띠는 종류 색을 꽉 채우지 않고 10% 틴트 + 종류 색 선. 바탕 --bg는 #f7f8fa. 되돌리려면 이 커밋만 되돌리면 됨.
- 내 위치 버튼(2026-12-12): PC는 지도 오른쪽 아래, 휴대폰 지도 화면은 검색줄 아래 오른쪽(오른쪽 아래 떠 있는 메뉴 버튼과 안 겹침). 누를 때만 위치를 물어보고, 목록이 가까운 순으로 바뀜. '필터 초기화'를 누르면 가까운 순도 풀림. 개인정보처리방침의 위치 문장과 외부 서비스(카카오맵) 문장도 같이 고쳤음: 지도 방식이나 키를 바꾸면 그 문장도 확인.
- PC 왼쪽 필터의 '종류'는 1열(아이콘 왼쪽, 개수 오른쪽). PC 목록 칸은 끌어서 400px 밑으로 못 줄임(LWMIN).
- 모바일 지도 페이지 메뉴: 위쪽 버튼 대신 오른쪽 아래에 따로 떠 있는 동그란 메뉴 버튼(.mfab, 2026-12-12 소유자 결정으로 탭에서 떠 있는 버튼으로 바꿈, 탭 막대는 4개 탭으로 그 왼쪽에 함께 가운데 정렬), 누르면 위로 펼침(지도 화면에서도). 바깥 누르기나 Esc로 닫힘. 다른 페이지 머리글 메뉴는 그대로.

## 클럽 페이지 (2026-12-11 추가)
- clubs/<id>.html: 클럽 110곳 전부(한국어). en/clubs/<id>.html: guest true인 63곳. 목록 clubs/, en/clubs/(새 URL). build.py의 "club pages" 블록(club_body, club_ld, club_desc, club_title_en, club_list).
- 항목: 이름, 지역, 활동 구장(venue가 있으면 코트 페이지 링크), 모임 요일(.week)과 안내(program), 게스트 여부, 참여 방법, 비용, 레벨(beginner 플래그만, 없으면 확인 필요), 실내/실외, 패들, 공개 채널 버튼(join 글의 웹 주소와 인스타 @아이디에서 뽑음), 제보, 마지막 확인일.
- 전화번호는 클럽 페이지, 코트 페이지 "이 구장을 쓰는 클럽", region 페이지의 클럽 글, 영어 outside-seoul 가이드의 클럽 목록(club_item), 지도 데이터의 클럽 행(map_rows)에 넣지 않는다(no_phone이 지움, 사장님 결정 2026-12-11). 코트 자체의 참여 방법에 있는 시설 문의 번호는 예약 정보라 그대로 둔다(사장님 결정).
- 검색 제외: 활동 구장, 요일/시간, 게스트 방법 중 2개 이상이 비면 noindex이고 사이트맵에서 뺀다(club_gaps, audit/clubs_audit.csv와 같은 기준). 2026-12-11 기준 4곳: c_cheongju, c_seongnam_piknous, c_yangsan_assoc, c_yeongju. 게스트 여부를 모르는 클럽은 게스트 방법이 빈 것으로 센다.
- JSON-LD: SportsOrganization(location Place, 좌표, 공개 채널은 sameAs) + BreadcrumbList(지도 > 클럽 목록 > 클럽). 사이트맵 lastmod는 checked.
- 링크: 코트 페이지 "이 구장을 쓰는 클럽", region 페이지 클럽 이름, 영어 outside-seoul 가이드(영어 페이지가 있는 클럽만), 지도 카드의 '자세히 보기', 홈 지역별 목록의 '클럽 목록'.
- 한국어 title: 이름에 '피클볼'이 있으면 "{이름}: 모임 시간, 게스트 참가 | 피클볼 지도", 없으면 "{이름} 피클볼 클럽: …". 영어는 브랜드 없이 60자 안.
- audit/clubs_audit.csv: 클럽 필드 채움 점검표(2026-12-11). _config.yml exclude로 사이트에는 안 올라간다.

## 아직 확인 안 된 것 (가정)
- 팀찰스 테니스 선릉점: 요금(시간당 2만 5천원)은 노션 사이트에만 있고, 일요일 대관 시간(18~22시)이 시설 운영시간(토, 일 07~16시)과 맞지 않는다. 화면에도 확인 필요로 적어 둠.
- 랜드마크 피클볼: 24시간 운영과 A/B/C 요금은 2025년 3월 방문기 기준이라 오래됐을 수 있음.
- 엠무브 가격 (평일 2만 5천 / 주말 3만 5천)은 주인이 지점을 안 밝혀서 기흥점(mmove_gh)에 넣었다. 노션 사이트의 'MMOVE Sports Lounge'(Inside Lotte Premium Outlet, 같은 가격)와 맞아서 기흥점일 가능성이 높아졌지만, 주인 확인은 아직.
- 노션 사이트의 'MMOVE Padel Lounge'(서울 중심, 2면, 시간당 7만원)가 엠무브 용산점(mmove_ys)인지는 확인 안 돼서 반영하지 않았다.
- 루트 피클볼 하남: 우리 데이터는 24시간 무인, 노션 사이트는 매일 05~01시. 운영 시간은 고치지 않았다.
- 피클즈서울(pickles_seoul)은 온라인에서 확인이 안 돼서 approx 표시.
- 410 피클볼 남양주(p410)는 가격과 운영 시간(매일 24시간, pickleball.fashion) 말고는 대부분 확인 필요.
- 2026-12-11 운영 요일 보강 (피클볼 채널 조사, 원문 claude.ai Claude Doc '피클볼장 15곳 운영 요일과 시간'): days가 없던 피클볼장 15곳을 모두 매일(월화수목금토일)로 넣고 운영 시간을 program에 적었다. 출처 대부분이 운영자가 아닌 정리 사이트(pickleball.fashion, rallykit.kr 등)이고 네이버 플레이스/예약, 카카오 오픈채팅, 공휴일과 연말 운영은 확인 못 함. 피클박스는 예전 자료(24시간 무인)와 정리 사이트(평일 06~23시, 주말 08~22시)가 달라 둘 다 적었다. 피클히어 오픈플레이 주간 시간표는 인스타그램 게시물의 검색 요약 기준이고 게시 날짜 미확인이라 events.json에는 넣지 않았다. 플랩 모어랠리는 12/11, 12/12, 12/14 세션만 보고 매일로 봤다.
- 316 피클볼 광명(p316)은 당근 게시글 하나가 출처.
- 2026-12-11 오픈플레이 정리 (운영자 확인): 해피클 석촌호수점은 구장 자체 오픈플레이가 없음(외부 사람이 가끔 대관해 쓰는 정도)이라 "오픈플레이 없음"으로 바꾸고 오픈플레이 안내(guide/solo, 방문자 가이드)에서 뺐다. 피클히어 영종은 인스타그램 12월 7~13일 주간 시간표(운영자가 보낸 캡처)로 오픈플레이/드릴 시간을 고치고 신청처에 피클나우(picklenow.club)와 DM을 더했다. 요일이 주마다 바뀐다고 적혀 있어 events.json에는 넣지 않았다. 316 피클볼 오픈채팅 주소는 운영자가 준 open.kakao.com/o/gjo9nTNi.
