/* My Fitness: offline support and updates.
   sw.js keeps a copy of the app on the device, so it opens without reception at the gym.
   When a new version has been downloaded, a small bar offers to reload (never automatic:
   a half-typed set should not be lost). */
(function () {
  if (!("serviceWorker" in navigator) || location.protocol === "file:") return;
  var DA = (function () { try { return localStorage.getItem("liftlog-lang-v1") === "da"; } catch (e) { return false; } })();
  function T(en, da) { return DA ? da : en; }
  var reloading = false;
  navigator.serviceWorker.addEventListener("controllerchange", function () {
    if (reloading) { location.reload(); }
  });
  function offer(worker) {
    if (document.getElementById("mfUpdate")) return;
    var bar = document.createElement("div");
    bar.id = "mfUpdate"; bar.setAttribute("role", "status");
    bar.style.cssText = "position:fixed;left:12px;right:12px;bottom:12px;z-index:9998;display:flex;gap:10px;align-items:center;justify-content:space-between;padding:10px 12px;border-radius:12px;background:var(--surface,#fff);border:2px solid var(--accent,#1e4ed8);box-shadow:0 4px 18px rgba(0,0,0,.18);font:500 14px var(--body,sans-serif);color:var(--ink,#111)";
    var t = document.createElement("span");
    t.textContent = T("A new version of My Fitness is ready.", "En ny version af My Fitness er klar.");
    var b = document.createElement("button");
    b.className = "btn primary"; b.type = "button"; b.style.whiteSpace = "nowrap";
    b.textContent = T("Update", "Opdatér");
    b.addEventListener("click", function () { reloading = true; b.disabled = true; worker.postMessage("skipWaiting"); });
    bar.appendChild(t); bar.appendChild(b);
    document.body.appendChild(bar);
  }
  window.addEventListener("load", function () {
    navigator.serviceWorker.register("sw.js").then(function (reg) {
      if (reg.waiting && navigator.serviceWorker.controller) offer(reg.waiting);
      reg.addEventListener("updatefound", function () {
        var w = reg.installing;
        if (!w) return;
        w.addEventListener("statechange", function () {
          if (w.state === "installed" && navigator.serviceWorker.controller) offer(w);
        });
      });
      /* look for a new version when the app comes back to the screen */
      document.addEventListener("visibilitychange", function () { if (document.visibilityState === "visible") reg.update().catch(function () {}); });
    }).catch(function (e) { console.warn("offline support not available", e); });
  });
})();
