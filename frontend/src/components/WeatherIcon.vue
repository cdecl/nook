<template>
  <svg
    :width="size"
    :height="size"
    viewBox="0 0 48 48"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    class="weather-svg"
  >
    <!-- Clear / Sun -->
    <template v-if="type === 'clear'">
      <circle cx="24" cy="24" r="9" fill="#FBBF24" />
      <g stroke="#FBBF24" stroke-width="2.5" stroke-linecap="round">
        <line x1="24" y1="5" x2="24" y2="10" />
        <line x1="24" y1="38" x2="24" y2="43" />
        <line x1="5" y1="24" x2="10" y2="24" />
        <line x1="38" y1="24" x2="43" y2="24" />
        <line x1="10.6" y1="10.6" x2="14.2" y2="14.2" />
        <line x1="33.8" y1="33.8" x2="37.4" y2="37.4" />
        <line x1="37.4" y1="10.6" x2="33.8" y2="14.2" />
        <line x1="14.2" y1="33.8" x2="10.6" y2="37.4" />
      </g>
    </template>

    <!-- Mostly Clear / Partly Cloudy -->
    <template v-else-if="type === 'mostly_clear' || type === 'partly_cloudy'">
      <circle cx="18" cy="18" r="7" fill="#FBBF24" />
      <g stroke="#FBBF24" stroke-width="2" stroke-linecap="round">
        <line x1="18" y1="6" x2="18" y2="8.5" />
        <line x1="6" y1="18" x2="8.5" y2="18" />
        <line x1="9.5" y1="9.5" x2="11.5" y2="11.5" />
        <line x1="26.5" y1="9.5" x2="24.5" y2="11.5" />
      </g>
      <path
        d="M17 36H35C38.866 36 42 32.866 42 29C42 25.43 39.328 22.487 35.875 22.054C34.812 18.002 31.124 15 26.75 15C21.503 15 17.25 19.253 17.25 24.5C17.25 24.715 17.258 24.928 17.273 25.139C14.316 25.696 12 28.288 12 31.4C12 33.94 14.239 36 17 36Z"
        fill="#CBD5E1"
      />
    </template>

    <!-- Fog -->
    <template v-else-if="type === 'fog'">
      <path
        d="M13 26H35C38.314 26 41 23.314 41 20C41 16.86 38.587 14.285 35.513 14.022C34.482 10.545 31.266 8 27.45 8C22.783 8 19 11.783 19 16.45C19 16.653 19.007 16.854 19.021 17.053C15.637 17.508 13 20.4 13 23.9C13 25.06 13 26 13 26Z"
        fill="#94A3B8"
      />
      <g stroke="#64748B" stroke-width="2.5" stroke-linecap="round">
        <line x1="10" y1="32" x2="38" y2="32" />
        <line x1="14" y1="38" x2="34" y2="38" />
      </g>
    </template>

    <!-- Rain / Drizzle / Heavy Rain -->
    <template v-else-if="type === 'drizzle' || type === 'rain' || type === 'heavy_rain'">
      <path
        d="M13 28H35C38.314 28 41 25.314 41 22C41 18.86 38.587 16.285 35.513 16.022C34.482 12.545 31.266 10 27.45 10C22.783 10 19 13.783 19 18.45C19 18.653 19.007 16.854 19.021 19.053C15.637 19.508 13 22.4 13 25.9C13 27.06 13 28 13 28Z"
        fill="#94A3B8"
      />
      <g stroke="#38BDF8" stroke-width="2.5" stroke-linecap="round">
        <line x1="17" y1="33" x2="15" y2="39" />
        <line x1="24" y1="33" x2="22" y2="41" />
        <line x1="31" y1="33" x2="29" y2="39" />
      </g>
    </template>

    <!-- Snow / Sleet -->
    <template v-else-if="type === 'snow' || type === 'heavy_snow' || type === 'sleet'">
      <path
        d="M13 28H35C38.314 28 41 25.314 41 22C41 18.86 38.587 16.285 35.513 16.022C34.482 12.545 31.266 10 27.45 10C22.783 10 19 13.783 19 18.45C19 18.653 19.007 18.854 19.021 19.053C15.637 19.508 13 22.4 13 25.9C13 27.06 13 28 13 28Z"
        fill="#CBD5E1"
      />
      <g fill="#E0F2FE">
        <circle cx="17" cy="35" r="2" />
        <circle cx="24" cy="38" r="2" />
        <circle cx="31" cy="35" r="2" />
      </g>
    </template>

    <!-- Thunder -->
    <template v-else-if="type === 'thunder'">
      <path
        d="M13 27H35C38.314 27 41 24.314 41 21C41 17.86 38.587 15.285 35.513 15.022C34.482 11.545 31.266 9 27.45 9C22.783 9 19 12.783 19 17.45C19 17.653 19.007 17.854 19.021 18.053C15.637 18.508 13 21.4 13 24.9C13 26.06 13 27 13 27Z"
        fill="#64748B"
      />
      <polygon points="25,28 19,36 24,36 22,43 30,34 25,34" fill="#FACC15" />
    </template>

    <!-- Cloudy (default) -->
    <template v-else>
      <path
        d="M12 34H35C38.866 34 42 30.866 42 27C42 23.43 39.328 20.487 35.875 20.054C34.812 16.002 31.124 13 26.75 13C21.503 13 17.25 17.253 17.25 22.5C17.25 22.715 17.258 22.928 17.273 23.139C14.316 23.696 12 26.288 12 29.4C12 31.94 14.239 34 17 34Z"
        fill="#94A3B8"
      />
    </template>
  </svg>
</template>

<script setup>
defineProps({
  type: {
    type: String,
    default: 'cloudy'
  },
  size: {
    type: [Number, String],
    default: 32
  }
})
</script>

<style scoped>
.weather-svg {
  display: inline-block;
  vertical-align: middle;
  flex-shrink: 0;
}
</style>
