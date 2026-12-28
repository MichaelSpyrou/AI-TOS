const CACHE_NAME = "ai-tos-pwa-shell-v16";
const APP_ROOT = new URL("./", self.location.href);

self.addEventListener("install", event => {
  self.skipWaiting();
  event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll([
    new URL("./", self.location.href).toString(),
    new URL("./manifest.webmanifest", self.location.href).toString(),
    new URL("./icons/apple-touch-icon.png", self.location.href).toString(),
    new URL("./icons/icon-192.png", self.location.href).toString(),
    new URL("./icons/icon-512.png", self.location.href).toString(),
    new URL("./icons/icon-512-maskable.png", self.location.href).toString(),
    new URL("./assets/three.min.js", self.location.href).toString(),
    new URL("./assets/GLTFLoader.js", self.location.href).toString(),
    /*__POLYHAVEN_MODEL_CACHE__*/
  ])));
});

self.addEventListener("activate", event => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(key => key.startsWith("ai-tos-pwa-shell-") && key !== CACHE_NAME)
      .map(key => caches.delete(key)));
    await self.clients.claim();
  })());
});

self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET" || new URL(request.url).origin !== self.location.origin) return;
  if (new URL(request.url).pathname.endsWith("/assets/three.min.js")) {
    event.respondWith(caches.open(CACHE_NAME).then(async cache => {
      const cached = await cache.match(request);
      if (cached) return cached;
      const response = await fetch(request);
      if (response && response.ok) cache.put(request, response.clone());
      return response;
    }));
    return;
  }

  // App navigations are network-first so published HTML updates are not hidden by an old cache.
  if (request.mode === "navigate") {
    event.respondWith((async () => {
      const cache = await caches.open(CACHE_NAME);
      try {
        const response = await fetch(request, { cache: "no-store" });
        if (response && response.ok) cache.put(new URL("./", self.location.href).toString(), response.clone());
        return response;
      } catch (_) {
        return (await cache.match(request)) ||
          (await cache.match(new URL("./", self.location.href).toString())) ||
          new Response("AI-TOS is unavailable offline. Reconnect and reload.", {
            status: 503, headers: { "Content-Type": "text/plain; charset=utf-8" }
          });
      }
    })());
  }
});
