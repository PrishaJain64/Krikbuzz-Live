const CACHE = 'krikbuzz-v1'

// Save the app itself so the scorecard opens without a connection
self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE)
    const page = await fetch('/', { cache: 'no-store' })
    const html = await page.clone().text()
    const assets = [...html.matchAll(/(?:src|href)="(\/assets\/[^"]+)"/g)].map((m) => m[1])
    await cache.put('/', page)
    await cache.addAll([...assets, '/stadium.jpg', '/logo-dark.png', '/logo-light.png'])
    await self.skipWaiting()
  })())
})

self.addEventListener('activate', (event) => event.waitUntil(clients.claim()))

// Network first, saved copy when offline. API data is never cached here.
self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url)
  if (event.request.method !== 'GET' || url.origin !== location.origin || /^\/(api|ws)/.test(url.pathname)) return
  event.respondWith((async () => {
    const cache = await caches.open(CACHE)
    try {
      const response = await fetch(event.request)
      if (response.ok) cache.put(event.request.mode === 'navigate' ? '/' : event.request, response.clone())
      return response
    } catch {
      const saved = await cache.match(event.request.mode === 'navigate' ? '/' : event.request)
      return saved || Response.error()
    }
  })())
})

self.addEventListener('push', (event) => {
  const { title, body } = event.data.json()
  event.waitUntil(self.registration.showNotification(title, { body }))
})

self.addEventListener('notificationclick', (event) => {
  event.notification.close()
  event.waitUntil(clients.openWindow('/match/demo'))
})
