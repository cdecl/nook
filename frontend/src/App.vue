<template>
  <div class="dashboard">
    <!-- Left Column: Analog Clock + Calendar Today -->
    <aside class="left-col">
      <AnalogClock :now="now" class="clock-section" />
      <CalendarCard :now="now" class="calendar-section" />
    </aside>

    <!-- Right Column: Current Weather + Hourly + Weekly -->
    <main class="right-col">
      <div class="weather-top">
        <section class="current-card">
          <div class="current-left">
            <div class="location-row">
              <span class="loc-dot"></span>
              <span class="loc-name">{{ locationName }}</span>
              <span v-if="locationSourceLabel" class="loc-badge">{{ locationSourceLabel }}</span>
            </div>
            <div class="current-temp-row">
              <WeatherIcon :type="currentWeather.icon" :size="84" />
              <span class="current-temp">
                {{ currentWeather.temp !== null ? `${currentWeather.temp}°` : '--°' }}
              </span>
              <div class="current-meta">
                <div class="current-desc">{{ currentWeather.label }}</div>
                <div class="current-sub">
                  체감 {{ currentWeather.apparent_temp !== null ? `${currentWeather.apparent_temp}°` : '--' }}
                  · 습도 {{ currentWeather.humidity !== null ? `${currentWeather.humidity}%` : '--' }}
                  · 바람 {{ currentWeather.wind_speed !== null ? `${currentWeather.wind_speed}m/s` : '--' }}
                </div>
              </div>
            </div>
          </div>

          <div class="current-right">
            <button class="refresh-btn" :disabled="loading" @click="loadWeather(true)">
              {{ loading ? '갱신 중...' : '새로고침' }}
            </button>
            <div class="updated-at" v-if="updatedLabel">{{ updatedLabel }}</div>
            <div class="error-msg" v-if="errorMsg">{{ errorMsg }}</div>
          </div>
        </section>

        <HourlyForecast :items="weather.hourly" class="hourly-section" />
      </div>

      <DailyForecast :items="weather.daily" class="daily-section" />
    </main>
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
    const resp = await fetch(url)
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
  display: flex;
  flex-direction: row;
  background: #0b0f17;
}

.left-col {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  margin-right: 16px;
}

.clock-section {
  flex: 1;
  min-height: 0;
  margin-bottom: 14px;
}

.calendar-section {
  flex: 1;
  min-height: 0;
}

.right-col {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.weather-top {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  margin-bottom: 14px;
}

.current-card {
  flex: 1;
  min-height: 0;
  background: #151b26;
  border: 1px solid #243044;
  border-radius: 20px;
  padding: 14px 20px;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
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

.current-temp {
  font-size: 88px;
  line-height: 1;
  font-weight: 800;
  color: #ffffff;
  margin: 0 18px 0 12px;
  letter-spacing: -2px;
}

.current-desc {
  font-size: 32px;
  line-height: 1.15;
  font-weight: 700;
  color: #e2e8f0;
}

.current-sub {
  margin-top: 6px;
  font-size: 18px;
  color: #94a3b8;
}

.current-right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.refresh-btn {
  background: #1e293b;
  color: #e2e8f0;
  border: 1px solid #334155;
  border-radius: 10px;
  padding: 7px 14px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.refresh-btn:active {
  background: #334155;
}

.updated-at {
  margin-top: 6px;
  font-size: 11px;
  color: #64748b;
}

.error-msg {
  margin-top: 4px;
  font-size: 11px;
  color: #f87171;
}

.hourly-section {
  flex: 1;
  min-height: 0;
}

.daily-section {
  flex: 1;
  min-height: 0;
}

/* Portrait mode support (e.g. 768x1024 iPad mini portrait) */
@media (max-width: 850px) {
  .dashboard {
    flex-direction: column;
    overflow-y: auto;
  }

  .left-col {
    flex: none;
    width: 100%;
    flex-direction: row;
    margin-right: 0;
    margin-bottom: 14px;
  }

  .clock-section {
    flex: 1;
    margin-bottom: 0;
    margin-right: 14px;
  }

  .calendar-section {
    flex: 1;
  }
}
</style>
