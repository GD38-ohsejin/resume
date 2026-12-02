# 홈페이지 원본(빌드 도구) — 오세진 포트폴리오

이 폴더는 https://gd38-ohsejin.github.io/resume/ 의 `index.html` 을 **만들어 내는 원본**입니다.
사이트 자체(index.html · resume.html · log.html · config.js · 영상 4개)는 저장소 맨 위에 있고,
이 폴더는 나중에 내용을 고칠 때 쓰는 도구입니다.

- 폴더 이름이 `_` 로 시작해서 GitHub Pages 사이트에는 공개되지 않습니다(저장소에서만 보임).
- 이 폴더로 다시 만들면 2026-12-03 현재 사이트의 index.html 과 **똑같은 파일**이 나옵니다.

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `build/build.py` | 홈페이지 생성기. 이름·연락처·인적사항, 경험, 게임 목록, 프로젝트, 자기소개 등 **모든 내용이 여기** 있습니다. |
| `patch_site.py` | build.py 를 사이트용(`build/build_site.py`)으로 바꿉니다. 열람 기록 표시(data-track/data-click), 하단 안내 문구, config.js 로드, Pretendard 웹폰트(CDN)를 붙입니다. |
| `build/track.js` | 열람 기록 스크립트(config.js 의 PF_LOG_URL 로 전송). |
| `build/build_resume.py` | 입사지원서(resume.html) 생성기. |
| `make_patch.py` | 현재 사이트 파일과 새 파일의 차이를 GitHub 웹 편집기에 붙여 넣을 수 있는 스크립트로 만듭니다(선택). |
| `steam/classify.py` | 스팀 게임 분류 원본 데이터(장르, 앱 번호, 플레이 분, 엔딩, 플랫폼). build.py 의 게임 목록은 이걸로 만들었고, 지금은 결과가 build.py 안에 들어 있습니다. |
| `apps-script/Code.gs` | 구글 시트 '포트폴리오 열람기록'에 붙은 Apps Script 코드 사본. `DASHBOARD_KEY` 는 자리표시자입니다(실제 값은 Apps Script 에만 있음). |
| `src/` | 사진·로고(assets), Pretendard 글꼴(fonts), 아이콘(icons-inline.js). |
| `design/` | 처음 디자인 단계에서 만든 화면 시안(.dc.html). 참고용. |

## 다시 만들기

Python 3 와 Pillow, fonttools, brotli 가 필요합니다.

```bash
pip install pillow fonttools brotli
python3 patch_site.py                                                   # build/build_site.py 생성
python3 -I build/build_site.py src index.html build/track.js            # 사이트용 홈페이지 → index.html
python3 -I build/build.py src 오세진_홈페이지_다운로드용.html             # 내려받기용(열람 기록·스팀 연동 없음)
python3 -I build/build_resume.py src resume.html build/track.js         # 입사지원서 (필요할 때만)
```

만든 `index.html` 을 저장소 맨 위 `index.html` 에 덮어쓰면 1분쯤 뒤 사이트에 반영됩니다.

## 내용 고치는 곳 (build/build.py)

- `profile = dict(...)` — 이름, 직무, 전화, 이메일
- `info = [...]` — 첫 화면 인적사항(생년월일, 주소, 학력, 병역)
- `projects = [...]` — 프로젝트 4개. `bg=` 배경 영상, `demo=` '프로젝트 영상' 버튼 영상, `intro`/`work` 상세 내용
- `letter = [...]` — 자기소개. 01 지원동기·02 직무 역량 모두 `secs=` 로 소제목 4개와 문단 번호를 묶습니다. 문단 글자 수 합이 1500자를 넘으면 `ab-long` 클래스가 붙어 넓은 화면에서 3단으로 배치됩니다.
- `games = [...]` — 게임 플레이 내역(장르, 엔딩, 10시간 이상, 플랫폼, 스팀 앱 번호)

## 영상 파일 (저장소 맨 위)

| 파일 | 원본 | 만든 방법 |
|---|---|---|
| `aftermath-bg.mp4` | 구글 드라이브 '시연 영상/aftermath-demo.mp4' | 4구간(53.3s·138s·164.4s·233s) 잘라 HUD 제거(crop 1440:580:240:190), 1280폭, 무음, 14초 반복 |
| `aftermath-demo-web.mp4` | 같은 원본 | 1280×720, crf 30, 소리 96k (19MB) |
| `cyberknight-bg.mp4` | 동영상 폴더 '2026-09-06 21-37-19.mp4'(언리얼 에디터 녹화) | 게임 화면만 crop 1088:612:196:140, 4구간, 무음, 18.6초 반복 |
| `cyberknight-demo.mp4` | 같은 원본 | crop 1440:612:200:140, 1280폭, crf 27, 소리 96k |

GitHub 웹 업로드는 파일당 25MB 제한이 있습니다.

## 연결된 서비스

- **Apps Script 웹 앱**(구글 시트 '포트폴리오 열람기록'): 열람 기록 저장, `?steam=1` 로 스팀 플레이 시간 제공.
  주소는 `config.js` 의 PF_LOG_URL. 코드를 고치면 Apps Script 에서 배포 관리 → 새 버전으로 다시 배포해야 반영됩니다.
  스크립트 속성 STEAM_API_KEY / STEAM_ID 는 Apps Script 에만 있습니다.
- **log.html**: 열람 기록 보기(비밀번호 필요).

## 남은 할 일

- 없음 (2026-12-03 직무 역량 반영 완료)
