/* Stand-in for fb.js in tests of adapter.js: the same window.__fb functions, backed by a store in Python
   (bindings __fs_get / __fs_set / __fs_del / __fs_list), so two browser contexts share one "Firebase". */
(function () {
  function delay(v) { return new Promise(function (r) { setTimeout(function () { r(v); }, 30); }); }
  function off() { return window.__offline ? Promise.reject(Object.assign(new Error("offline"), { code: "unavailable" })) : Promise.resolve(); }
  var listeners = [];
  function cur() { try { return JSON.parse(localStorage.getItem("fake-fb-user") || "null"); } catch (e) { return null; } }
  function setCur(u) { if (u) localStorage.setItem("fake-fb-user", JSON.stringify(u)); else localStorage.removeItem("fake-fb-user"); listeners.forEach(function (cb) { cb(u); }); }
  var auth = { currentUser: null };
  function path(parts) { return parts.join("/"); }
  function snap(p, data) {
    return { id: p.split("/").pop(), ref: { _p: p }, exists: function () { return data != null; }, data: function () { return data; } };
  }
  function pick(q, all) {
    var ks = Object.keys(all).sort(); if (q._n) ks = ks.slice(0, q._n);
    return ks.map(function (p) { return snap(p, all[p]); });
  }
  window.__fakeDeleted = [];
  window.__fb = {
    initializeApp: function (cfg) { window.__fakeCfg = cfg; return {}; },
    getAuth: function () { return auth; },
    onAuthStateChanged: function (a, cb) { listeners.push(cb); setTimeout(function () { a.currentUser = cur(); cb(cur()); }, 50); },
    GoogleAuthProvider: function () { this.setCustomParameters = function () {}; },
    signInWithPopup: function () { var u = window.__fakeNextUser || { uid: "uA", email: "a@example.com" }; auth.currentUser = u; setCur(u); return delay({ user: u }); },
    signInWithRedirect: function () { return Promise.reject(new Error("not in test")); },
    getRedirectResult: function () { return Promise.resolve(null); },
    signOut: function () { auth.currentUser = null; setCur(null); return delay(); },
    deleteUser: function (u) { window.__fakeDeleted.push(u.uid); auth.currentUser = null; setCur(null); return delay(); },
    reauthenticateWithPopup: function () { return delay(); },
    initializeFirestore: function () { return {}; },
    persistentLocalCache: function () { return {}; },
    persistentMultipleTabManager: function () { return {}; },
    collection: function (fs) { return { _p: path([].slice.call(arguments, 1)) }; },
    doc: function (col, id) { return { _p: col._p + "/" + id }; },
    query: function (col, lim) { return { _p: col._p, _n: lim && lim._n || 0 }; },
    limit: function (n) { return { _n: n }; },
    getDocFromServer: function (r) { return off().then(function () { return window.__fs_get(r._p); }).then(function (d) { return snap(r._p, d); }); },
    getDocsFromServer: function (q) {
      return off().then(function () { return window.__fs_list(q._p); }).then(function (all) {
        var docs = pick(q, all);
        return { docs: docs, empty: !docs.length };
      });
    },
    setDoc: function (r, d) { return off().then(function () { return window.__fs_set(r._p, JSON.parse(JSON.stringify(d))); }); },
    deleteDoc: function (r) { return off().then(function () { return window.__fs_del(r._p); }); },
    onSnapshot: function (q, next) {
      var last = null, stop = false;
      (function poll() {
        if (stop) return;
        if (window.__offline) return setTimeout(poll, 250);
        window.__fs_list(q._p).then(function (all) {
          var key = JSON.stringify(all);
          if (key !== last) {
            last = key;
            var docs = pick(q, all);
            next({ docs: docs, empty: !docs.length, metadata: { fromCache: false } });
          }
          setTimeout(poll, 250);
        });
      })();
      return function () { stop = true; };
    },
    terminate: function () { return delay(); },
    clearIndexedDbPersistence: function () { return delay(); },
    writeBatch: function () {
      var ops = [];
      return { delete: function (r) { ops.push(r._p); }, commit: function () { return Promise.all(ops.map(function (p) { return window.__fs_del(p); })); } };
    }
  };
})();
