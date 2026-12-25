# Pad Mini Dashboard

구형 패드(Pad) Safari 환경에 맞춰 구성한 상시 거치형 웹 대시보드입니다.

## 화면 미리보기

| 대시보드 모드 | 전체 시계 모드 |
| --- | --- |
| ![대시보드 모드](docs/screenshots/dashboard.jpg) | ![전체 시계 모드](docs/screenshots/full-clock.jpg) |

## 주요 기능

- **화면 모드 전환**: 시계 패널 우측 상단 버튼으로 `기본 → 자동` 모드를 전환하며, 300ms 슬라이딩 효과로 전환
  - **기본 모드**: 대시보드 화면 표시. 좌우 스와이프(마우스 드래그 포함)로 대시보드와 전체 시계 화면을 오갈 수 있음
  - **자동 모드**: 10초마다 대시보드와 전체 시계 화면을 번갈아 표시
  - 선택한 모드는 브라우저에 저장되어 새로고침 후에도 유지
- **스위스 Mondaine 스타일 아날로그 시계**: 브러시드 스틸 베젤, 화이트 다이얼, 블랙 바톤 핸드, 빨간 원형 초침 및 하단 디지털 시간 표시
- **스프링 달력 형태의 오늘 날짜**: 스프링 제본 달력 페이지(월·요일·큰 날짜)와 월간 미니 캘린더, 자정에 페이지가 넘어가는 전환 효과
- **현재 · 시간대별 · 주간 날씨**:
  - 현재 기온, 체감 온도, 날씨 상태, 습도, 풍향·풍속
  - 향후 12시간 시간대별 기온 및 강수 확률(현재 날씨 오른쪽에 화면 높이에 맞는 만큼만 세로 표시)
  - 7일 주간 날씨 및 일교차 온도 바
- **현재 지역 자동 조회**:
  - 로컬 HTTP 접속으로 브라우저 GPS가 차단되는 구형 iPad Safari에서도 서버의 IP 기반 위치 조회(`ip-api.com`)로 현재 지역 날씨를 자동 제공
  - HTTPS/localhost 환경에서는 브라우저 GPS(`navigator.geolocation`) 우선 사용
- **PWA · 자동 업데이트**:
  - 홈 화면에 추가하면 주소창 없는 standalone 앱으로 실행
  - 빌드마다 고유 `buildId`를 생성하고, 앱 시작·복귀·네트워크 복구 시 및 60초마다 새 버전을 확인해 자동 새로고침

## 기술 스택

- **Frontend**: Vue 3, Vite, `@vitejs/plugin-legacy` (`ios >= 10`, `safari >= 10` 하위 호환 번들)
- **Backend**: Python FastAPI, Uvicorn, httpx (Open-Meteo API 프록시 및 캐싱 + Vite 빌드 결과물 서빙)
- **Python 의존성 관리**: uv (`pyproject.toml`, `uv.lock`)
- **배포**: Vercel FastAPI 프레임워크 프리셋 (`app.frontend()`로 `dist/`를 CDN에 연결)

## 프로젝트 구조

프론트엔드와 백엔드를 분리하지 않고 하나의 앱 프로젝트로 관리합니다.

```text
nook-dash/
├── app/
│   ├── __init__.py
│   └── main.py             # FastAPI 앱 (/api/health, /api/weather, dist 서빙)
├── tests/
│   └── test_main.py        # 백엔드 테스트
├── src/                    # Vue 프론트엔드 소스
│   ├── App.vue
│   ├── main.js
│   ├── updateChecker.js    # 빌드 버전 확인 및 자동 새로고침
│   ├── style.css
│   └── components/
│       ├── AnalogClock.vue
│       ├── CalendarCard.vue
│       ├── DailyForecast.vue
│       ├── HourlyForecast.vue
│       └── WeatherIcon.vue
├── docs/screenshots/       # README 미리보기 이미지
├── public/                 # 아이콘, PWA manifest 등 정적 파일
├── scripts/
│   ├── dev.sh              # 로컬 개발 동시 실행 (Vite + FastAPI)
│   └── start.sh            # 프론트엔드 빌드 후 통합 실행
├── index.html              # iOS 전체 화면(홈 화면 추가) 메타 설정
├── package.json
├── package-lock.json
├── vite.config.js
├── pyproject.toml          # uv 프로젝트 설정
├── uv.lock
├── .python-version         # Python 3.14
├── vercel.json
└── README.md
```

