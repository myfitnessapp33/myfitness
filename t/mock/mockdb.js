/* My Fitness test kit: stand-in for the artifact's window.claude (user + db + downloads + sample).
   Injected with add_init_script BEFORE the page loads. The store itself lives in Python
   (tools/mfkit.py) and is reached through bindings __mf_get / __mf_set / __mf_del / __mf_all,
   so two browser contexts ("two devices") share one database.
   Test switches on the page:
     window.__offline = true   -> every db call rejects (like no network); outbox should keep edits
     window.__pause   = true   -> db calls wait until it is set back to false (simulates a slow/stale device)
     window.__nofeed  = true   -> onSnapshot stays silent (set before load), so the app must use .get()
   Only what the app uses is implemented: use("user").id(), use("db").collection(path)
   -> .doc(id).get()/.set(obj)/.delete()/.onSnapshot(cb,ecb), [.where(field,">",value)].limit(n).onSnapshot(cb,ecb)/.get().
   Like the real db, a limit above 1000 is refused (invalid_argument).
*/
(function(){
  if (window.__MF_NO_CLAUDE) return;              // local-mode tests: leave window.claude undefined
  var UID = window.__MF_UID || "u_test";
  function gate(){
    return new Promise(function(res, rej){
      (function wait(){
        if (window.__offline) return rej(new Error("offline (mock)"));
        if (window.__pause) return setTimeout(wait, 100);
        res();
      })();
    });
  }
  function clone(x){ return x == null ? x : JSON.parse(JSON.stringify(x)); }
  function snapDoc(id, data){
    var frozen = Object.freeze(clone(data));
    return { id: id, exists: data != null, data: function(){ return frozen; } };
  }
  function allSnap(limit, flt){
    if (limit > 1000) return Promise.reject({ code: "invalid_argument", message: "limit over 1000 (mock)" });
    return window.__mf_all().then(function(r){
      var ids = Object.keys(r.docs).sort().filter(function(id){
        if (!flt) return true;
        var v = r.docs[id] && r.docs[id][flt.f];
        return typeof v === typeof flt.v && v > flt.v;
      }).slice(0, limit || 1000);
      return { docs: ids.map(function(id){ return snapDoc(id, r.docs[id]); }), ver: r.ver };
    });
  }
  function listen(load, cb, ecb){
    var last = -1, stopped = false;
    (function poll(){
      if (stopped) return;
      if (window.__offline || window.__pause || window.__nofeed) return setTimeout(poll, 250);
      load().then(function(s){
        if (stopped) return;
        if (s.ver !== last){ last = s.ver; try { cb(s.one || s); } catch(e){ console.error("snapshot cb", e); } }
        setTimeout(poll, 250);
      }, function(e){ if (ecb) ecb(e); if (!e || e.code !== "invalid_argument") setTimeout(poll, 1000); });
    })();
    return function(){ stopped = true; };
  }
  function limited(n, flt){
    return {
      get: function(){ return gate().then(function(){ return allSnap(n, flt); }); },
      onSnapshot: function(cb, ecb){ return listen(function(){ return allSnap(n, flt); }, cb, ecb); }
    };
  }
  function collection(path){
    return {
      doc: function(id){
        return {
          get: function(){ return gate().then(function(){ return window.__mf_get(id); }).then(function(d){ return snapDoc(id, d); }); },
          set: function(obj){ return gate().then(function(){ return window.__mf_set(id, clone(obj)); }); },
          delete: function(){ return gate().then(function(){ return window.__mf_del(id); }); },
          onSnapshot: function(cb, ecb){
            return listen(function(){ return window.__mf_all().then(function(r){ return { ver: r.ver, one: snapDoc(id, r.docs[id]) }; }); }, cb, ecb);
          }
        };
      },
      where: function(f, op, v){
        if (op !== ">") throw new Error("mock: only > is supported");
        return { limit: function(n){ return limited(n, { f: f, v: v }); } };
      },
      limit: function(n){ return limited(n, null); }
    };
  }
  var services = {
    user: { id: function(){ return Promise.resolve(UID); } },
    db: { collection: collection },
    downloads: { save: function(name, data){ window.__lastDownload = { name: name, data: String(data) }; return Promise.resolve(true); } },
    sample: null
  };
  window.claude = { use: function(k){ return Promise.resolve(services[k] || null); } };
})();
