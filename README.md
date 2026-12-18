# iPad Mini Dashboard

구형 아이패드 미니(iPad mini) Safari 환경에 맞춰 구성한 상시 거치형 웹 대시보드입니다.

## 주요 기능

- **스위스 Mondaine 스타일 아날로그 시계**: 브러시드 스틸 베젤, 화이트 다이얼, 블랙 바톤 핸드, 빨간 원형 초침 및 하단 디지털 시간 표시
- **캘린더 형태의 오늘 날짜**: 큰 오늘 날짜 표시 및 월간 미니 캘린더
- **현재 · 시간대별 · 주간 날씨**:
  - 현재 기온, 체감 온도, 습도, 풍속
  - 향후 12시간 시간대별 기온 및 강수 확률
  - 7일 주간 날씨 및 일교차 온도 바
- **현재 지역 자동 조회**:
  - 로컬 HTTP 접속으로 브라우저 GPS가 차단되는 구형 iPad Safari에서도 서버의 IP 기반 위치 조회(`ip-api.com`)로 현재 지역 날씨를 자동 제공
  - HTTPS/localhost 환경에서는 브라우저 GPS(`navigator.geolocation`) 우선 사용

## 기술 스택

- **Frontend**: Vue 3, Vite, `@vitejs/plugin-legacy` (`ios >= 10`, `safari >= 10` 하위 호환 번들)
- **Backend**: Python FastAPI, Uvicorn, httpx (Open-Meteo API 프록시 및 캐싱 + 정적 파일 서빙)

## 프로젝트 구조

```text
dash/
├── backend/
│   ├── main.py             # FastAPI 서버 (/api/health, /api/weather, 정적 파일 서빙)
│   ├── requirements.txt    # Python 의존성
│   └── test_main.py        # 백엔드 테스트
├── frontend/
│   ├── index.html          # iOS 전체 화면(홈 화면 추가) 메타 설정
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── App.vue
│       └── components/
│           ├── AnalogClock.vue
│           ├── CalendarCard.vue
│           ├── DailyForecast.vue
│           ├── HourlyForecast.vue
│           └── WeatherIcon.vue
└── README.md
```

## 설치 및 실행

### 1. 프론트엔드 빌드

```bash
cd frontend
npm install
npm run build
```

### 2. 백엔드 설정 및 실행

```bash
cd backend
uv venv .venv
uv pip install -r requirements.txt
.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
```

> 개발 모드에서는 별도 터미널에서 `cd frontend && npm run dev`를 실행하면 `/api` 요청이 FastAPI(`127.0.0.1:8000`)로 프록시됩니다.

### 3. 아이패드 미니에서 사용하기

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

## 테스트

```bash
cd backend
.venv/bin/pytest -v
```
