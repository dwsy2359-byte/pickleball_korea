# 인계 메모 (2026-12-10 기준)

claude.ai 채팅에서 하던 사이트 작업을 Claude Code로 넘기면서 남기는 메모. 작업 규칙은 CLAUDE.md를 따른다.

## 현재 상태
- 사이트: https://playpickleballkorea.com/ (GitHub Pages, main 브랜치 루트에서 배포). 도메인은 2026-12-09 Cloudflare에서 구입. Cloudflare DNS에 GitHub Pages A 레코드 4개와 www CNAME(dwsy2359-byte.github.io), GitHub 소유 확인 TXT 레코드가 있고 모두 DNS only(회색 구름)여야 한다. 루트의 CNAME 파일은 지우지 말 것
- 데이터: 146곳 (유료 코트 26, 공공 코트 10, 동호회 110). 영어 지도 99곳 (2026-12-11 data.json과 빌드 결과로 확인). 코트 상세 페이지 수와 전체 페이지 수는 빌드 출력과 sitemap.xml에서 확인할 것 (예전 값 60곳, 80페이지는 오래됨)
- 영어 가이드: en/guide/visitors.html, en/guide/seoul.html, en/guide/outside-seoul.html
- 사이트 배포: .nojekyll 없이 GitHub Pages 기본 Jekyll로 올린다 (2026-12-09부터). 밑줄로 시작하는 폴더(_build, _drafts)와 _config.yml의 exclude(CLAUDE.md, HANDOFF.md)는 사이트에 안 올라간다. 생성 HTML에 front matter를 넣지 말 것 (넣으면 Jekyll이 내용을 바꾼다). 새 내부 파일을 루트에 두면 _config.yml exclude에 추가할 것
- SEO: canonical, hreflang, sitemap.xml, robots.txt, JSON-LD (SportsActivityLocation) 들어가 있음
- 구글 서치콘솔: 소유권 확인 메타 태그가 모든 페이지 head에 들어가 있음 (build.py의 shell 함수와 template.html). 서치콘솔 화면에서 소유권 확인을 마쳤는지는 확인 필요
- 방문자 집계: GoatCounter (사이트 코드 picklelab, 대시보드 picklelab.goatcounter.com). 스크립트는 build.py의 shell 함수와 template.html 두 곳에 있다. 새 페이지를 다른 방식으로 만들면 이 스크립트도 넣을 것. 집계가 실제로 되는지는 주인이 대시보드에서 확인 필요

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
4. 애드센스 신청 전: 개인정보처리방침, 소개 페이지(KO/EN)와 모든 페이지 하단 링크 (연락처 페이지는 contact.html로 2026-12-10에 만듦). 영어 지역 가이드 추가 (2번).
5. 애드센스 승인 뒤: shell 함수의 AdSense 주석 자리에 코드. 광고 자리 (2026-12-11 소유자 결정, 지금은 '미래의 광고주님을 기다려요' 자체 안내 칸): 지도 목록 5번째 카드 다음(800px 이하와 801~1000px), 모바일은 15번째 다음에도 하나 더(장소가 16곳 넘을 때만, template.html render의 adCard), PC는 왼쪽 필터 칸 아래(.adslot), 코트 페이지는 '참여 방법'과 '찾아오는 길' 사이(build.py court_body의 a.adbox, 'AD SLOT (코트 페이지)' 주석, 모든 폭). 하단 탭, 필터 버튼과 시트, 코트 페이지 아래 고정 버튼 줄 근처에는 광고를 두지 않는다 (잘못 누르기 쉬움). 지도 페이지(index.html, en/index.html)는 _build/template.html의 head 주석과 AD SLOT 주석 자리에 따로 넣는다. 쿠팡 파트너스: guide/paddle.html의 숨긴 section(aff)에 링크 넣고 hidden 제거. 대가성 문구는 이미 있음.

