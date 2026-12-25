<template>
  <div class="hourly-card">
    <div class="section-title">시간대별 오늘 날씨</div>
    <div ref="listEl" class="hourly-list">
      <div
        v-for="(item, idx) in visibleItems"
        :key="item.time"
        class="hourly-item"
        :class="{ first: idx === 0 }"
      >
        <div class="h-time">{{ idx === 0 ? '지금' : item.hour }}</div>
        <WeatherIcon :type="item.icon" :size="24" class="h-icon" />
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
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue'
import WeatherIcon from './WeatherIcon.vue'

const props = defineProps({
  items: {
    type: Array,
    default: () => []
  }
})

// Each row is 46px tall with a 4px gap below it.
const ROW_STEP = 50
const DEFAULT_VISIBLE = 6

const listEl = ref(null)
const visibleCount = ref(DEFAULT_VISIBLE)

const visibleItems = computed(() => props.items.slice(0, visibleCount.value))

function updateVisibleCount() {
  const el = listEl.value
  if (!el) return
  const height = el.clientHeight
  if (!height) return
  visibleCount.value = Math.max(1, Math.floor(height / ROW_STEP))
}

onMounted(() => {
  nextTick(updateVisibleCount)
  if (typeof window !== 'undefined') {
    window.addEventListener('resize', updateVisibleCount)
    window.addEventListener('orientationchange', updateVisibleCount)
  }
})

onUnmounted(() => {
  if (typeof window !== 'undefined') {
    window.removeEventListener('resize', updateVisibleCount)
    window.removeEventListener('orientationchange', updateVisibleCount)
  }
})
</script>

<style scoped>
.hourly-card {
  background: #151b26;
  border: 1px solid #243044;
  border-radius: 20px;
  padding: 10px 10px 12px;
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
}

.section-title {
  font-size: 13px;
  font-weight: 700;
  color: #94a3b8;
  margin-bottom: 6px;
  letter-spacing: 0.3px;
  flex-shrink: 0;
  white-space: nowrap;
}

.hourly-list {
  flex: 1;
  min-height: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.hourly-item {
  flex: 0 0 auto;
  height: 46px;
  margin-bottom: 4px;
  background: #1b2434;
  border-radius: 12px;
  padding: 0 6px;
  display: flex;
  align-items: center;
}

.hourly-item.first {
  background: #1e3a5f;
  border: 1px solid #3b82f6;
}

.h-time {
  width: 36px;
  flex-shrink: 0;
  font-size: 14px;
  font-weight: 700;
  color: #cbd5e1;
  white-space: nowrap;
}

.h-icon {
  margin: 0 2px;
}

.h-temp {
  flex: 1;
  min-width: 0;
  text-align: right;
  font-size: 17px;
  font-weight: 700;
  color: #f8fafc;
  white-space: nowrap;
}

.h-precip {
  width: 30px;
  flex-shrink: 0;
  text-align: right;
  font-size: 13px;
  color: #38bdf8;
  font-weight: 600;
}

.h-precip .muted {
  color: #475569;
}
</style>
