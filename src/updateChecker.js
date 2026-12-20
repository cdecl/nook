const UPDATE_CHECK_INTERVAL_MS = 60 * 1000
const VERSION_URL = '/version.json'
const RELOAD_GUARD_KEY = 'nook-dash:update-reload-build'

export function startUpdateChecker(currentBuildId) {
  let checking = false
  let intervalId = null

  function hasReloadedFor(buildId) {
    try {
      return window.sessionStorage.getItem(RELOAD_GUARD_KEY) === buildId
    } catch (err) {
      return false
    }
  }

  function rememberReload(buildId) {
    try {
      window.sessionStorage.setItem(RELOAD_GUARD_KEY, buildId)
    } catch (err) {
      // sessionStorage may be unavailable in private browsing
    }
  }

  function reloadForUpdate(buildId) {
    if (hasReloadedFor(buildId)) return
    rememberReload(buildId)
    window.location.reload()
  }

  async function checkForUpdate() {
    if (checking) return
    if (typeof document !== 'undefined' && document.visibilityState === 'hidden') return

    checking = true
    try {
      const resp = await fetch(`${VERSION_URL}?t=${Date.now()}`, { cache: 'no-store' })
      if (!resp.ok) return
      const data = await resp.json()
      const remoteBuildId = data && data.buildId
      if (remoteBuildId && remoteBuildId !== currentBuildId) {
        reloadForUpdate(remoteBuildId)
      }
    } catch (err) {
      // Network may be temporarily unavailable; retry on the next trigger
    } finally {
      checking = false
    }
  }

  function handleVisibilityChange() {
    if (document.visibilityState === 'visible') {
      checkForUpdate()
    }
  }

  function handlePageShow() {
    checkForUpdate()
  }

  function handleOnline() {
    checkForUpdate()
  }

  function handleFocus() {
    checkForUpdate()
  }

  document.addEventListener('visibilitychange', handleVisibilityChange)
  window.addEventListener('pageshow', handlePageShow)
  window.addEventListener('online', handleOnline)
  window.addEventListener('focus', handleFocus)
  intervalId = setInterval(checkForUpdate, UPDATE_CHECK_INTERVAL_MS)

  checkForUpdate()

  return function stopUpdateChecker() {
    if (intervalId !== null) {
      clearInterval(intervalId)
      intervalId = null
    }
    document.removeEventListener('visibilitychange', handleVisibilityChange)
    window.removeEventListener('pageshow', handlePageShow)
    window.removeEventListener('online', handleOnline)
    window.removeEventListener('focus', handleFocus)
  }
}
