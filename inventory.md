# 웹앱·아티팩트 전체 목록 (2026-12-07 조사)

읽기만 하고 만든 표입니다. HTTP 코드는 GET으로 확인했고, claude.ai 아티팩트는 로그인 없이 200이 나오지만 (비공개) 실제 열림은 로그인한 맥스 계정에서만 확인 가능합니다.

| 이름 | 종류 | 주소 | 프로젝트 폴더 | 살아있나 | 홈화면 추가 준비 | 메모 |
|---|---|---|---|---|---|---|
| 도쿄 여행 앱 | 배포 웹앱 (Cloudflare Pages) | https://tokyo-c0b420.pages.dev | tokyo (app/site) | 200 | 준비됨: manifest.webmanifest, icon-512.png, apple-touch-icon, sw.js | 공개 사이트. 옛 아티팩트 TgS83...(12/01판)는 삭제 목록에 있음 |
| 덤벨 (운동) | 배포 웹앱 (GitHub Pages) | https://jogong5-bot.github.io/Dumbell/ | fool (index.html) | 200 | 일부: apple-touch-icon(data URI), theme-color. manifest 없음 | 저장소 Dumbell 하나에 두 앱이 같이 있음 |
| Fool (식단) | 배포 웹앱 (GitHub Pages) | https://jogong5-bot.github.io/Dumbell/food/ | fool (food/) | 200 | 일부: apple-touch-icon, apple-mobile-web-app-title "Fool". manifest 없음 | 사용자가 12/05 홈화면에서 지웠다가 다시 추가함 |
| 팀 현황 (모니터) | PC 내부 앱 (Tailscale) | http://100.72.175.24:8790 | temp1/team-monitor (mobile/serve.py) | 200 | 일부: apple-touch-icon(/icon.png), 웹앱 메타. manifest 없음 | 하위 탭 /flow(흐름 지도, 200), /stale. 디스코드 허브와 연결 |
| 흐름 지도 | PC 내부 앱 (Tailscale) | http://100.72.175.24:8790/flow | flow-map (view.html를 팀 현황이 서빙) | 200 | 팀 현황과 같은 메타 | 팀 현황의 탭이라 별도 홈화면 아이콘 필요 없음 (중복 후보) |
| 하오카페 코디·장소 | PC 내부 앱 (Tailscale) | http://100.72.175.24:8791/ | ootd-cafe-watch (scripts/serve_report.py) | 200 | 없음: title만 있음, 아이콘·manifest 없음 | 12/06에 코디·장소 두 탭 한 앱으로 합침. 옛 화면은 archive에 보관 |
| 뮤직박스 (새 발견) | PC 내부 앱 (Tailscale) | http://100.72.175.24:8795/ | music-player (web/index.html) | 200 | 일부: apple-mobile-web-app-title "새 발견", theme-color. 아이콘·manifest 없음 | 스케줄러 MusicBox Server로 상시 실행 |
| 우리 집 되찾기 | 아티팩트 | https://claude.ai/artifact/Se9cn8Y6j4WHNV5GZ5PmQd | home-cleaning (plan.html) | 200 | 해당 없음 (claude.ai 페이지, 바로가기만 가능) | 체크 기록은 브라우저별 localStorage |
| 하오카페 1년 스냅샷 | 아티팩트 | https://claude.ai/artifact/84HkE12sWVjTnpvJaANpnS | ootd-cafe-watch | 200 | 해당 없음 | 12/06 스냅샷. 8791 웹앱과 내용 겹침 (정리 후보) |
| 성탄 저녁 고르기 | 아티팩트 | https://claude.ai/artifact/8rahqYe3NRUexkz7RTfWZo | buy-reminder (app/dinner_1225.html) | 200 | 해당 없음 | 12/25 저녁 후보. 날짜 지나면 불필요 |
| 내 일정 비서 | 아티팩트 | https://claude.ai/artifact/JtsKS8SckHMyKgBCiPGZ4a | buy-reminder (app/index.html) | 200 | 해당 없음 | 12/25 일정 웹앱, 예약 결과에 따라 재게시함 |
| HWP 교재 릴스 v2 | 아티팩트 | https://claude.ai/artifact/9wQA7aQkM6H4W4ZannqjKh | temp02 | 200 | 해당 없음 | 영상 미리보기. v1은 아티팩트 아님(mp4 파일) |
| 뮤직박스 오늘의 곡 | 아티팩트 | https://claude.ai/artifact/2Zs4epHQ7gEDvxUzJDdsF8 | music-player (docs/artifact) | 200 | 해당 없음 | 12/06 스냅샷. 8795 웹앱과 내용 겹침 (정리 후보) |
| 성북 성수 데이트 | 아티팩트 | https://claude.ai/artifact/G2JU6GrKGQ87o8jfpN6FSn | date-seongsin (course.html) | 200 | 해당 없음 | 12/06 코스. 날짜 지난 일정 |
| 우리의 크리스마스 | 아티팩트 | https://claude.ai/artifact/Q8SBUUMe7UYrXrPDv2bZ8R | date-seongsin (xmas.html) | 200 | 해당 없음 | 내 일정 비서(JtsK...)와 12/25 내용 겹침 (중복 후보) |
| 무인 저토큰 작업 후보 | 아티팩트 | https://claude.ai/artifact/GhHDMdRRNnA59hsXoEWunn | low-token-jobs (proposal.html 추정, 문서에 직접 언급 없음) | 200 | 해당 없음 | 프로젝트 확정은 미확인 |
| 성수 소품샵 동선 | 아티팩트 (아홉 개 밖) | https://claude.ai/artifact/16WFDPbitPMMwFZQSBUpNH | date-seongsin (seongsu-route.html) | 200 | 해당 없음 | 맥스 계정에 있음. 12/06 지난 일정이라 정리 후보 |
| 감도 옷 카페 트렌드 | 아티팩트 (아홉 개 밖) | https://claude.ai/artifact/LwnwcSKSuiYjg1TjGPhs43 | ootd-cafe-watch (옛 버전) | 200 | 해당 없음 | 하오카페 1년 스냅샷(84Hk...)의 옛 판. 중복 |
| 아티팩트 정리 안내 | 아티팩트 (안내용) | https://claude.ai/artifact/UmWsbFMDbUjPzEYB5hmnp3 | temp1 (docs/artifact-cleanup/guide.html) | 미확인 | 해당 없음 | 다른 계정 24개 지우기 안내. 지우고 나면 불필요 |
| 로컬만: 사용량 위젯 | 로컬만 (PC 프로그램 + mobile/widget.js) | 없음 | 사용량 (git: ai-usage-widget) | - | - | 웹 페이지 아님 |
| 로컬만: 구매 알림·치이카와 알림·ootd 수집기 등 | 로컬만 (스크립트) | 없음 | buy-reminder, chiikawa-alert, low-token-jobs 등 | - | - | 웹 주소 없음 |

