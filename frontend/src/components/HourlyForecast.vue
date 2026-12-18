<template>
  <div class="hourly-card">
    <div class="section-title">시간대별 오늘 날씨</div>
    <div class="hourly-strip">
      <div
        v-for="(item, idx) in items"
        :key="item.time"
        class="hourly-item"
        :class="{ first: idx === 0 }"
      >
        <div class="h-time">{{ idx === 0 ? '지금' : item.hour }}</div>
        <WeatherIcon :type="item.icon" :size="28" />
        <div class="h-temp">{{ item.temp !== null ? `${item.temp}°` : '--' }}</div>
        <div class="h-precip">
          <span v-if="item.precip_prob > 0">{{ item.precip_prob }}%</span>
          <span v-else class="muted">-</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import WeatherIcon from './WeatherIcon.vue'

defineProps({
  items: {
    type: Array,
    default: () => []
  }
})
</script>

<style scoped>
.hourly-card {
  background: #151b26;
  border: 1px solid #243044;
  border-radius: 20px;
  padding: 12px 16px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.section-title {
  font-size: 13px;
  font-weight: 700;
  color: #94a3b8;
  margin-bottom: 10px;
  letter-spacing: 0.3px;
}

.hourly-strip {
  display: flex;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  padding-bottom: 2px;
}

.hourly-item {
  flex: 0 0 auto;
  width: 66px;
  background: #1b2434;
  border-radius: 14px;
  padding: 10px 6px;
  margin-right: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-between;
}

.hourly-item:last-child {
  margin-right: 0;
}

.hourly-item.first {
  background: #1e3a5f;
  border: 1px solid #3b82f6;
}

.h-time {
  font-size: 12px;
  font-weight: 600;
  color: #cbd5e1;
  margin-bottom: 6px;
}

.h-temp {
  font-size: 16px;
  font-weight: 700;
  color: #f8fafc;
  margin-top: 6px;
}

.h-precip {
  font-size: 11px;
  color: #38bdf8;
  font-weight: 600;
  margin-top: 2px;
}

.h-precip .muted {
  color: #475569;
}
</style>
