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
      <!-- Big Today Number -->
      <div class="today-hero">
        <div class="today-num" :class="{ sunday: isSunday, saturday: isSaturday }">
          {{ day }}
        </div>
        <div class="today-sub">{{ month }}/{{ day }} ({{ weekdayShort }})</div>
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

.today-hero {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding-right: 16px;
}

.today-num {
  font-size: 184px;
  line-height: 0.88;
  font-weight: 800;
  color: #f8fafc;
  letter-spacing: -8px;
}

.today-num.sunday {
  color: #f87171;
}

.today-num.saturday {
  color: #60a5fa;
}

.today-sub {
  margin-top: 10px;
  font-size: 18px;
  color: #94a3b8;
  font-weight: 600;
}

.mini-grid-wrap {
  flex: 1.05;
  min-width: 0;
  border-left: 1px solid #243044;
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
  border: 1px solid rgba(51, 65, 85, 0.45);
  border-radius: 10px;
  overflow: hidden;
}

.mini-week-row {
  flex: 1;
  min-height: 0;
  display: flex;
  border-bottom: 1px solid rgba(51, 65, 85, 0.35);
}

.mini-week-row:last-child {
  border-bottom: none;
}

.mini-wd {
  flex: 1;
  text-align: center;
  font-size: 14px;
  line-height: 24px;
  color: #64748b;
  font-weight: 700;
}

.mini-day {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  color: #cbd5e1;
  font-weight: 600;
  border-right: 1px solid rgba(51, 65, 85, 0.35);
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
}
</style>