## 이미 있는 목록(디스코드 허브·팀 현황 앱)

- 고정 목록(하드코딩된 앱 목록)은 어디에도 없었습니다. 앱·아티팩트를 모아 둔 JSON·메뉴 파일은 없음.
- 팀 현황 앱 (temp1/team-monitor)
  - 서버: mobile/serve.py (포트 8790, Tailscale 100.72.175.24와 127.0.0.1에서만 열림). 화면: panel/index.html.
  - 결과물 링크 칩: src/links.ts의 extractLinks가 채팅 보고 글과 각 프로젝트 HANDOFF.md 속 주소를 자동으로 찾아 "웹앱/페이지/구글 문서" 칩으로 표시 (worker.ts 145, 418, 432줄).
  - links.ts의 DEAD_ARTIFACTS(24개)는 지울 다른 계정 아티팩트를 칩에서 빼는 목록. 맥스 계정 것만 남기는 규칙.
  - 배포 판별 정규식 DEPLOY: github.io, vercel.app, netlify.app, pages.dev, web.app 등.
  - 즉 "목록"이 아니라 HANDOFF.md에 적힌 주소를 긁어오는 방식 → 허브에서도 HANDOFF 주소를 읽어 쓰면 일관됨.
- 흐름 지도 (flow-map): 팀 현황 /flow 탭. flow.json은 작업 흐름도이지 앱 목록이 아님.
- low-token-jobs/jobs.json: 도쿄 앱·덤벨·Fool 3개 주소를 5분마다 http_check(죽으면 알림). 사실상 배포 웹앱 3개의 목록 역할.
- 디스코드 허브: projects/hub는 CLAUDE.md·README.md뿐이고 "총괄 비서" 규칙 문서. 코드는 ~/.claude/skills/team/scripts/hub.py, hub_watch.py. 앱 목록 없음. hubtest는 시험용(지워도 된다고 적혀 있음).
- team 스킬 폴더(~/.claude/skills/team)에도 앱·아티팩트 레지스트리는 없음 (README, SKILL.md, discord.md, web.md 등 규칙 문서만).
- 참고 기록: temp1/docs/artifact-cleanup/list_1206.txt = 12/06 계정별 아티팩트 전체 목록(맥스 계정 6개 + 새 3개 + 안내 1개를 남김).

