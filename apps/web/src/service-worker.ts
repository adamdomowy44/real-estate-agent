/// <reference types="@sveltejs/kit" />
/// <reference no-default-lib="true" />
/// <reference lib="esnext" />
/// <reference lib="webworker" />

import { build, files, version } from '$service-worker';

const sw = self as unknown as ServiceWorkerGlobalScope;
const CACHE_NAME = `app-cache-${version}`;
const PRECACHE_ASSETS = [...build, ...files];
const PRECACHE_SET = new Set(PRECACHE_ASSETS);

const BYPASS_PATH_PREFIXES = ['/api/', '/docs', '/redoc', '/openapi.json', '/health'];

function shouldBypassNetworkOnly(request: Request, url: URL): boolean {
  if (request.method !== 'GET') {
    return true;
  }
  if (url.origin !== sw.location.origin) {
    return true;
  }
  const accept = request.headers.get('accept')?.toLowerCase() ?? '';
  if (accept.includes('text/event-stream') || url.pathname.endsWith('/events')) {
    return true;
  }
  return BYPASS_PATH_PREFIXES.some((prefix) => url.pathname.startsWith(prefix));
}

sw.addEventListener('install', (event) => {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then((cache) => cache.addAll(PRECACHE_ASSETS))
      .then(() => sw.skipWaiting())
  );
});

sw.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key)))
      )
      .then(() => sw.clients.claim())
  );
});

sw.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);

  // Never intercept API calls, mutations, cross-origin requests, or SSE (text/event-stream)
  if (shouldBypassNetworkOnly(event.request, url)) {
    return;
  }

  // Immutable precached build/static assets: cache-first
  if (PRECACHE_SET.has(url.pathname)) {
    event.respondWith(
      caches.match(event.request).then((cached) => cached ?? fetch(event.request))
    );
    return;
  }

  // SSR HTML navigations: network-first with offline cache fallback
  if (event.request.mode === 'navigate') {
    event.respondWith(
      fetch(event.request)
        .then((response) => {
          if (response.ok) {
            const copy = response.clone();
            void caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
          }
          return response;
        })
        .catch(async () => {
          const cached = await caches.match(event.request);
          return cached ?? (await caches.match('/')) ?? Response.error();
        })
    );
  }
});
