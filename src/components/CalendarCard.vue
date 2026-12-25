<template>
  <div class="calendar-card">
    <!-- Classic tear-off / desk calendar header -->
    <div class="cal-header">
      <span class="cal-year-month">{{ year }}년 {{ month }}월</span>
      <span class="cal-weekday-pill" :class="{ weekend: isSunday, sat: isSaturday }">
        {{ weekdayKo }}
      </span>
    </div>

    <div class="cal-body">
      <!-- Spiral-bound today calendar page -->
      <div class="today-hero">
        <div class="flip-cal">
          <div class="flip-rings" aria-hidden="true">
            <span v-for="n in 8" :key="n" class="ring"></span>
          </div>
          <Transition name="page-turn">
            <div class="flip-page" :key="dateKey">
              <div class="page-header">{{ year }}년 {{ month }}월</div>
              <div class="page-body">
                <div class="page-weekday" :class="{ sunday: isSunday, sat: isSaturday }">
                  {{ weekdayKo }}
                </div>
                <div class="page-day" :class="{ sunday: isSunday, sat: isSaturday }">
                  {{ day }}
                </div>
                <div class="page-sub">{{ month }}/{{ day }} ({{ weekdayShort }})</div>
              </div>
            </div>
          </Transition>
        </div>
      </div>

      <!-- Mini Month Grid -->
      <div class="mini-grid-wrap">
        <div class="mini-weekdays">
          <span
            v-for="(wd, idx) in weekdayHeaders"
            :key="wd"
            class="mini-wd"
            :class="{ sun: idx === 0, sat: idx === 6 }"
          >
            {{ wd }}
          </span>
        </div>
        <div class="mini-days">
          <div v-for="(week, wIdx) in weekRows" :key="wIdx" class="mini-week-row">
            <span
              v-for="(cell, cIdx) in week"
              :key="cIdx"
              class="mini-day"
              :class="{
                empty: !cell.day,
                today: cell.isToday,
                sun: cell.col === 0 && cell.day,
                sat: cell.col === 6 && cell.day
              }"
            >
              {{ cell.day || '' }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  now: {
    type: Date,
    required: true
  }
})

const WEEKDAYS_KO = ['일요일', '월요일', '화요일', '수요일', '목요일', '금요일', '토요일']
const WEEKDAYS_SHORT = ['일', '월', '화', '수', '목', '금', '토']
const weekdayHeaders = WEEKDAYS_SHORT

const year = computed(() => props.now.getFullYear())
const month = computed(() => props.now.getMonth() + 1)
const day = computed(() => props.now.getDate())
const dayOfWeek = computed(() => props.now.getDay())
const weekdayKo = computed(() => WEEKDAYS_KO[dayOfWeek.value])
const weekdayShort = computed(() => WEEKDAYS_SHORT[dayOfWeek.value])
const isSunday = computed(() => dayOfWeek.value === 0)
const isSaturday = computed(() => dayOfWeek.value === 6)
const dateKey = computed(() => `${year.value}-${month.value}-${day.value}`)

const calendarCells = computed(() => {
  const y = year.value
  const m = props.now.getMonth()
  const firstDow = new Date(y, m, 1).getDay()
  const daysInMonth = new Date(y, m + 1, 0).getDate()
  const todayDate = day.value

  const cells = []
  for (let i = 0; i < firstDow; i++) {
    cells.push({ day: null, col: i % 7, isToday: false })
  }
  for (let d = 1; d <= daysInMonth; d++) {
    const idx = firstDow + d - 1
    cells.push({
      day: d,
      col: idx % 7,
      isToday: d === todayDate
    })
  }
  while (cells.length % 7 !== 0) {
    cells.push({ day: null, col: cells.length % 7, isToday: false })
  }
  return cells
})

const weekRows = computed(() => {
  const rows = []
  for (let i = 0; i < calendarCells.value.length; i += 7) {
    rows.push(calendarCells.value.slice(i, i + 7))
  }
  return rows
})
</script>

