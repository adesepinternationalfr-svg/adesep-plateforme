/* Service worker ADESEP : fonctionnement hors connexion des PAGES PUBLIQUES uniquement.
   Jamais de mise en cache de l'administration, de l'API, des formulaires envoyés ni de la vérification de carte. */
const VERSION = "adesep-v5";
const CORE = ["/static/css/site.css", "/static/js/site.js", "/static/img/logo-adesep.png", "/fr/", "/fr/hors-connexion"];
self.addEventListener("install", e => e.waitUntil(caches.open(VERSION).then(c => c.addAll(CORE)).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('adesep-') && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim())));
const PRIVATE = /^\/(admin|api|verif|espace)\b|\/(formulaire|espace)(\/|$)|\/alertes-mondiales$/;
self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || PRIVATE.test(url.pathname)) return;
  if (url.pathname.startsWith("/static/")) {
    e.respondWith(caches.match(e.request).then(r => r || fetch(e.request).then(res => { const c = res.clone(); caches.open(VERSION).then(x => x.put(e.request, c)); return res; })));
    return;
  }
  // Pages : réseau d'abord, copie locale en secours (connexion faible ou coupée)
  e.respondWith(fetch(e.request).then(res => {
    if (res.ok && !/private|no-store/i.test(res.headers.get('Cache-Control') || '')) { const c = res.clone(); caches.open(VERSION).then(x => x.put(e.request, c)); }
    return res;
  }).catch(() => caches.match(e.request).then(r => r || caches.match("/fr/hors-connexion"))));
});
