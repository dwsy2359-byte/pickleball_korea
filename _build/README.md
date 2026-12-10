# 빌드 방법

- 사이트 주소: https://playpickleballkorea.com/
- 장소 정보: `data.json` (한국어), `en_data.py` (영어)
- 고친 뒤 이 폴더에서 `python3 build.py` 를 실행하면 저장소 맨 위의 페이지들이 다시 만들어져요.
- 도메인을 사면 `build.py` 맨 위 `SITE_URL` 을 바꾸고 다시 실행하세요.
- 애드센스: 각 페이지 `<head>` 와 `<!-- AD SLOT -->` 주석 자리에 코드를 넣어요.
- 쿠팡 파트너스: `guide/paddle.html` 의 `<section class="aff" hidden>` 에 링크를 넣고 `hidden` 을 지워요.
- 정보를 고치면 data.json의 `checked`를 고친 날로 바꾸고 `changes.json`에 반영 내역을 한 줄 넣어요. 새 장소는 `added`도 넣어요.
- 정기 일정은 `events.json`에 넣으면 일정 페이지와 캘린더 구독 파일(.ics)이 생겨요. 형식은 HANDOFF.md에 있어요.
- 앱 아이콘을 바꾸려면 `python3 tools/make_icons.py` 를 실행해요.
