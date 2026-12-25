<template>
  <div
    class="view-shell"
    @touchstart="onSwipeStart"
    @touchmove="onSwipeMove"
    @touchend="onSwipeEnd"
    @touchcancel="onSwipeCancel"
    @mousedown="onMouseSwipeStart"
    @click.capture="onClickCapture"
  >
    <div class="view-track" :class="{ 'show-clock-view': showClockView }">
      <div class="view-panel dashboard-view" :aria-hidden="showClockView ? 'true' : 'false'">
        <div class="dashboard">
          <AnalogClock
            :now="now"
            :mode-label="modeLabel"
            :mode-title="modeTitle"
            :mode-aria-label="modeAriaLabel"
            gradient-id="mondaineBezelDashboard"
            class="clock-section"
            @cycle-mode="cycleMode"
          />

          <CalendarCard :now="now" class="calendar-section" />

    <div class="weather-top">
      <section class="current-card">
        <div class="location-row">
          <span class="loc-dot"></span>
          <span class="loc-name">{{ locationName }}</span>
          <button
            class="refresh-icon-btn"
            :class="{ spinning: loading }"
            :disabled="loading"
            aria-label="날씨 새로고침"
            title="날씨 새로고침"
            @click="loadWeather(true)"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="23 4 23 10 17 10" />
              <polyline points="1 20 1 14 7 14" />
              <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15" />
            </svg>
          </button>
        </div>
        <div class="location-meta" v-if="locationSourceLabel || updatedLabel || errorMsg">
          <span v-if="locationSourceLabel" class="loc-badge">{{ locationSourceLabel }}</span>
          <span class="updated-at" v-if="updatedLabel">{{ updatedLabel }}</span>
          <span class="error-msg" v-if="errorMsg">{{ errorMsg }}</span>
        </div>
        <div class="current-body">
          <div class="current-temp-row">
            <WeatherIcon :type="currentWeather.icon" :size="100" />
            <div class="current-temp-col">
              <span class="current-temp" :class="{ compact: tempCompact }">
                {{ tempText }}
              </span>
              <span class="current-apparent">
                <span class="metric-label">체감</span>
                <span class="metric-value">{{ currentWeather.apparent_temp !== null ? `${currentWeather.apparent_temp}°` : '--' }}</span>
              </span>
            </div>
          </div>
          <div class="current-desc">{{ currentWeather.label }}</div>
          <div class="current-metrics">
            <div class="metric">
              <span class="metric-icon" role="img" aria-label="습도" title="습도">💧</span>
              <span class="metric-label">습도</span>
              <span class="metric-value">{{ currentWeather.humidity !== null ? currentWeather.humidity : '--' }}</span>
              <span class="metric-unit" v-if="currentWeather.humidity !== null">%</span>
            </div>
            <div class="metric">
              <span class="metric-icon" role="img" aria-label="풍향" title="풍향">🌬️</span>
              <span class="metric-label">풍향</span>
              <span class="metric-value">{{ windDirectionLabel || '--' }}</span>
              <span class="metric-unit" v-if="currentWeather.wind_speed !== null && currentWeather.wind_speed !== undefined">{{ currentWeather.wind_speed }} m/s</span>
            </div>
          </div>
        </div>
      </section>

      <HourlyForecast :items="weather.hourly" class="hourly-section" />
    </div>

          <DailyForecast :items="weather.daily" class="daily-section" />
        </div>
      </div>

      <div class="view-panel clock-view" :aria-hidden="showClockView ? 'false' : 'true'">
        <AnalogClock
          :now="now"
          :mode-label="modeLabel"
          :mode-title="modeTitle"
          :mode-aria-label="modeAriaLabel"
          gradient-id="mondaineBezelFull"
          class="fullscreen-clock"
          @cycle-mode="cycleMode"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import AnalogClock from './components/AnalogClock.vue'
import CalendarCard from './components/CalendarCard.vue'
import HourlyForecast from './components/HourlyForecast.vue'
import DailyForecast from './components/DailyForecast.vue'
import WeatherIcon from './components/WeatherIcon.vue'
import { startUpdateChecker } from './updateChecker'

const MODE_ORDER = ['dashboard', 'auto']
const MODE_STORAGE_KEY = 'nook-dash:clock-view-mode'
const AUTO_SWITCH_MS = 10 * 1000
const SWIPE_MIN_DISTANCE = 50
const SWIPE_DIRECTION_RATIO = 1.5
const LEGACY_MODES = { full: 'dashboard' }
const MODE_DETAILS = {
  dashboard: {
    label: '기본',
    title: '화면 모드: 기본 · 좌우로 밀어 전체 시계 · 클릭하면 자동 모드'
  },
  auto: {
    label: '자동',
    title: '화면 모드: 자동 전환 · 10초마다 전체/대시보드 · 클릭하면 기본 모드'
  }
}