<style scoped>
.calendar-card {
  background: #151b26;
  border: 1px solid #243044;
  border-radius: 20px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.cal-header {
  background: #dc2626;
  padding: 10px 18px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
}

.cal-year-month {
  font-size: 20px;
  font-weight: 700;
  color: #ffffff;
}

.cal-weekday-pill {
  background: rgba(0, 0, 0, 0.25);
  color: #ffffff;
  font-size: 15px;
  font-weight: 600;
  padding: 3px 12px;
  border-radius: 999px;
}

.cal-body {
  padding: 12px 16px;
  display: flex;
  flex-direction: row;
  align-items: stretch;
  justify-content: space-between;
  flex: 1;
  min-height: 0;
}

/* Spiral-bound today page */
.today-hero {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding-right: 14px;
}

.flip-cal {
  position: relative;
  width: 100%;
  max-width: 186px;
  height: 234px;
  margin-top: 8px;
  perspective: 900px;
}

/* Stacked sheets peeking out underneath the current page */
.flip-cal::before,
.flip-cal::after {
  content: '';
  position: absolute;
  border-radius: 14px;
}

.flip-cal::before {
  z-index: 1;
  top: 4px;
  right: -4px;
  bottom: -5px;
  left: 4px;
  background: #dbe3ee;
  opacity: 0.8;
  box-shadow: 0 6px 14px rgba(0, 0, 0, 0.35);
}

.flip-cal::after {
  z-index: 0;
  top: 8px;
  right: -8px;
  bottom: -10px;
  left: 8px;
  background: #94a3b8;
  opacity: 0.45;
}

.flip-rings {
  position: absolute;
  z-index: 4;
  top: -11px;
  left: 16px;
  right: 16px;
  display: flex;
  justify-content: space-between;
  pointer-events: none;
}

.ring {
  box-sizing: border-box;
  width: 11px;
  height: 22px;
  border: 2.5px solid #cbd5e1;
  border-radius: 50%;
  background: linear-gradient(180deg, rgba(148, 163, 184, 0.15), rgba(15, 23, 42, 0.55));
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.65), inset 0 0 1px rgba(0, 0, 0, 0.6);
}

.flip-page {
  position: relative;
  z-index: 2;
  width: 100%;
  height: 100%;
  background: #f8fafc;
  border-radius: 14px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: 0 10px 22px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.7);
  transform-origin: top center;
  backface-visibility: hidden;
}

.page-header {
  flex-shrink: 0;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #dc2626;
  color: #ffffff;
  font-size: 15px;
  font-weight: 700;
  letter-spacing: 0.3px;
}

.page-body {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 2px 8px 10px;
}

.page-weekday {
  font-size: 19px;
  font-weight: 700;
  line-height: 1.2;
  color: #475569;
}

.page-weekday.sunday,
.page-day.sunday {
  color: #dc2626;
}

.page-weekday.sat,
.page-day.sat {
  color: #2563eb;
}

.page-day {
  font-size: 124px;
  line-height: 0.95;
  font-weight: 800;
  color: #0f172a;
  letter-spacing: -5px;
}

.page-sub {
  margin-top: 2px;
  font-size: 14px;
  font-weight: 600;
  color: #64748b;
  font-variant-numeric: tabular-nums;
}

/* Page-turn animation when the date rolls over at midnight */
.page-turn-leave-active {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  z-index: 3;
  transition: transform 650ms cubic-bezier(0.42, 0, 0.2, 1), opacity 650ms ease;
  transform-origin: top center;
  pointer-events: none;
}

.page-turn-leave-to {
  transform: rotateX(110deg);
  opacity: 0;
}

/* Mini month grid */
.mini-grid-wrap {
  flex: 1.05;
  min-width: 0;
  border-left: 1px solid #2c3a50;
  padding-left: 16px;
  display: flex;
  flex-direction: column;
}

.mini-weekdays {
  display: flex;
  flex-shrink: 0;
  margin-bottom: 4px;
}

.mini-days {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  border: 1px solid rgba(148, 163, 184, 0.45);
  border-radius: 10px;
  overflow: hidden;
  background: rgba(15, 23, 42, 0.3);
}

.mini-week-row {
  flex: 1;
  min-height: 0;
  display: flex;
  border-bottom: 1px solid rgba(148, 163, 184, 0.24);
}

.mini-week-row:last-child {
  border-bottom: none;
}

.mini-wd {
  flex: 1;
  text-align: center;
  font-size: 14px;
  line-height: 24px;
  color: #94a3b8;
  font-weight: 700;
}

.mini-day {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  color: #e2e8f0;
  font-weight: 600;
  border-right: 1px solid rgba(148, 163, 184, 0.24);
}

.mini-day:last-child {
  border-right: none;
}

.mini-wd.sun,
.mini-day.sun {
  color: #f87171;
}

.mini-wd.sat,
.mini-day.sat {
  color: #60a5fa;
}

.mini-day.today {
  background: #3b82f6;
  color: #ffffff;
  font-weight: 800;
  box-shadow: inset 0 0 0 1px #93c5fd;
}
</style>
