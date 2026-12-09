# 인계 메모 (2026-12-09 기준)

claude.ai 채팅에서 하던 사이트 작업을 Claude Code로 넘기면서 남기는 메모. 작업 규칙은 CLAUDE.md를 따른다.

## 현재 상태
- 사이트: https://dwsy2359-byte.github.io/pickleball_korea/ (GitHub Pages, main 브랜치 루트에서 배포)
- 데이터: 52곳 (유료 코트 21, 공공 코트 5, 동호회 26). 코트 상세 페이지 26개 (KO/EN)
- 영어 가이드: en/guide/visitors.html, en/guide/seoul.html, en/guide/outside-seoul.html
- SEO: canonical, hreflang, sitemap.xml, robots.txt, JSON-LD (SportsActivityLocation) 들어가 있음
- 구글 서치콘솔: 소유권 확인 메타 태그가 모든 페이지 head에 들어가 있음 (build.py의 shell 함수와 template.html). 서치콘솔 화면에서 소유권 확인을 마쳤는지는 확인 필요
- 방문자 집계: GoatCounter (사이트 코드 picklelab, 대시보드 picklelab.goatcounter.com). 스크립트는 build.py의 shell 함수와 template.html 두 곳에 있다. 새 페이지를 다른 방식으로 만들면 이 스크립트도 넣을 것. 집계가 실제로 되는지는 주인이 대시보드에서 확인 필요

## 이 저장소 밖에 있는 것 (Claude Code에서 못 고침)
- 네이버 블로그 글, 인스타 카드뉴스, claude.ai 지도 아티팩트. 이것들은 claude.ai 채팅에서 관리한다.
- data.json을 바꾸면 블로그 표와 카드뉴스는 자동으로 안 바뀐다. 바뀐 내용을 작업 끝에 주인에게 알려 줄 것.

## 남은 작업
1. 2027년 1월 초: 플랩 모어랠리 홍대 패들 무료 대여는 2026년 12월까지. 주인에게 1월 이후 요금을 받아서 data.json과 en_data.py 수정.
2. 영어 가이드 추가 후보: 외국인 검색어 기준 (예: Gangnam, Jamsil 단독 페이지). 데이터에 있는 사실만 쓸 것.
3. 도메인을 사면 build.py의 SITE_URL만 바꾸고 다시 빌드. 서치콘솔에 새 도메인을 다시 등록해야 하고, GoatCounter 사이트 설정의 도메인도 바꿔야 할 수 있다 (확인 필요).
4. 애드센스 승인 뒤: shell 함수의 AdSense 주석 자리에 코드. 지도 페이지(index.html, en/index.html)는 _build/template.html의 head 주석과 AD SLOT 주석 자리에 따로 넣는다. 쿠팡 파트너스: guide/paddle.html의 숨긴 section(aff)에 링크 넣고 hidden 제거. 대가성 문구는 이미 있음.

## 지도 페이지 구조 (2026-12-09 새 디자인)
- _build/template.html 하나로 KO/EN 지도 페이지를 만든다. 정적 문구는 {{키}} 자리표시, 화면 문구는 build.py의 TX, 메모 문단은 NOTES에 있다.
- '오픈플레이' 필터는 en_data.py의 1인 요금 줄(EN[id][5])에 open play가 있고 "No open play", "open play not confirmed"가 아닌 피클볼장이다. 이 줄을 고치면 필터 결과도 바뀐다.
- 구글 지도 링크: 코트는 도로명 주소(층, 호수, 괄호 메모 제외), 동호회는 핀 좌표로 검색한다 (build.py의 gmap).

## 아직 확인 안 된 것 (가정)
- 엠무브 가격 (평일 2만 5천 / 주말 3만 5천)은 주인이 지점을 안 밝혀서 기흥점(mmove_gh)에 넣었다.
- 피클즈서울(pickles_seoul)은 온라인에서 확인이 안 돼서 approx 표시.
- 410 피클볼 남양주(p410)는 가격 말고는 대부분 확인 필요.
- 316 피클볼 광명(p316)은 당근 게시글 하나가 출처.
