<template>
  <div class="clock-card">
    <span class="app-version">v{{ appVersion }}</span>
    <button
      type="button"
      class="mode-toggle-btn"
      :title="modeTitle"
      :aria-label="modeAriaLabel || modeTitle"
      @click="emit('cycle-mode')"
    >
      {{ modeLabel }}
    </button>
    <div class="clock-face-wrap">
      <svg viewBox="0 0 220 220" class="clock-svg" aria-label="스위스 몬데인 아날로그 시계">
        <defs>
          <linearGradient :id="gradientId" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#e2e8f0" />
            <stop offset="50%" stop-color="#94a3b8" />
            <stop offset="100%" stop-color="#cbd5e1" />
          </linearGradient>
        </defs>

        <!-- Brushed steel outer bezel & crisp white dial -->
        <circle
          cx="110"
          cy="110"
          r="105"
          fill="#fafafa"
          :stroke="`url(#${gradientId})`"
          stroke-width="6"
        />
        <circle
          cx="110"
          cy="110"
          r="101.5"
          fill="none"
          stroke="#cbd5e1"
          stroke-width="0.8"
        />

        <!-- 60 rectangular ticks (Mondaine SBB style: no numbers) -->
        <g v-for="tick in 60" :key="tick">
          <rect
            v-if="(tick - 1) % 5 === 0"
            x="107.2"
            y="13"
            width="5.6"
            height="19"
            fill="#111111"
            :transform="`rotate(${(tick - 1) * 6} 110 110)`"
          />
          <rect
            v-else
            x="108.9"
            y="13"
            width="2.2"
            height="8"
            fill="#111111"
            :transform="`rotate(${(tick - 1) * 6} 110 110)`"
          />
        </g>

        <!-- Mondaine dial signature -->
        <text
          x="110"
          y="63"
          text-anchor="middle"
          fill="#111111"
          font-size="8.5"
          font-weight="700"
          letter-spacing="1.6"
        >
          MONDAINE
        </text>

        <!-- Tiny minimalist cat icon under MONDAINE -->
        <g transform="translate(103, 67)" fill="#111111">
          <path d="M2,4 L2,0.5 L5,2.8 C5.9,2.5 8.1,2.5 9,2.8 L12,0.5 L12,4 C12.9,4.9 13.4,6.1 13.4,7.4 C13.4,10.2 10.6,12 7,12 C3.4,12 0.6,10.2 0.6,7.4 C0.6,6.1 1.1,4.9 2,4 Z" />
          <circle cx="4.8" cy="7.2" r="0.9" fill="#fafafa" />
          <circle cx="9.2" cy="7.2" r="0.9" fill="#fafafa" />
          <polygon points="6.2,8.6 7.8,8.6 7,9.5" fill="#dc2626" />
        </g>

        <!-- Hour hand (black tapered baton with counterweight) -->
        <polygon
          points="105.5,128 106.8,50 113.2,50 114.5,128"
          fill="#111111"
          :transform="`rotate(${hourAngle} 110 110)`"
        />

        <!-- Minute hand (long black tapered baton with counterweight) -->
        <polygon
          points="106.2,132 107.6,23 112.4,23 113.8,132"
          fill="#111111"
          :transform="`rotate(${minuteAngle} 110 110)`"
        />

        <!-- Iconic Mondaine red lollipop second hand -->
        <g :transform="`rotate(${secondAngle} 110 110)`">
          <line
            x1="110"
            y1="138"
            x2="110"
            y2="38"
            stroke="#dc2626"
            stroke-width="2.4"
          />
          <circle cx="110" cy="40" r="8.2" fill="#dc2626" />
          <circle cx="110" cy="110" r="4.8" fill="#dc2626" />
        </g>

        <!-- Subtle center pin -->
        <circle cx="110" cy="110" r="1.6" fill="#991b1b" />
      </svg>
    </div>

    <div class="digital-readout">
      <span class="ampm">{{ ampmText }}</span>
      <span class="digital-time">{{ digitalTime }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import pkg from '../../package.json'

const props = defineProps({
  now: {
    type: Date,
    required: true
  },
  modeLabel: {
    type: String,
    default: '기본'
  },
  modeTitle: {
    type: String,
    default: ''
  },
  modeAriaLabel: {
    type: String,
    default: ''
  },
  gradientId: {
    type: String,
    required: true
  }
})

const emit = defineEmits(['cycle-mode'])

const appVersion = pkg.version

const secondAngle = computed(() => props.now.getSeconds() * 6)
const minuteAngle = computed(
  () => props.now.getMinutes() * 6 + props.now.getSeconds() * 0.1
)
const hourAngle = computed(
  () => (props.now.getHours() % 12) * 30 + props.now.getMinutes() * 0.5
)

const ampmText = computed(() => (props.now.getHours() < 12 ? '오전' : '오후'))

const digitalTime = computed(() => {
  const h = props.now.getHours() % 12 || 12
  const m = String(props.now.getMinutes()).padStart(2, '0')
  return `${h}:${m}`
})
</script>

<style scoped>
.clock-card {
  position: relative;
  background: #151b26;
  border: 1px solid #243044;
  border-radius: 20px;
  padding: 10px 14px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.app-version {
  position: absolute;
  top: 10px;
  left: 14px;
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.4px;
  color: #64748b;
  font-variant-numeric: tabular-nums;
  line-height: 1;
  pointer-events: none;
  user-select: none;
}

.mode-toggle-btn {
  position: absolute;
  top: 6px;
  right: 14px;
  z-index: 2;
  height: 18px;
  padding: 0 7px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  appearance: none;
  -webkit-appearance: none;
  background: #1e293b;
  color: #cbd5e1;
  border: 1px solid #334155;
  border-radius: 999px;
  font-family: inherit;
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.2px;
  line-height: 1;
  cursor: pointer;
  -webkit-user-select: none;
  user-select: none;
  touch-action: manipulation;
}

.mode-toggle-btn::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 44px;
  height: 44px;
  -webkit-transform: translate(-50%, -50%);
  transform: translate(-50%, -50%);
}

.mode-toggle-btn:active {
  background: #334155;
  color: #f8fafc;
}

.clock-face-wrap {
  width: 100%;
  flex: 1;
  min-height: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.clock-svg {
  width: 94%;
  height: 94%;
  display: block;
}

.dial-num {
  fill: #94a3b8;
  font-size: 14px;
  font-weight: 700;
  text-anchor: middle;
}

.digital-readout {
  margin-top: 4px;
  flex-shrink: 0;
  display: flex;
  align-items: baseline;
}

.ampm {
  font-size: 13px;
  font-weight: 600;
  color: #94a3b8;
  margin-right: 6px;
}

.digital-time {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: 0.5px;
  color: #f8fafc;
  font-variant-numeric: tabular-nums;
}

.fullscreen-clock .digital-readout {
  margin-top: 8px;
}

.fullscreen-clock .ampm {
  font-size: 16px;
  margin-right: 8px;
}

.fullscreen-clock .digital-time {
  font-size: 32px;
}
</style>
