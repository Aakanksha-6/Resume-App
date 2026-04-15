const CACHE_NAME = "resume-analyzer-v2";
const STATIC_ASSETS = [
  "/",
  "/static/icons/icon-192.png",
  "/static/icons/icon-512.png",
  "/manifest.json",
  "/static/offline.html"
];

// Install: cache static assets
self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => {
      return cache.addAll(STATIC_ASSETS);
    })
  );
  self.skipWaiting();
});

// Activate: clean up old caches
self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(
        keys
          .filter(key => key !== CACHE_NAME)
          .map(key => caches.delete(key))
      )
    )
  );
  self.clients.claim();
});

// Fetch: network-first strategy for dynamic content, cache-first for static
self.addEventListener("fetch", event => {
  const url = new URL(event.request.url);

  // Skip WebSocket requests (Streamlit uses these)
  if (event.request.url.includes("_stcore/stream") ||
      event.request.url.includes("healthz") ||
      event.request.headers.get("upgrade") === "websocket") {
    return;
  }

  // Cache-first for static assets (icons, fonts, images)
  if (url.pathname.startsWith("/static/") ||
      url.pathname.endsWith(".png") ||
      url.pathname.endsWith(".woff2") ||
      url.pathname.endsWith(".css")) {
    event.respondWith(
      caches.match(event.request).then(cached => {
        return cached || fetch(event.request).then(response => {
          if (response.ok) {
            const clone = response.clone();
            caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
          }
          return response;
        });
      })
    );
    return;
  }

  // Network-first for everything else
  event.respondWith(
    fetch(event.request)
      .then(response => {
        if (response.ok && event.request.method === "GET") {
          const clone = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
        }
        return response;
      })
      .catch(() => {
        // Return offline page for navigation requests
        if (event.request.mode === "navigate") {
          return caches.match("/static/offline.html");
        }
        return caches.match(event.request);
      })
  );
});