## 중복·정리 후보

1. 같은 앱이 아티팩트와 웹앱 두 곳에: 하오카페(아티팩트 84Hk... + Tailscale 8791), 뮤직박스(아티팩트 2Zs4... + Tailscale 8795). 아티팩트는 스냅샷이라 허브엔 웹앱(8791, 8795)만 올리고 아티팩트는 "스냅샷" 보조 링크로 하거나 뺄 수 있음.
2. 옛 판: 감도 옷 카페 트렌드(LwnwcSKS...)는 하오카페 스냅샷의 이전 버전. 도쿄 옛 아티팩트 TgS83...는 12/01판이라 이미 삭제 대상. HWP 릴스 v1은 mp4뿐이라 v2만 목록에.
3. 내용 겹침: 우리의 크리스마스(Q8SB...)와 내 일정 비서(JtsK...)와 성탄 저녁 고르기(8rah...)가 모두 12/25 계획. 날짜 지나면 같이 정리 가능.
4. 날짜 지난 일정: 성북 성수 데이트(G2JU...), 성수 소품샵 동선(16WF...)은 12/06 일정이라 이미 지난 일.
5. 항목이 아닌 것: 흐름 지도는 팀 현황의 탭, 정리 안내(UmWs...)는 임시 안내라 허브 대상에서 뺌.
6. 덤벨과 Fool은 같은 저장소(Dumbell)의 두 앱이라 이름·아이콘으로 구분 필요.
7. 아티팩트 아홉 개 밖에서 새로 발견된 것: 16WFDPbitPMMwFZQSBUpNH(성수 소품샵), LwnwcSKSuiYjg1TjGPhs43(옛 감도 옷 카페), UmWsbFMDbUjPzEYB5hmnp3(정리 안내). 모두 맥스 계정.

## 홈화면 추가에 대해 알아둘 점

- 홈화면 추가 가능한 것은 실제 주소가 있는 6개(도쿄, 덤벨, Fool, 팀 현황, 하오카페, 뮤직박스). 아티팩트는 claude.ai 페이지라 바로가기(북마크) 수준, 개별 manifest를 못 붙임.
- Tailscale 앱 4개는 휴대폰에 Tailscale이 켜져 있고 PC가 켜져 있어야 열림.
- 허브 페이지는 HTTPS 공개 배포(GitHub Pages 또는 Cloudflare Pages)가 적합하지만, PC 내부 앱 주소 링크는 Tailscale 안에서만 열린다는 점 주의.
- 아이콘·manifest가 제대로 있는 것은 도쿄뿐. 나머지는 apple-touch-icon 정도(덤벨, Fool, 팀 현황)나 없음(하오카페).
- 이 조사에서 Vercel은 사용 안 됨. 호스팅은 Cloudflare Pages(도쿄), GitHub Pages(덤벨·Fool), 집 PC Tailscale(3개), claude.ai 아티팩트(맥스 계정).
