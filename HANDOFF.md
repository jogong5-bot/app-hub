# 목표: '내 일정' 아티팩트를 웹앱으로, 나머지도 웹앱이 나은지 답 / 상태: 남은 필수 1개(시작 전) — 12/10

## 다음 할 일
1. [Claude] 12/10 사용자 디스코드: "내 일정 아티팩트야? 웹앱으로 수정해줘. 걍다 웹앱으론 안데나 토큰 낭비인가"
   - 확인된 사실: 내 일정 = 아티팩트 맞음(https://claude.ai/artifact/6s4xjKZxCZ29dn1X21hA58). 원본 `../buy-reminder/app/index.html`(39KB, scripts/app_template.html + build_app.py로 만듦, window.claude 쓰는 곳 1군데 = 비 예보 weather/now). 비는 scripts/app_rain.py가 하루 3번 확인해 바뀌면 Claude 채팅을 열어 넣음 → 웹앱이면 파일만 쓰면 돼 토큰 0.
   - 토큰 답: 웹앱이 낭비 아님, 오히려 적게 듦(고칠 때마다 올리는 절차·비 갱신 채팅이 없어짐).
   - 주의: 일정은 개인 정보라 공개 GitHub Pages 금지 → 집 PC 서버(Tailscale 100.72.175.24, 쓰는 포트 8790·8791·8795·8797·8800 피함)가 기본. `../buy-reminder`는 다른 채팅이 고치는 중일 수 있으니 git status 먼저.
   - 나머지 아티팩트: 로컬 원본 HTML이 있는 것은 같은 서버 하나로 같이 보여 주는 안(팀 별지도 ../team-view/sky/out, 케이크·저녁·통장 ../buy-reminder/app/*.html 등). apps.json 주소 바꾸고 build.py → 커밋·push. collect.py가 옛 아티팩트 주소를 새것으로 다시 넣지 않게 state.json seen에 넣기.

# 앱 모아보기 — 인수인계 (2026-12-10)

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