function normalizeMode(value) {
  if (MODE_ORDER.indexOf(value) !== -1) {
    return value
  }
  if (LEGACY_MODES[value]) {
    return LEGACY_MODES[value]
  }
  return null
}

function loadInitialMode() {
  try {
    if (typeof window !== 'undefined' && window.localStorage) {
      const saved = normalizeMode(window.localStorage.getItem(MODE_STORAGE_KEY))
      if (saved) {
        return saved
      }
    }
  } catch (err) {
    // localStorage may be unavailable (e.g. private browsing on old Safari)
  }
  return 'dashboard'
}

function saveMode(value) {
  try {
    if (typeof window !== 'undefined' && window.localStorage) {
      window.localStorage.setItem(MODE_STORAGE_KEY, value)
    }
  } catch (err) {
    // Ignore storage failures; the selected mode still works for this session
  }
}

const mode = ref(loadInitialMode())
const basicShowsClock = ref(false)
const autoShowsClock = ref(false)

const showClockView = computed(() => {
  if (mode.value === 'dashboard') {
    return basicShowsClock.value
  }
  return mode.value === 'auto' && autoShowsClock.value
})

const modeLabel = computed(() => MODE_DETAILS[mode.value].label)
const modeTitle = computed(() => MODE_DETAILS[mode.value].title)
const modeAriaLabel = computed(() => modeTitle.value)

let clockTimer = null
let weatherTimer = null
let autoTimer = null
let stopUpdateChecker = null

function stopAutoTimer() {
  if (autoTimer !== null) {
    clearInterval(autoTimer)
    autoTimer = null
  }
}

function startAutoTimer() {
  stopAutoTimer()
  autoTimer = setInterval(() => {
    autoShowsClock.value = !autoShowsClock.value
  }, AUTO_SWITCH_MS)
}

function setMode(nextMode, holdCurrentView = false) {
  const clockVisibleBefore = showClockView.value
  stopAutoTimer()
  mode.value = nextMode
  basicShowsClock.value = false

  if (nextMode === 'auto') {
    autoShowsClock.value = holdCurrentView ? clockVisibleBefore : false
    startAutoTimer()
  } else {
    autoShowsClock.value = false
  }

  saveMode(nextMode)
}

function cycleMode() {
  const nextMode = mode.value === 'dashboard' ? 'auto' : 'dashboard'
  setMode(nextMode, nextMode === 'auto')
}

const swipeState = {
  tracking: false,
  source: '',
  startX: 0,
  startY: 0,
  moved: false
}
let suppressClickUntil = 0

function cancelSwipe() {
  swipeState.tracking = false
  swipeState.moved = false
  swipeState.source = ''
}

function beginSwipe(x, y, source) {
  if (mode.value !== 'dashboard') {
    cancelSwipe()
    return false
  }
  swipeState.tracking = true
  swipeState.source = source
  swipeState.startX = x
  swipeState.startY = y
  swipeState.moved = false
  return true
}

function moveSwipe(x, y, event) {
  if (!swipeState.tracking) return
  const dx = x - swipeState.startX
  const dy = y - swipeState.startY

  if (Math.abs(dy) > Math.abs(dx)) {
    if (Math.abs(dy) > 10) {
      swipeState.tracking = false
    }
    return
  }
  if (Math.abs(dx) > 10) {
    swipeState.moved = true
    if (event && event.cancelable) {
      event.preventDefault()
    }
  }
}

function endSwipe(x, y) {
  if (!swipeState.tracking) return
  const dx = x - swipeState.startX
  const dy = y - swipeState.startY
  const wasMouse = swipeState.source === 'mouse'
  const moved = swipeState.moved
  cancelSwipe()

  if (mode.value !== 'dashboard') return
  if (Math.abs(dx) < SWIPE_MIN_DISTANCE) return
  if (Math.abs(dx) < Math.abs(dy) * SWIPE_DIRECTION_RATIO) return

  if (dx < 0) {
    basicShowsClock.value = true
  } else {
    basicShowsClock.value = false
  }

  if (wasMouse && moved) {
    suppressClickUntil = Date.now() + 400
  }
}

