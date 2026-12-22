# ▶ 모아보기 웹앱 다시 정리 + 회사용 프로젝트뷰 넣기 — ✅ 완료 (12/16)

## 다음 할 일
- 없음. 12/16 끝: 옛 claude.ai 아티팩트 8개 지움(맥스 계정, 웨일 로그인으로 — 이 세션엔 Artifact 도구가 없었음). 사본 design/artifact_backup_1216/(안쪽 실제 내용 html 8개 + index.json). 다음에도 쓸 수 있게 scripts/artifact_backup.py(사본)·artifact_delete.py(DELETE /api/frame/<slug>?org=, x-frame-* 헤더 필요). claude.ai 쪽 휴지통 개념이 있음(409 in_trash) → 잘못 지웠으면 claude.ai 아티팩트 화면에서 되살리기 시도. apps.json archive_reason에 '아티팩트 지움(12/16)'.
- 없음. 12/14 끝: 회사 프로젝트 탭 `projects-work` = http://100.72.175.24:8800/work (team-view live/server.py: /work 로 열면 어느 기기든 회사 PC처럼 학원 묶음만, api 는 Referer 로 구분, cde22aa). 보관 5개(team-live·eve-cake·xmas-dinner-v2·chiikawa-9090·low-token). 주소 검사: 뮤직박스 8795가 PC 켤 때 127에만 열려 안 열리던 것 → music-player 서버가 30초마다 다시 열기(ba506f2). toeic 401은 비번이라 정상. 되돌리기: 3b74eec 되돌림.

## 보류함
- 사용자가 '나만 보기' 앱 중 공개할 것을 고르면: 그것만 공개 주소로 새로 올리고 kind를 web으로(밖으로 나감이라 고르기 전엔 안 함)
- 팀 현황 `temp1/team-monitor/src/links.ts`가 apps.json을 읽어 칩을 만들게 할 수 있음
- `low-token-jobs/jobs.json`의 상태 확인(http_check)이 apps.json의 web 항목을 읽게 할 수 있음
- 보관함의 중복 아티팩트를 claude.ai에서 실제로 지우기 — 사용자 승인 필요(지금은 목록에서만 보관)
- 덤벨·Fool 기록(몸무게 포함)이 로그인 없이 열리는 건 알림 완료, 답 없음. 핫팩 스티커 아티팩트 공유 여부 미확인

## 주의
- 구분: app.js `see()` — kind web = 🌐 남도, homepc·artifact = 🔒 나만(예외 apps.json `"public"`). 공유 버튼(`shareBtn`)은 🌐 카드에만.
- 사용자 결정: 12/12 토스 라이트 테마 고정(연회색 바탕·흰 카드·파란 #3182F6, 다크 없음) · 최신순 한 줄 목록(apps.json `added` 큰 순서, 칩·두 칸 없앰, 왼쪽 띠 주황=공개·회색=나만) · 12/10 새 페이지는 집 PC 서버(`add.py`)가 기본 · 12/10 자동 모으기(토큰 0).
- 개인 정보(일정·통장)는 GitHub Pages로 옮기지 말 것. 집 PC 서버 통째 공개 금지.
- 자동 모으기 `AppHubCollect`(매시 23분, `collect.py`): 저장 안 된 변경이 있으면 건너뜀 → apps.json 고치면 바로 커밋. 기록 `.collect/log.txt`. 끄기 `Unregister-ScheduledTask AppHubCollect -Confirm:$false`, 켜기 `install.ps1`. 못 찾는 것(집 PC 웹앱·Cloudflare Pages·Claude Docs)은 손으로.
- 집 PC 서버 `serve.py`(예약 작업 `AppHubServe`, Tailscale 안에서만): serve.py를 고치면 작업을 껐다 켜야 반영. 목록 `.collect/pages.json`(비공개).
- 안 쓰는 앱은 지우지 말고 `"status": "archive"` + `"archive_reason"`. 일부러 안 넣음: 카톡 사진(8797, 개인 사진).

지난 기록: design/handoff_history_1212.md
- 12/22 ✅ serve.py: pages.json 앱에 "samples": [경로 앞부분] 칸이 있으면 그 밑 견본(html·pdf·pptx·docx·xlsx 등)도 열어 줌(승인판 approve 에 kmong/sample·flagship·upload 설정, pages.json 백업 .collect/pages.json.bak1222sample). 서버 재시작함.
