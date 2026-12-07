# 앱 모아보기

내 웹앱과 claude.ai 아티팩트를 중복 없이 한곳에 모아 둔 휴대폰용 페이지예요.

- 주소: https://jogong5-bot.github.io/app-hub/
- 전체를 보는 허브 하나를 홈 화면에 둘 수도 있고, 카드의 **홈화면에 추가**를 눌러 앱 하나만 따로 둘 수도 있어요.

## 새 앱 넣는 법

1. `apps.json`에 한 줄(항목) 추가 — `id`, `name`, `emoji`, `color`, `kind`(web / homepc / artifact), `url`, `desc`, `project`, `status`(active / archive)
   - 안 쓰게 되면 지우지 말고 `"status": "archive"` + `"archive_reason"`
2. `python -I build.py` — 아이콘(`icons/`)과 앱별 바로가기(`a/<id>/`)를 새로 만들어요 (Pillow 필요)
3. `git add -A && git commit -m "앱 추가" && git push` — 1~2분 뒤 주소에 반영

## 파일

- `apps.json` 목록 (여기만 고치면 됨)
- `index.html` · `style.css` · `app.js` 허브 화면 (apps.json을 읽어서 그림)
- `build.py` 아이콘·바로가기 만들기
- `a/<id>/` 앱별 바로가기: 처음 열면 안내 화면, 홈 화면에서 누르면 바로 앱으로
- `inventory.md` 12/07 전수 조사 기록
