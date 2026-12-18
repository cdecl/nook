<template>
  <div class="dashboard">
    <AnalogClock :now="now" class="clock-section" />

    <CalendarCard :now="now" class="calendar-section" />

    <div class="weather-top">
      <section class="current-card">
        <div class="current-left">
          <div class="location-row">
            <span class="loc-dot"></span>
            <span class="loc-name">{{ locationName }}</span>
            <span v-if="locationSourceLabel" class="loc-badge">{{ locationSourceLabel }}</span>
            <button
              class="refresh-icon-btn"
              :class="{ spinning: loading }"
              :disabled="loading"
              aria-label="날씨 새로고침"
              title="날씨 새로고침"
              @click="loadWeather(true)"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                <polyline points="23 4 23 10 17 10" />
                <polyline points="1 20 1 14 7 14" />
                <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15" />
              </svg>
            </button>
            <span class="updated-at" v-if="updatedLabel">{{ updatedLabel }}</span>
            <span class="error-msg" v-if="errorMsg">{{ errorMsg }}</span>
          </div>
          <div class="current-temp-row">
            <WeatherIcon :type="currentWeather.icon" :size="84" />
            <div class="current-temp-col">
              <span class="current-temp">
                {{ currentWeather.temp !== null ? `${currentWeather.temp}°` : '--°' }}
              </span>
              <span class="current-apparent">
                <span class="metric-label">체감</span>
                <span class="metric-value">{{ currentWeather.apparent_temp !== null ? `${currentWeather.apparent_temp}°` : '--' }}</span>
              </span>
            </div>
            <div class="current-meta">
              <div class="current-desc">{{ currentWeather.label }}</div>
              <div class="current-sub">
                <span class="metric">
                  <span class="metric-icon" role="img" aria-label="습도" title="습도">💧</span>
                  <span class="metric-value">{{ currentWeather.humidity !== null ? currentWeather.humidity : '--' }}</span>
                  <span class="metric-unit" v-if="currentWeather.humidity !== null">%</span>
                </span>
                <span class="metric">
                  <span class="metric-icon" role="img" aria-label="바람" title="바람">🌬️</span>
                  <span class="metric-value">{{ currentWeather.wind_speed !== null ? currentWeather.wind_speed : '--' }}</span>
                  <span class="metric-unit" v-if="currentWeather.wind_speed !== null">m/s</span>
                </span>
              </div>
            </div>
          </div>
        </div>
      </section>

      <HourlyForecast :items="weather.hourly" class="hourly-section" />
    </div>

    <DailyForecast :items="weather.daily" class="daily-section" />
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import AnalogClock from './components/AnalogClock.vue'
import CalendarCard from './components/CalendarCard.vue'
import HourlyForecast from './components/HourlyForecast.vue'
import DailyForecast from './components/DailyForecast.vue'
import WeatherIcon from './components/WeatherIcon.vue'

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
    label: '불러오는 중',
    icon: 'cloudy'
  },
  hourly: [],
  daily: []
})

const currentWeather = computed(() => weather.value.current || {})
const locationName = computed(() => (weather.value.location && weather.value.location.city) || '현재 위치')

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

let clockTimer = null
let weatherTimer = null

onMounted(() => {
  clockTimer = setInterval(() => {
    now.value = new Date()
  }, 1000)

  loadWeather(true)
  weatherTimer = setInterval(() => {
    loadWeather(false)
  }, 10 * 60 * 1000)
})

onUnmounted(() => {
  if (clockTimer) clearInterval(clockTimer)
  if (weatherTimer) clearInterval(weatherTimer)
})
</script>

<style scoped>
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
  flex-direction: column;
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
  flex: 6;
  min-height: 0;
  background: #151b26;
  border: 1px solid #243044;
  border-radius: 20px;
  padding: 12px 18px;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
}

.current-left {
  width: 100%;
}

.location-row {
  display: flex;
  align-items: center;
  margin-bottom: 6px;
}

.loc-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #3b82f6;
  margin-right: 8px;
}

.loc-name {
  font-size: 28px;
  font-weight: 700;
  color: #f8fafc;
}

.loc-badge {
  margin-left: 10px;
  font-size: 14px;
  font-weight: 600;
  color: #93c5fd;
  background: #1e3a5f;
  padding: 3px 10px;
  border-radius: 999px;
}

.current-temp-row {
  display: flex;
  align-items: center;
}

.current-temp-col {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin: 0 18px 0 12px;
  flex-shrink: 0;
}

.current-temp {
  font-size: 88px;
  line-height: 1;
  font-weight: 800;
  color: #ffffff;
  letter-spacing: -2px;
}

.current-apparent {
  display: inline-flex;
  align-items: baseline;
  gap: 5px;
  margin-top: 2px;
  line-height: 1;
  font-variant-numeric: tabular-nums;
}

.current-desc {
  font-size: 32px;
  line-height: 1.15;
  font-weight: 700;
  color: #f1f5f9;
}

.current-sub {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
  line-height: 1.15;
  font-variant-numeric: tabular-nums;
}

.metric {
  display: inline-flex;
  align-items: baseline;
  gap: 5px;
}

.metric-icon {
  font-size: 16px;
  line-height: 1;
  align-self: center;
  font-family: "Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji", sans-serif;
}

.metric-label {
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.01em;
  color: #a8b6c8;
}

.metric-value {
  font-size: 19px;
  font-weight: 700;
  color: #f1f5f9;
}

.metric-unit {
  font-size: 13px;
  font-weight: 600;
  color: #a8b6c8;
}

.current-apparent .metric-value {
  font-size: 18px;
}

.refresh-icon-btn {
  margin-left: 8px;
  width: 30px;
  height: 30px;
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
  margin-left: auto;
  font-size: 12px;
  color: #64748b;
}

.error-msg {
  margin-left: 8px;
  font-size: 12px;
  color: #f87171;
}

.hourly-section {
  flex: 4;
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
    margin-bottom: 14px;
  }

  .daily-section {
    flex: none;
  }
}
</style>
