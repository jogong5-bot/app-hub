# 목표: 모아보기에서 남도 보는 앱 / 나만 보는 앱 구분 / 상태: ✅ 완료 (12/11)

- 화면이 '🌐 남도 볼 수 있음'·'🔒 나만 볼 수 있음' 두 구역 + 꼬리표 + 위 단추. 기준은 app.js `see()`: kind가 web이면 남도, homepc·artifact면 나만. 예외는 apps.json 항목에 `"public": true/false`.
- 핫팩 스티커 아티팩트를 사용자가 공유했는지는 확인 못 함(기본 비공개로 표시).
- 덤벨·식단 기록(Dumbell 저장소 data 브랜치 data.json·food.json, 몸무게 포함)은 주소를 알면 로그인 없이 열림 → 12/11 알림. 비공개로 옮기기는 사용자가 하자고 하면.
- 다음 할 일: 없음.

# 앱 모아보기 — 설명

- 주소: https://jogong5-bot.github.io/app-hub/ (GitHub Pages, 공개 저장소 jogong5-bot/app-hub, master)
- 지금 앱 19개 + 보관함 7개

## 새 앱 넣는 법
1. `apps.json`에 항목 하나 추가 (안 쓰면 지우지 말고 `"status": "archive"` + `"archive_reason"`)
2. `python -I build.py` → `icons/`, `a/<id>/` 새로 만듦 (주소·id 중복이면 멈추고 알려 줌)
3. 커밋 후 `git push` → 1~2분 뒤 반영

## 자동 모으기 (12/10 사용자 선택, 토큰 0)
- 예약 작업 `AppHubCollect` 1시간마다(매시 23분) → `collect.py`: 채팅 기록의 아티팩트 올리기 결과 + 공개 저장소 Pages를 찾아 apps.json에 넣고 커밋·push. 제목이 '옛 …'으로 바뀌면 보관함으로.
- 제목만 공개(설명·경로는 안 넣음). 손으로 뺀 것은 다시 안 들어옴(`.collect/state.json`의 seen). 기록: `.collect/log.txt`
- 저장 안 된 변경이 있으면 건너뜀 → apps.json 고치면 바로 커밋할 것. 실패하면 되돌리고 끝코드 1.
- 못 찾는 것: 집 PC 웹앱, Cloudflare Pages, Claude Docs → 손으로. 켜기 `install.ps1` / 끄기 `Unregister-ScheduledTask AppHubCollect -Confirm:$false`

## 정렬 (12/11 사용자)
- 목록은 최신 것이 위로: apps.json `added`(넣은 때, build.py가 빈 것만 채움) 큰 순서. 화면 app.js가 정렬하므로 apps.json 순서는 상관없음.

## 집 PC 웹앱 서버 (12/10, 아티팩트 11개를 옮김)
- `serve.py` = http://100.72.175.24:8801/<앱 id>/ (Tailscale 안에서만). `.collect/pages.json`(비공개, id → 원본 HTML 경로)에 있는 페이지를 보여 줌. 원본만 고치면 바로 반영, 올리기 없음.
- 예약 작업 `AppHubServe`: 로그인할 때 켜고, 꺼지면 10분 안에 다시 켬. serve.py를 고치면 작업을 껐다 켜야 반영.
- **앞으로 새 페이지도 이쪽이 기본**(12/10 사용자): `python -I add.py <페이지.html> --id <영어이름>` 한 번 → 주소 바로 열림 + collect.py가 모아보기에 넣고 push. 규칙은 CLAUDE.md 2번·team SKILL.md '페이지 올리기'.
- 옛 아티팩트는 안 지움(더 안 고침). 되돌리기: apps.json을 커밋 1a1ea06 것으로.
- 일정·통장은 개인 정보라 GitHub Pages로 옮기지 말 것. 남에게 보여 줄 페이지는 아티팩트나 공개 웹앱으로.

## 홈 화면 추가 동작
- 허브 카드의 "홈화면에 추가" → `a/<id>/` 안내 화면. 열자마자 주소가 `?go=1`로 바뀌어서, 그 상태로 홈 화면에 추가하면 아이콘을 누를 때 바로 앱으로 감.
- 허브 자체도 하나의 홈 화면 아이콘으로 둘 수 있음 (standalone).
- 집 PC 앱(8790·8791·8795)은 공개 주소에서도 링크만 있고, 열리려면 PC와 휴대폰 Tailscale이 켜져 있어야 함.

## 보관함 (허브 맨 아래, 지우지 않음)
- 성탄 저녁 고르기 — '성탄 저녁 다시 고르기'로 새로 만들었어요
- 옛 일정 비서 — '내 일정'으로 옮겼어요
- 옛 크리스마스 일정 — '내 일정'으로 옮겼어요
- 하오카페 코디·장소 — 하오카페 웹앱과 내용이 겹쳐요
- 뮤직박스 오늘의 곡 — 뮤직박스 웹앱과 내용이 겹쳐요
- 옛 성수 데이트 — 지난 일정이에요 (12/06)
- 일정 합치기 검수 — 12/09에 합치기가 끝났어요
- 12/10 목록에서 뺌(아티팩트가 이미 지워짐): 감도 옷 카페 트렌드, 성수 소품샵 동선, 아티팩트 정리 안내
- 일부러 안 넣음: 카톡 사진(8797, 개인 사진)

## 보류함
- 팀 현황 `temp1/team-monitor/src/links.ts`가 apps.json을 읽어 칩을 만들게 할 수 있음
- `low-token-jobs/jobs.json`의 상태 확인(http_check)이 apps.json의 web 항목을 읽게 할 수 있음
- 보관함의 중복 아티팩트를 claude.ai에서 실제로 지우는 건 사용자 승인 필요 (지금은 목록에서만 보관)
- 12/25가 지나면 이브 케이크·성탄 저녁 다시 고르기를 보관함으로 옮기기