function onSwipeStart(event) {
  if (event.touches.length !== 1) {
    cancelSwipe()
    return
  }
  const touch = event.touches[0]
  beginSwipe(touch.clientX, touch.clientY, 'touch')
}

function onSwipeMove(event) {
  if (!swipeState.tracking || swipeState.source !== 'touch') return
  const touch = event.touches[0]
  if (!touch) return
  moveSwipe(touch.clientX, touch.clientY, event)
}

function onSwipeEnd(event) {
  if (swipeState.source !== 'touch') return
  const touch = event.changedTouches[0]
  if (!touch) {
    cancelSwipe()
    return
  }
  endSwipe(touch.clientX, touch.clientY)
}

function onSwipeCancel() {
  if (swipeState.source === 'touch') {
    cancelSwipe()
  }
}

function onMouseSwipeStart(event) {
  if (event.button !== 0) return
  const target = event.target
  if (target && target.closest && target.closest('button, a, input, select, textarea')) {
    return
  }
  if (!beginSwipe(event.clientX, event.clientY, 'mouse')) {
    return
  }
  event.preventDefault()
  if (typeof window !== 'undefined') {
    window.addEventListener('mousemove', onMouseSwipeMove)
    window.addEventListener('mouseup', onMouseSwipeEnd)
  }
}

function onMouseSwipeMove(event) {
  if (swipeState.source !== 'mouse') return
  moveSwipe(event.clientX, event.clientY, event)
}

function onMouseSwipeEnd(event) {
  if (typeof window !== 'undefined') {
    window.removeEventListener('mousemove', onMouseSwipeMove)
    window.removeEventListener('mouseup', onMouseSwipeEnd)
  }
  if (swipeState.source !== 'mouse') return
  endSwipe(event.clientX, event.clientY)
}

function onClickCapture(event) {
  if (Date.now() < suppressClickUntil) {
    event.stopPropagation()
    event.preventDefault()
  }
}

const now = ref(new Date())
const loading = ref(false)
const errorMsg = ref('')
const coords = ref(null)

const weather = ref({
  location: { city: '위치 확인 중...', source: '' },
  updated_at: '',
  current: {
    temp: null,
    apparent_temp: null,
    humidity: null,
    wind_speed: null,
    wind_direction: null,
    label: '불러오는 중',
    icon: 'cloudy'
  },
  hourly: [],
  daily: []
})

const currentWeather = computed(() => weather.value.current || {})
const locationName = computed(() => (weather.value.location && weather.value.location.city) || '현재 위치')
const tempText = computed(() => (
  currentWeather.value.temp !== null && currentWeather.value.temp !== undefined
    ? `${currentWeather.value.temp}°`
    : '--°'
))
const tempCompact = computed(() => tempText.value.length >= 4)

const WIND_DIRECTIONS = ['북', '북동', '동', '남동', '남', '남서', '서', '북서']
const windDirectionLabel = computed(() => {
  const deg = currentWeather.value.wind_direction
  if (deg === null || deg === undefined) return ''
  const numeric = Number(deg)
  if (!Number.isFinite(numeric)) return ''
  const idx = ((Math.round(numeric / 45) % 8) + 8) % 8
  return WIND_DIRECTIONS[idx]
})

const locationSourceLabel = computed(() => {
  const src = weather.value.location && weather.value.location.source
  if (src === 'gps') return 'GPS'
  if (src === 'ip') return 'IP 지역'
  if (src === 'env') return '고정 위치'
  return ''
})

const updatedLabel = computed(() => {
  if (!weather.value.updated_at) return ''
  const t = weather.value.updated_at.slice(11, 16)
  return `업데이트 ${t}`
})

async function fetchWeather(lat = null, lon = null) {
  loading.value = true
  errorMsg.value = ''
  try {
    let url = '/api/weather'
    if (lat !== null && lon !== null) {
      url += `?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}`
    }
    const resp = await fetch(url, { cache: 'no-store' })
    if (!resp.ok) {
      throw new Error(`HTTP ${resp.status}`)
    }
    const data = await resp.json()
    weather.value = data
  } catch (err) {
    errorMsg.value = '날씨 정보를 가져오지 못했습니다.'
  } finally {
    loading.value = false
  }
}

function tryBrowserGeolocation() {
  return new Promise((resolve) => {
    if (typeof navigator === 'undefined' || !navigator.geolocation) {
      resolve(null)
      return
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        resolve({
          lat: pos.coords.latitude,
          lon: pos.coords.longitude
        })
      },
      () => resolve(null),
      { enableHighAccuracy: false, timeout: 3000, maximumAge: 600000 }
    )
  })
}

