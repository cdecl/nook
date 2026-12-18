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
        <WeatherIcon :type="item.icon" :size="26" />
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
  padding: 8px 12px;
  display: flex;
  flex-direction: column;
}

.section-title {
  font-size: 13px;
  font-weight: 700;
  color: #94a3b8;
  margin-bottom: 6px;
  letter-spacing: 0.3px;
  flex-shrink: 0;
}

.hourly-strip {
  flex: 1;
  min-height: 0;
  display: flex;
  align-items: stretch;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

.hourly-item {
  flex: 0 0 auto;
  width: 76px;
  background: #1b2434;
  border-radius: 14px;
  padding: 5px 6px;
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
  font-size: 15px;
  font-weight: 700;
  color: #cbd5e1;
}

.h-temp {
  font-size: 18px;
  font-weight: 800;
  color: #f8fafc;
}

.h-precip {
  font-size: 13px;
  color: #38bdf8;
  font-weight: 600;
}

.h-precip .muted {
  color: #475569;
}
</style>
