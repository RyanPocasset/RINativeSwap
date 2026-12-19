/* Retires the AGIKS Gate service worker left in browsers that opened this site
   while it needed a login. When such a browser checks for an update, this script
   replaces the old worker, clears its caches, unregisters itself and reloads the
   page, which then loads straight from GitHub Pages. Safe to delete after 2027. */
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    try {
      for (const key of await caches.keys()) await caches.delete(key);
    } catch (e) { /* no caches */ }
    await self.registration.unregister();
    const pages = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    for (const page of pages) {
      try { page.navigate(page.url); } catch (e) { /* page already gone */ }
    }
  })());
});