async function loadWeather(forceGeoCheck = false) {
  if (forceGeoCheck || !coords.value) {
    const geo = await tryBrowserGeolocation()
    if (geo) {
      coords.value = geo
    }
  }
  if (coords.value) {
    await fetchWeather(coords.value.lat, coords.value.lon)
  } else {
    await fetchWeather()
  }
}

onMounted(() => {
  clockTimer = setInterval(() => {
    now.value = new Date()
  }, 1000)

  if (mode.value === 'auto') {
    startAutoTimer()
  }

  loadWeather(true)
  weatherTimer = setInterval(() => {
    loadWeather(false)
  }, 10 * 60 * 1000)

  stopUpdateChecker = startUpdateChecker(__APP_BUILD_ID__)
})

onUnmounted(() => {
  if (clockTimer) clearInterval(clockTimer)
  if (weatherTimer) clearInterval(weatherTimer)
  stopAutoTimer()
  if (typeof window !== 'undefined') {
    window.removeEventListener('mousemove', onMouseSwipeMove)
    window.removeEventListener('mouseup', onMouseSwipeEnd)
  }
  if (stopUpdateChecker) stopUpdateChecker()
})
</script>

<style scoped>
.view-shell {
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: #0b0f17;
  -webkit-user-select: none;
  user-select: none;
  touch-action: pan-y;
}

.view-track {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: #0b0f17;
}

.view-panel {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: #0b0f17;
  -webkit-transition: -webkit-transform 300ms cubic-bezier(0.22, 0.61, 0.36, 1), visibility 0s linear 0s;
  transition: transform 300ms cubic-bezier(0.22, 0.61, 0.36, 1), visibility 0s linear 0s;
}

.dashboard-view {
  visibility: visible;
  pointer-events: auto;
  -webkit-transform: translate3d(0, 0, 0);
  transform: translate3d(0, 0, 0);
}

.clock-view {
  display: flex;
  flex-direction: column;
  visibility: hidden;
  pointer-events: none;
  padding: 16px;
  -webkit-transform: translate3d(100%, 0, 0);
  transform: translate3d(100%, 0, 0);
  -webkit-transition: -webkit-transform 300ms cubic-bezier(0.22, 0.61, 0.36, 1), visibility 0s linear 300ms;
  transition: transform 300ms cubic-bezier(0.22, 0.61, 0.36, 1), visibility 0s linear 300ms;
}

.fullscreen-clock {
  flex: 1;
  width: 100%;
  min-width: 0;
  min-height: 0;
}

.view-track.show-clock-view .dashboard-view {
  visibility: hidden;
  pointer-events: none;
  -webkit-transform: translate3d(-100%, 0, 0);
  transform: translate3d(-100%, 0, 0);
  -webkit-transition: -webkit-transform 300ms cubic-bezier(0.22, 0.61, 0.36, 1), visibility 0s linear 300ms;
  transition: transform 300ms cubic-bezier(0.22, 0.61, 0.36, 1), visibility 0s linear 300ms;
}

.view-track.show-clock-view .clock-view {
  visibility: visible;
  pointer-events: auto;
  -webkit-transform: translate3d(0, 0, 0);
  transform: translate3d(0, 0, 0);
  -webkit-transition: -webkit-transform 300ms cubic-bezier(0.22, 0.61, 0.36, 1), visibility 0s linear 0s;
  transition: transform 300ms cubic-bezier(0.22, 0.61, 0.36, 1), visibility 0s linear 0s;
}

.dashboard {
  width: 100%;
  height: 100%;
  padding: 16px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr;
  grid-gap: 14px 16px;
  background: #0b0f17;
}

.clock-section {
  grid-column: 1;
  grid-row: 1;
  min-width: 0;
  min-height: 0;
}

.weather-top {
  grid-column: 2;
  grid-row: 1;
  min-width: 0;
  min-height: 0;
  display: flex;
  flex-direction: row;
  align-items: stretch;
}

.calendar-section {
  grid-column: 1;
  grid-row: 2;
  min-width: 0;
  min-height: 0;
}

.daily-section {
  grid-column: 2;
  grid-row: 2;
  min-width: 0;
  min-height: 0;
}

.current-card {
  flex: 1;
  min-width: 0;
  min-height: 0;
  margin-right: 12px;
  background: #151b26;
  border: 1px solid #243044;
  border-radius: 20px;
  padding: 12px 14px 14px;
  display: flex;
  flex-direction: column;
}