## 지도 페이지 구조 (2026-12-09 새 디자인)
- 2026-12-11 화면 개편 (소유자 요청: 플랩 피클볼 앱처럼, 모바일은 대회를 줄이고 오픈플레이 중심으로):
  - 날짜 띠(#dates): '전체' + 오늘부터 14일 (한국 날짜). 날짜를 고르면 장소는 그 요일(days)로, 대회는 시작일~종료일로 거른다 (st.date, onDate). 칸 아래 숫자는 다른 필터를 적용한 장소 수, 보라 점은 그날 대회. 예전 '요일' 선택 상자는 없앴다.
  - 날짜를 골랐을 때 days가 없는 곳은 목록 맨 아래 접힌 상자(#nodays) '운영 요일을 확인하지 못한 곳 N곳'에 모은다 (지도 핀에는 안 나옴).
  - 대회 상자(#evbox): 날짜가 없으면 다가오는 대회, 있으면 그날 대회. 접수 중/접수 전이 접수 마감보다 먼저. 1001px 이상은 카드 줄, 801~1000px은 3줄, 모바일(800px 이하)은 1줄. 'N개 모두 보기'는 필터를 초기화하고 '대회'만 보여 준다.
  - 모바일 목록에는 대회 카드를 넣지 않는다 ('대회' 칩이나 #events로 들어오면 나온다). 모바일 목록 순서: 오픈플레이 되는 피클볼장, 나머지 피클볼장, 공공 코트, 동호회 (가까운 순을 켜면 거리순). PC 목록은 전과 같다.
  - 칩 순서: 지역, 오픈플레이(연두), 레슨, 무료 패들, 게스트 가능(새 필터, guest), 종류, 실내/실외, 자주 가는 곳. 모바일에서는 '자주 가는 곳' 칩을 숨기고 하단 탭의 '저장'으로 쓴다.
  - 모바일 하단 탭(build.py map_page의 tabbar): 목록, 지도, 대회 일정(SCHED가 있을 때만), 저장. 예전 목록/지도 버튼(.vtabs)은 화면에서 숨겼고 코드는 남아 있다.
  - 모바일 2차 개편 (2026-12-11 소유자 승인, 시안 1번과 4번. 800px 이하만, 801px 이상은 그대로):
    - 지도 페이지 상단 메뉴 줄은 '메뉴' 버튼(.mnav, build.py map_page의 mbtn) 뒤로 접는다. 누르면 .bar.open으로 펼쳐진다. 다른 페이지 메뉴는 그대로.
    - 순서: 제목과 안내(작게) > 검색 + 필터 버튼(#fbtn, 켠 필터 수 배지) > 칩 > 날짜 띠 > 대회 한 줄 > 목록. '이번 주 새로 추가된 곳' 띠는 모바일에서 숨김 (카드의 '새로 추가' 태그와 새 소식 페이지로 대신).
    - 칩 줄에는 지역, 오픈플레이, 레슨, 무료 패들, 게스트 가능만 보이고, 종류와 실내/실외 칩은 켜졌을 때만 보인다.
    - 필터 시트(#fsheet): 지역(전체, 수도권, 지역별), 참여 방법, 종류, 실내/실외. 누르는 즉시 목록에 반영되고, 맨 아래 버튼에 결과 수('N개 보기', TX fShow). 새 문구 TX filters, fShow, map_page menu.
    - 목록 카드는 PC와 같은 짧은 카드(ccard)를 쓴다: 이름, 종류 | 지역 | 실내외, 첫 요금 줄, 태그 3개. 카드를 누르면 전처럼 지도 팝업으로 간다. 영어 카드의 한국어 주소 복사 버튼은 짧은 카드에 없다 (지도 팝업에는 한국어 표기가 있음).
    - 다음 후보 (아직 안 함): 카드를 누르면 아래에서 올라오는 상세 시트(시안 2), 전체 화면 지도 + 아래 카드 넘기기(시안 3).
  - PC (1001px 이상, 2026-12-11 소유자 지적: 시안 F와 달랐음): 3칸 화면. 왼쪽 필터 칸(#fside: 종류, 참여 방법, 실내/실외, 지역, 정렬, 필터 초기화), 가운데 검색, 다가오는 대회 카드 줄(최대 8개), 날짜 띠, 2~3열 짧은 카드(ccard: 색 띠, 이름의 괄호 앞부분, 지역 구, 첫 요금 줄, 태그 3개), 오른쪽 지도. 대회 카드는 '대회' 칩을 눌렀을 때만 목록에 나온다. 카드를 누르면 지도 팝업에 자세히 보기, 지도 링크, 동호회 참여 방법이 나온다. 801~1000px은 예전 2칸 화면(목록 + 지도) 그대로.
  - 첫 설명 문단과 제보 안내는 모든 폭에서 '이 지도 안내와 제보 방법'(#about)으로 접힌다. '이번 주 새로 추가된 곳'은 모든 폭에서 한 줄 가로 스크롤 (801~1000px에서 8줄로 늘어나 목록을 밀어내던 문제, 2026-12-11).
  - 확인한 화면: 크롬 기준 아이폰 13, 픽셀 7, 갤럭시 S9+ 크기, 800, 801, 820, 900, 1000, 1280, 1440px, 다크 모드. 실제 사파리(WebKit)는 클라우드 환경에 없어 확인 못 함.
  - 카드 왼쪽에 종류 색 띠. 새 문구는 TX의 guest, anyDate, unit, dateL, evUp, evOn, evMore, evMoreS, noDays, noDaysP, countDay.
- _build/template.html 하나로 KO/EN 지도 페이지를 만든다. 정적 문구는 {{키}} 자리표시, 화면 문구는 build.py의 TX, 메모 문단은 NOTES에 있다.
- '오픈플레이' 필터는 en_data.py의 1인 요금 줄(EN[id][5])에 open play가 있고 "No open play", "open play not confirmed"가 아닌 피클볼장이다. 이 줄을 고치면 필터 결과도 바뀐다.
- 구글 지도 링크: 코트는 도로명 주소(층, 호수, 괄호 메모 제외), 동호회는 핀 좌표로 검색한다 (build.py의 gmap).
- 지하철 노선, 역 이름, 한강 (2026-12-09 추가): OpenStreetMap 데이터(ODbL, 지도 출처에 표기 필수)를 _build/tools/osm_rail.py로 줄여 _build/geo/subway.json, han.json에 넣었다. 빌드는 인터넷을 쓰지 않는다. 데이터를 새로 받으려면 osm_rail.py 맨 위 설명의 Overpass 질의로 rail.json, han.json, stations.json을 받아 한 폴더에 두고 실행한다. Overpass 서버(overpass-api.de, overpass.kumi.systems, overpass.private.coffee)는 이 저장소 클라우드 환경에서 자주 실패해서 여러 번 재시도해야 했다. 영어 이름이 없는 역(부천시청)은 한국어로 보인다.
- 2026-12-09 추가 (참고 사이트 Pickleball in Korea 노션 검토 후):
  - data.json 새 필드: days (운영/모임 요일, 출처에 요일이 적힌 곳만), lesson, guest, kphone (한국 번호 필요), unmanned (무인 운영), foreign (외국인 예약 참고), surface (바닥), space (층고, 여유 공간).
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
- 주 버튼 규칙: join 안에 도메인이 '네이버 예약'보다 앞에 있으면 그 주소로 연결. open/pf.kakao.com이면 '카카오톡으로 문의', join에 '전화'가 있으면 '홈페이지 열기', 그 외는 '예약 페이지 열기'. '네이버 예약'이면 네이버 지도 링크('네이버 지도에서 예약'). 둘 다 없으면 #join('참여 방법 보기').
- 시설 카드 값이 없으면 '확인 필요'로 흐리게 보인다. 값이 길면(KO 28자, EN 48자 초과) 한 줄 전체를 쓴다(.am.wide).
- 800px 이하에서는 버튼 줄이 화면 아래에 고정되고, 푸터 아래쪽 여백을 110px 늘렸다.
- open_play()가 코트 반복문보다 뒤에 정의돼 있어서 court_body 안에서는 같은 규칙의 _op()를 쓴다. 오픈플레이 판단 규칙을 바꾸면 둘 다 고칠 것.
- 넣지 않은 것: 카카오맵 버튼(링크 형식 확인 못 함), 페이지 안 작은 지도(코트 페이지에 Leaflet을 새로 불러와야 함).

## 아직 확인 안 된 것 (가정)
- 팀찰스 테니스 선릉점: 요금(시간당 2만 5천원)은 노션 사이트에만 있고, 일요일 대관 시간(18~22시)이 시설 운영시간(토, 일 07~16시)과 맞지 않는다. 화면에도 확인 필요로 적어 둠.
- 랜드마크 피클볼: 24시간 운영과 A/B/C 요금은 2025년 3월 방문기 기준이라 오래됐을 수 있음.
- 엠무브 가격 (평일 2만 5천 / 주말 3만 5천)은 주인이 지점을 안 밝혀서 기흥점(mmove_gh)에 넣었다. 노션 사이트의 'MMOVE Sports Lounge'(Inside Lotte Premium Outlet, 같은 가격)와 맞아서 기흥점일 가능성이 높아졌지만, 주인 확인은 아직.
- 노션 사이트의 'MMOVE Padel Lounge'(서울 중심, 2면, 시간당 7만원)가 엠무브 용산점(mmove_ys)인지는 확인 안 돼서 반영하지 않았다.
- 루트 피클볼 하남: 우리 데이터는 24시간 무인, 노션 사이트는 매일 05~01시. 운영 시간은 고치지 않았다.
- 피클즈서울(pickles_seoul)은 온라인에서 확인이 안 돼서 approx 표시.
- 410 피클볼 남양주(p410)는 가격 말고는 대부분 확인 필요.
- 316 피클볼 광명(p316)은 당근 게시글 하나가 출처.
