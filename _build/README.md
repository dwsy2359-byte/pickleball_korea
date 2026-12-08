# 빌드 방법

- 사이트 주소: https://dwsy2359-byte.github.io/pickleball_korea/
- 장소 정보: `data.json` (한국어), `en_data.py` (영어)
- 고친 뒤 이 폴더에서 `python3 build.py` 를 실행하면 저장소 맨 위의 페이지들이 다시 만들어져요.
- 도메인을 사면 `build.py` 맨 위 `SITE_URL` 을 바꾸고 다시 실행하세요.
- 애드센스: 각 페이지 `<head>` 와 `<!-- AD SLOT -->` 주석 자리에 코드를 넣어요.
- 쿠팡 파트너스: `guide/paddle.html` 의 `<section class="aff" hidden>` 에 링크를 넣고 `hidden` 을 지워요.
