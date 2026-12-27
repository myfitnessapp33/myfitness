/* My Fitness service worker: keeps the app's own files on the device so it opens offline.
   Change VERSION whenever any file below changes; the page then offers "Update".
   Only the app's own files are handled here. Sign-in and the database (Google servers) are never cached by
   this file; Firestore keeps its own offline copy of your data. */
var VERSION = "mf-2026-12-27-3";
var OCR_CACHE = "mf-ocr-1";   /* Scan label files (reader ~25 MB; the old reader ~6 MB only if it is needed): stored on first scan, kept across app updates. A changed file needs a new name or a new cache name */
var FILES = [
  "./", "index.html", "fb.js", "label-ocr.js", "adapter.js", "pwa.js", "fonts.css", "bg.webp", "manifest.webmanifest",
  "art/front.webp", "art/back.webp", "art/front-mask.png", "art/back-mask.png",
  "art/arm-front.webp", "art/arm-back.webp", "art/arm-side.webp", "art/arm-front-mask.png", "art/arm-back-mask.png", "art/arm-side-mask.png",
  "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-512.png", "icons/icon-180.png",
  "fonts/barlow-condensed-latin-600-normal.woff2", "fonts/barlow-condensed-latin-700-normal.woff2",
  "fonts/ibm-plex-sans-latin-400-normal.woff2", "fonts/ibm-plex-sans-latin-500-normal.woff2", "fonts/ibm-plex-sans-latin-600-normal.woff2",
  "fonts/ibm-plex-mono-latin-400-normal.woff2", "fonts/ibm-plex-mono-latin-500-normal.woff2"
];

self.addEventListener("install", function (e) {
  e.waitUntil(caches.open(VERSION).then(function (c) {
    return c.addAll(FILES.map(function (f) { return new Request(f, { cache: "reload" }); }));
  }));
});

self.addEventListener("activate", function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== VERSION && k !== OCR_CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener("message", function (e) { if (e.data === "skipWaiting") self.skipWaiting(); });

self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET") return;
  var url = new URL(req.url);
  if (url.origin !== self.location.origin) return;          /* Google sign-in and database: straight to the network */
  if (url.pathname.indexOf("/ocr/") >= 0) {
    e.respondWith(caches.open(OCR_CACHE).then(function (c) {
      return c.match(req, { ignoreSearch: true }).then(function (hit) {
        return hit || fetch(req).then(function (r) { if (r.ok) c.put(req, r.clone()); return r; });
      });
    }));
    return;
  }
  if (req.mode === "navigate") {
    e.respondWith(caches.match("index.html").then(function (hit) { return hit || fetch(req); }));
    return;
  }
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(function (hit) { return hit || fetch(req); }));
});