.location-row {
  display: flex;
  align-items: center;
  min-width: 0;
  flex-shrink: 0;
}

.loc-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #3b82f6;
  margin-right: 6px;
  flex-shrink: 0;
}

.loc-name {
  font-size: 28px;
  font-weight: 700;
  color: #f8fafc;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.location-meta {
  display: flex;
  align-items: center;
  min-width: 0;
  margin-top: 4px;
  padding-left: 14px;
  flex-shrink: 0;
}

.loc-badge {
  font-size: 12px;
  font-weight: 600;
  color: #93c5fd;
  background: #1e3a5f;
  padding: 2px 8px;
  border-radius: 999px;
  flex-shrink: 0;
  white-space: nowrap;
}

.current-body {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 100%;
}

.current-temp-row {
  display: flex;
  align-items: center;
  justify-content: center;
}

.current-temp-col {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-left: 8px;
  flex-shrink: 0;
}

.current-temp {
  font-size: 114px;
  line-height: 1;
  font-weight: 800;
  color: #ffffff;
  letter-spacing: -4px;
}

.current-temp.compact {
  font-size: 98px;
  letter-spacing: -5px;
}

.current-apparent {
  display: inline-flex;
  align-items: baseline;
  margin-top: 4px;
  line-height: 1;
  font-variant-numeric: tabular-nums;
}

.current-apparent .metric-label {
  margin-right: 5px;
  font-size: 18px;
}

.current-desc {
  margin-top: 6px;
  font-size: 44px;
  line-height: 1.15;
  font-weight: 700;
  color: #f1f5f9;
  text-align: center;
}

.current-metrics {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  line-height: 1.2;
  font-variant-numeric: tabular-nums;
}

.metric {
  display: inline-flex;
  align-items: baseline;
  margin-top: 4px;
  white-space: nowrap;
}

.current-metrics .metric-icon {
  font-size: 22px;
  margin-right: 6px;
}

.current-metrics .metric-label {
  font-size: 21px;
  font-weight: 700;
}

.current-metrics .metric-value {
  font-size: 27px;
}

.current-metrics .metric-unit {
  font-size: 18px;
}

.metric:first-child {
  margin-top: 0;
}

.metric-icon {
  font-size: 18px;
  line-height: 1;
  align-self: center;
  margin-right: 5px;
  font-family: "Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji", sans-serif;
}

.metric-label {
  font-size: 17px;
  font-weight: 600;
  letter-spacing: 0.01em;
  color: #a8b6c8;
  margin-right: 6px;
}

.metric-value {
  font-size: 22px;
  font-weight: 700;
  color: #f1f5f9;
}

.metric-unit {
  margin-left: 4px;
  font-size: 15px;
  font-weight: 600;
  color: #a8b6c8;
}

.current-apparent .metric-value {
  font-size: 24px;
}

.refresh-icon-btn {
  margin-left: auto;
  width: 26px;
  height: 26px;
  background: #1e293b;
  color: #cbd5e1;
  border: 1px solid #334155;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
}

.refresh-icon-btn:active {
  background: #334155;
}

.refresh-icon-btn.spinning svg {
  animation: spin 0.9s linear infinite;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.updated-at {
  margin-left: 8px;
  font-size: 12px;
  color: #64748b;
  white-space: nowrap;
  flex-shrink: 0;
}

.error-msg {
  margin-left: 4px;
  font-size: 11px;
  color: #f87171;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.hourly-section {
  flex: 0 0 33%;
  min-width: 0;
  min-height: 0;
}

/* Portrait / narrow mode: stack vertically in order: Clock -> Calendar -> Today Weather -> Weekly Weather */
@media (max-width: 850px) {
  .dashboard {
    display: flex;
    flex-direction: column;
    overflow-y: auto;
    -webkit-overflow-scrolling: touch;
  }

  .clock-section {
    flex: none;
    height: 320px;
    margin-bottom: 14px;
  }

  .calendar-section {
    flex: none;
    height: 320px;
    margin-bottom: 14px;
  }

  .weather-top {
    flex: none;
    height: 360px;
    margin-bottom: 14px;
  }

  .daily-section {
    flex: none;
  }
}

@media (max-width: 560px) {
  .weather-top {
    flex-direction: column;
    height: auto;
  }

  .current-card {
    margin-right: 0;
    margin-bottom: 12px;
    min-height: 320px;
  }

  .hourly-section {
    flex: none;
    height: 320px;
  }
}
</style>
