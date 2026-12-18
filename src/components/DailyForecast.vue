<template>
  <div class="daily-card">
    <div class="section-title">주간 날씨</div>
    <div class="daily-list">
      <div v-for="(day, idx) in items" :key="day.date" class="daily-row">
        <div class="d-day" :class="{ today: idx === 0, sun: isSunday(day.date), sat: isSaturday(day.date) }">
          {{ formatDay(day.date, idx) }}
        </div>
        <div class="d-icon">
          <WeatherIcon :type="day.icon" :size="32" />
          <span class="d-label">{{ day.label }}</span>
        </div>
        <div class="d-precip">
          <span v-if="day.precip_prob > 0">{{ day.precip_prob }}%</span>
        </div>
        <div class="d-temps">
          <span class="d-min">{{ day.temp_min !== null ? `${day.temp_min}°` : '--' }}</span>
          <div class="temp-bar-bg">
            <div class="temp-bar-fill" :style="barStyle(day)"></div>
          </div>
          <span class="d-max">{{ day.temp_max !== null ? `${day.temp_max}°` : '--' }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import WeatherIcon from './WeatherIcon.vue'

const props = defineProps({
  items: {
    type: Array,
    default: () => []
  }
})

const WEEKDAYS = ['일', '월', '화', '수', '목', '금', '토']

function parseLocalDate(dateStr) {
  const parts = String(dateStr).split('-')
  if (parts.length !== 3) return new Date()
  return new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]))
}

function formatDay(dateStr, idx) {
  if (idx === 0) return '오늘'
  if (idx === 1) return '내일'
  const d = parseLocalDate(dateStr)
  return `${WEEKDAYS[d.getDay()]} (${d.getMonth() + 1}/${d.getDate()})`
}

function isSunday(dateStr) {
  return parseLocalDate(dateStr).getDay() === 0
}

function isSaturday(dateStr) {
  return parseLocalDate(dateStr).getDay() === 6
}

const weekBounds = computed(() => {
  let min = Infinity
  let max = -Infinity
  for (let i = 0; i < props.items.length; i++) {
    const item = props.items[i]
    if (item.temp_min !== null && item.temp_min < min) min = item.temp_min
    if (item.temp_max !== null && item.temp_max > max) max = item.temp_max
  }
  if (min === Infinity || max === -Infinity || max <= min) {
    return { min: 0, span: 1 }
  }
  return { min, span: max - min }
})

function barStyle(day) {
  if (day.temp_min === null || day.temp_max === null) {
    return { left: '0%', width: '100%' }
  }
  const { min, span } = weekBounds.value
  const left = ((day.temp_min - min) / span) * 100
  const width = Math.max(8, ((day.temp_max - day.temp_min) / span) * 100)
  return {
    left: `${left}%`,
    width: `${width}%`
  }
}
</script>

<style scoped>
.daily-card {
  background: #151b26;
  border: 1px solid #243044;
  border-radius: 20px;
  padding: 12px 18px;
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.section-title {
  font-size: 15px;
  font-weight: 700;
  color: #94a3b8;
  margin-bottom: 6px;
  letter-spacing: 0.3px;
}

.daily-list {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  flex: 1;
}

.daily-row {
  display: flex;
  align-items: center;
  padding: 5px 0;
  border-bottom: 1px solid #1e293b;
}

.daily-row:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.d-day {
  width: 96px;
  font-size: 17px;
  font-weight: 700;
  color: #e2e8f0;
  flex-shrink: 0;
}

.d-day.today {
  color: #60a5fa;
  font-weight: 700;
}

.d-day.sun {
  color: #f87171;
}

.d-day.sat {
  color: #60a5fa;
}

.d-icon {
  display: flex;
  align-items: center;
  flex: 1;
  min-width: 0;
}

.d-label {
  margin-left: 10px;
  font-size: 16px;
  font-weight: 500;
  color: #cbd5e1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.d-precip {
  width: 44px;
  text-align: right;
  font-size: 14px;
  font-weight: 600;
  color: #38bdf8;
  margin-right: 12px;
}

.d-temps {
  display: flex;
  align-items: center;
  width: 176px;
  flex-shrink: 0;
}

.d-min,
.d-max {
  width: 38px;
  font-size: 17px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.d-min {
  text-align: right;
  color: #94a3b8;
  margin-right: 8px;
}

.d-max {
  text-align: left;
  color: #f8fafc;
  margin-left: 8px;
}

.temp-bar-bg {
  flex: 1;
  height: 8px;
  background: #0f172a;
  border-radius: 999px;
  position: relative;
  overflow: hidden;
}

.temp-bar-fill {
  position: absolute;
  top: 0;
  bottom: 0;
  border-radius: 999px;
  background: linear-gradient(90deg, #38bdf8, #f59e0b);
}
</style>
