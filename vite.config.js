import { readFileSync } from 'node:fs'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import legacy from '@vitejs/plugin-legacy'

const pkg = JSON.parse(readFileSync(new URL('./package.json', import.meta.url), 'utf8'))
const buildStamp = Date.now().toString(36)
const commitSha = process.env.VERCEL_GIT_COMMIT_SHA
const buildId = commitSha ? `${commitSha.slice(0, 12)}-${buildStamp}` : buildStamp
const buildInfo = JSON.stringify({ version: pkg.version, buildId })

function buildInfoPlugin() {
  return {
    name: 'nook-dash-build-info',
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        if (req.url && req.url.split('?')[0] === '/version.json') {
          res.statusCode = 200
          res.setHeader('Content-Type', 'application/json; charset=utf-8')
          res.setHeader('Cache-Control', 'no-store')
          res.end(buildInfo)
          return
        }
        next()
      })
    },
    generateBundle() {
      this.emitFile({
        type: 'asset',
        fileName: 'version.json',
        source: buildInfo
      })
    }
  }
}

export default defineConfig({
  define: {
    __APP_BUILD_ID__: JSON.stringify(buildId)
  },
  plugins: [
    buildInfoPlugin(),
    vue(),
    legacy({
      targets: ['ios >= 10', 'safari >= 10', 'defaults'],
      renderModernChunks: true
    })
  ],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true
      }
    }
  }
})