## 설치 및 실행

### 1. 의존성 설치

`uv`와 Node.js/npm이 필요합니다.

```bash
uv sync
npm install
```

### 2. 개발 모드

프론트엔드(Vite, 포트 5173)와 API(FastAPI, 포트 8000)를 한 번에 실행합니다.
Vite 개발 서버의 `/api` 요청은 FastAPI로 프록시됩니다.

```bash
npm run dev:all    # 또는 ./scripts/dev.sh
```

각각 따로 실행하려면:

```bash
npm run dev
npm run dev:api
```

### 3. 통합 실행 (로컬 배포 형태)

프론트엔드를 빌드한 뒤 FastAPI가 `/api/*` 요청과 `dist/`의 프론트엔드를 함께 서빙합니다.

```bash
npm run serve      # 또는 ./scripts/start.sh
# PORT=9000 HOST=127.0.0.1 npm run serve 처럼 환경 변수로 포트/호스트 지정 가능
```

개별 실행:

```bash
npm run build
npm run start
```

### 4. 아이패드 미니에서 사용하기

1. 아이패드 미니 Safari에서 `http://<서버-로컬-IP>:8000` 접속
2. 공유 버튼 → **홈 화면에 추가** 선택 시 주소창 없는 전체 화면 대시보드로 실행

## 환경 변수 (선택)

위치 고정이나 캐시 주기 변경이 필요한 경우 실행 전 환경 변수를 지정할 수 있습니다.

| 변수명 | 설명 | 기본값 |
| --- | --- | --- |
| `DASH_LAT` | 고정 위도 | (미설정 시 IP 위치 사용) |
| `DASH_LON` | 고정 경도 | (미설정 시 IP 위치 사용) |
| `DASH_CITY` | 화면에 표시할 지역명 | `서울` |
| `WEATHER_CACHE_TTL` | 날씨 캐시 유지 시간(초) | `600` |
| `GEO_CACHE_TTL` | IP 위치 캐시 유지 시간(초) | `3600` |

## 캐시 및 자동 업데이트

- `/`, `/index.html`, `/manifest.webmanifest`, `/version.json`, `/api/*` 응답은 `Cache-Control: no-store`로 제공됩니다.
- 해시가 포함된 `/assets/*` 파일은 `public, max-age=31536000, immutable`로 캐시됩니다.
- 아이콘·파비콘은 하루 동안 캐시됩니다.
- 빌드 시 `dist/version.json`에 `buildId`가 생성되며, 클라이언트는 `src/updateChecker.js`에서 현재 빌드와 비교해 새 배포가 감지되면 페이지를 자동 새로고침합니다.
- FastAPI 직접 실행과 Vercel 배포에 동일한 캐시 정책을 적용합니다.

## 테스트

```bash
uv run pytest -v
```

프론트엔드 서빙 및 캐시 헤더 테스트는 `npm run build`로 `dist/`가 생성되어 있을 때 실행됩니다.

## Vercel 배포

`vercel.json`에서 FastAPI 프레임워크 프리셋을 사용하도록 설정되어 있습니다.

- Python 의존성은 루트 `pyproject.toml`과 `uv.lock`을 기준으로 설치됩니다.
- 빌드 명령(`npm ci --include=dev && npm run build`)이 `dist/`를 생성합니다.
- `app/main.py`의 `app.frontend("/", directory="dist")`가 API 라우트를 우선 처리하고, 프론트엔드 빌드 산출물을 Vercel CDN과 SPA fallback으로 제공합니다.
