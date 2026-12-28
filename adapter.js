/* My Fitness: bridge from the app to Firebase.
   The app was written for a Claude artifact and talks to window.claude.use("user" | "db" | "downloads" | "sample").
   This file provides the same interface on Firebase (Google sign-in + Firestore), so the app code itself stays
   unchanged. Inside a Claude artifact or the test kit, window.claude already exists and this file does nothing.

   Storage: users/<uid>/docs/<doc id> = { j: "<the app's document as JSON text>" }
   (JSON text avoids Firestore's limits on nested arrays and odd keys; the database rules only allow a
   signed-in person to reach their own users/<uid>/docs.)
   Needs fb.js (window.__fb) loaded first. */
(function () {
  if (window.claude) return;
  var F = window.__fb;
  var N = window.__mfNative || null;   /* only in the Android app (native.js): Google sign-in, rest timer, file saving */
  var DA = (function () { try { return localStorage.getItem("liftlog-lang-v1") === "da"; } catch (e) { return false; } })();
  function T(en, da) { return DA ? da : en; }
  if (!F) { console.error("fb.js missing: running without an account"); return; }

  var CFG = {
    apiKey: "AIzaSyAErT-17PjSBeTHV2wcGh8p1jOVT25rYqM",
    authDomain: "my-fitness-adb15.firebaseapp.com",
    projectId: "my-fitness-adb15",
    storageBucket: "my-fitness-adb15.firebasestorage.app",
    messagingSenderId: "469240782500",
    appId: "1:469240782500:web:d55a56760e2dc1e22d9031"
  };
  var OUTBOX = "liftlog-outbox-v1", LOCAL = "liftlog-v1", OWNER = "mf-owner";
  var WRITE_TIMEOUT = 12000;

  var app = F.initializeApp(CFG);
  var auth = N ? F.initializeAuth(app, { persistence: F.indexedDBLocalPersistence }) : F.getAuth(app);
  var fs;
  try {
    fs = F.initializeFirestore(app, { localCache: F.persistentLocalCache({ tabManager: F.persistentMultipleTabManager() }) });
  } catch (e) {
    console.warn("offline cache unavailable, using memory only", e);
    fs = F.initializeFirestore(app, {});
  }

  var user = null, userWaiters = [];
  function whenUser() { return user ? Promise.resolve(user) : new Promise(function (r) { userWaiters.push(r); }); }

  /* ---------- privacy notice: a small button on the sign-in screen and at the bottom of Settings ----------
     Keep it true: change it when the app saves something new or sends data somewhere new, and update the date. */
  var WEB_VERSION = "2026-12-29-1";   /* the same as VERSION in sw.js, without "mf-"; the Android app sets window.__mfVersion (build_www.py) */
  function privacyBtn() {
    return '<button type="button" data-mfpriv style="border:0;background:none;color:var(--muted,#55606b);font:inherit;font-size:14px;text-decoration:underline;min-height:44px;padding:4px 12px;cursor:pointer">' + T("Privacy and your data", "Privatliv og dine data") + '</button>';
  }
  function showPrivacy() {
    var d = document.getElementById("mfPrivacy");
    if (!d) {
      var web = !window.__mfNative, part = function (h, t) { return '<h3 style="margin:16px 0 4px;font-size:16px">' + h + '</h3><p style="margin:0;line-height:1.5">' + t + '</p>'; };
      d = document.createElement("dialog");
      d.id = "mfPrivacy";
      d.setAttribute("aria-labelledby", "mfPrivT");
      d.style.cssText = "width:min(calc(100% - 24px),520px);max-height:88vh;overflow:auto;padding:18px;border:1px solid var(--line,#aab4be);border-radius:12px;background:var(--surface,#fff);color:var(--ink,#101418)";
      d.innerHTML = '<h2 id="mfPrivT" class="sec" style="margin:0">' + T("Privacy and your data", "Privatliv og dine data") + '</h2>' +
        part(T("What is saved", "Hvad der bliver gemt"), T("What you enter: workouts, runs, food, weight, sleep, steps, water and notes. Some of it can say something about your health, and you choose what to fill in. From Google we get your name, email address and profile picture, so you can sign in.",
          "Det, du selv indtaster: træning, løb, mad, vægt, søvn, skridt, vand og noter. Noget af det kan sige noget om dit helbred, og du bestemmer selv, hvad du udfylder. Fra Google får vi dit navn, din e-mailadresse og dit profilbillede, så du kan logge ind.")) +
        part(T("Where it is stored", "Hvor det bliver gemt"), T("What you enter is stored at Google (Firebase) in Stockholm, Sweden. There is also a copy on your device, so the app works offline. Google handles your sign-in details in the USA and keeps your IP address for a few weeks.",
          "Det, du indtaster, gemmes hos Google (Firebase) i Stockholm i Sverige. Der ligger også en kopi på din enhed, så appen virker uden internet. Google behandler dine login-oplysninger i USA og gemmer din IP-adresse i nogle uger.") +
          (web ? T(" The web app itself comes from GitHub, which can log your IP address.", " Selve webappen hentes fra GitHub, som kan registrere din IP-adresse.") : "")) +
        part(T("Who can see it", "Hvem der kan se det"), T("Other users can\u2019t see your data. The person who runs the app can technically access it, but only does so if you ask for help. Your data is not sold, and the app has no ads or usage tracking. Photos of food labels are read on your device and are not saved.",
          "Andre brugere kan ikke se dine data. Den, der driver appen, kan teknisk set få adgang til dem, men gør det kun, hvis du beder om hjælp. Dine data bliver ikke solgt, og appen har ingen reklamer eller sporing af din brug. Billeder af varedeklarationer læses på din enhed og bliver ikke gemt.") +
          (web ? "" : T(" In the Android app, Google\u2019s text reader does the reading. It tells Google technical things, such as your phone model and how fast it worked, but the photo itself stays on your phone.", " I Android-appen er det Googles tekstlæser, der læser dem. Den sender tekniske oplysninger til Google, f.eks. din telefonmodel og hvor hurtigt den arbejdede, men selve billedet bliver på din telefon."))) +
        part(T("What you can do", "Hvad du kan gøre"), T("Under Settings you can export everything or delete your account. Your data is kept until you delete it or your account. It can take Google up to 180 days to remove your sign-in details from its backups.",
          "Under Indstillinger kan du eksportere alt eller slette din konto. Dine data gemmes, indtil du sletter dem eller din konto. Der kan gå op til 180 dage, før Google har fjernet dine login-oplysninger fra sine sikkerhedskopier.")) +
        part(T("Questions", "Spørgsmål"), T("Write to ", "Skriv til ") + '<a href="mailto:myfitnessapp33@gmail.com" style="color:var(--accent,#1d4fd8);overflow-wrap:anywhere">myfitnessapp33@gmail.com</a>' + T(". You can also complain to the Danish Data Protection Agency (datatilsynet.dk).", ". Du kan også klage til Datatilsynet (datatilsynet.dk).")) +
        '<p class="note" style="margin:16px 0 12px">' + (web ? T("Last changed 26 December 2026", "Sidst ændret 26. december 2026") : T("Last changed 27 December 2026", "Sidst ændret 27. december 2026")) + '</p>' +
        '<button class="btn primary" type="button" style="width:100%">' + T("Close", "Luk") + '</button>';
      d.querySelector("button").addEventListener("click", function () { d.close(); });
      d.addEventListener("click", function (e) { if (e.target === d) d.close(); });
      document.body.appendChild(d);
    }
    d.showModal(); d.scrollTop = 0;
  }

  /* ---------- sign-in screen ---------- */
  var gate = null;
  function showGate(errText) {
    if (!gate) {
      gate = document.createElement("div");
      gate.id = "mfGate";
      gate.setAttribute("role", "dialog");
      gate.setAttribute("aria-modal", "true");
      gate.style.cssText = "position:fixed;inset:0;z-index:9999;display:flex;align-items:center;justify-content:center;padding:20px;background:var(--bg,#eceff2)";
      gate.innerHTML =
        '<div class="panel" style="width:min(100%,380px);gap:14px;padding:22px 20px;background:var(--surface,#fff)">' +
        '<h1 style="margin:0;font:700 34px var(--display,sans-serif);letter-spacing:.03em;text-transform:uppercase">My Fitness</h1>' +
        '<p class="note" style="margin:0">' + T("Sign in to open your training log. Your data is saved to your account and syncs between your phone and computers.",
          "Log ind for at åbne din træningslog. Dine data gemmes på din konto og synkroniseres mellem din telefon og dine computere.") + '</p>' +
        '<button class="btn primary" id="mfSignIn" type="button" style="width:100%">' + T("Sign in with Google", "Log ind med Google") + '</button>' +
        '<p class="note" id="mfGateMsg" role="status" style="margin:0" hidden></p>' +
        '<p class="note" style="margin:0;font-size:12px">' + T("Other users can\u2019t see your data. The person who runs the app can technically access it, but only does so if you ask for help.",
          "Andre brugere kan ikke se dine data. Den, der driver appen, kan teknisk set få adgang til dem, men gør det kun, hvis du beder om hjælp.") + '</p>' +
        privacyBtn() +
        '</div>';
      document.body.appendChild(gate);
      gate.querySelector("#mfSignIn").addEventListener("click", signIn);
      gate.querySelector("[data-mfpriv]").addEventListener("click", showPrivacy);
    }
    gate.hidden = false;
    var m = gate.querySelector("#mfGateMsg");
    if (errText) { m.textContent = errText; m.hidden = false; } else m.hidden = true;
  }
  function hideGate() { if (gate) gate.hidden = true; }

  function signIn() {
    var b = gate && gate.querySelector("#mfSignIn");
    if (b) b.disabled = true;
    if (N) {
      N.signIn().then(function (idToken) { return F.signInWithCredential(auth, F.GoogleAuthProvider.credential(idToken)); }).catch(function (e) {
        var m = String(e && (e.code || e.message) || "?");
        if (/cancel/i.test(m)) { showGate(); return; }
        showGate(T("Sign-in didn't work (", "Login virkede ikke (") + m + T("). Try again.", "). Prøv igen."));
      }).then(function () { if (b) b.disabled = false; });
      return;
    }
    var provider = new F.GoogleAuthProvider();
    provider.setCustomParameters({ prompt: "select_account" });
    F.signInWithPopup(auth, provider).catch(function (e) {
      var c = e && e.code || "";
      if (c === "auth/popup-blocked" || c === "auth/operation-not-supported-in-this-environment" || c === "auth/cancelled-popup-request") {
        return F.signInWithRedirect(auth, provider);
      }
      if (c === "auth/popup-closed-by-user") { showGate(); return; }
      if (c === "auth/network-request-failed") { showGate(T("No connection. Connect to the internet and try again.", "Ingen forbindelse. Gå på internettet, og prøv igen.")); return; }
      showGate(T("Sign-in didn't work (", "Login virkede ikke (") + (c || (e && e.message) || "?") + T("). Try again.", "). Prøv igen."));
    }).then(function () { if (b) b.disabled = false; });
  }

  if (!N) F.getRedirectResult(auth).catch(function (e) { showGate(T("Sign-in didn't work. Try again.", "Login virkede ikke. Prøv igen.")); console.warn(e); });
  F.onAuthStateChanged(auth, function (u) {
    if (!u) { if (!user) showGate(); return; }
    if (user && user.uid !== u.uid) { location.reload(); return; }
    /* unsynced edits on this device belong to whoever made them: never replay them into another account */
    try {
      var owner = localStorage.getItem(OWNER);
      if (owner && owner !== u.uid) { localStorage.removeItem(OUTBOX); localStorage.removeItem(LOCAL); }
      localStorage.setItem(OWNER, u.uid);
    } catch (e) {}
    user = u; hideGate();
    userWaiters.splice(0).forEach(function (r) { r(u); });
    addAccountPanel();
  });

  /* ---------- the database, in the shape the app expects ---------- */
  function colRef(u) { return F.collection(fs, "users", u.uid, "docs"); }
  function decode(d) {
    var raw = d.exists() ? d.data() : null, data = null;
    if (raw && typeof raw.j === "string") { try { data = JSON.parse(raw.j); } catch (e) { console.error("bad doc", d.id, e); } }
    return { id: d.id, exists: data != null, data: function () { return data; } };
  }
  function encode(obj) {
    var j = JSON.stringify(obj == null ? null : obj);
    if (j.length > 900000) throw new Error(T("This item is too big to save.", "Dette er for stort til at blive gemt."));
    return { j: j };
  }
  function withTimeout(p) {
    return new Promise(function (res, rej) {
      var t = setTimeout(function () { rej(new Error("write timed out (offline?)")); }, WRITE_TIMEOUT);
      p.then(function (v) { clearTimeout(t); res(v); }, function (e) { clearTimeout(t); rej(e); });
    });
  }
  function collection() {
    /* n = at most this many documents; all() has no limit, so an account with more than 1000 saved items loads in full */
    function reader(n) {
      function q(u) { return n ? F.query(colRef(u), F.limit(n)) : F.query(colRef(u)); }
      return {
        get: function () {
          return whenUser().then(function (u) { return F.getDocsFromServer(q(u)); })
            .then(function (s) { return { docs: s.docs.map(decode) }; });
        },
        onSnapshot: function (cb, ecb) {
          var stop = null, stopped = false;
          whenUser().then(function (u) {
            if (stopped) return;
            stop = F.onSnapshot(q(u), function (s) {
              /* a brand-new device has an empty offline copy: wait for the account instead of opening "empty" */
              if (s.metadata.fromCache && s.empty) return;
              cb({ docs: s.docs.map(decode) });
            }, function (e) { if (ecb) ecb(e); });
          });
          return function () { stopped = true; if (stop) stop(); };
        }
      };
    }
    return {
      doc: function (id) {
        return {
          get: function () { return whenUser().then(function (u) { return F.getDocFromServer(F.doc(colRef(u), id)); }).then(decode); },
          set: function (obj) { return whenUser().then(function (u) { return withTimeout(F.setDoc(F.doc(colRef(u), id), encode(obj))); }); },
          delete: function () { return whenUser().then(function (u) { return withTimeout(F.deleteDoc(F.doc(colRef(u), id))); }); }
        };
      },
      limit: function (n) { return reader(n); },
      all: function () { return reader(0); }
    };
  }

  /* ---------- Scan label: same interface as Claude's "sample", answered by on-device text recognition ---------- */
  function labelScan() {
    if (!window.mfLabelOCR) return null;
    var f = function (prompt, opts) {
      var img = opts && opts.images && opts.images[0];
      if (!img) return Promise.reject(new Error("no photo"));
      return window.mfLabelOCR(img, DA).then(function (d) { return { text: JSON.stringify(d) }; });
    };
    f.limits = function () { return Promise.resolve({ images: true }); };
    /* in the real app the button can open the camera directly */
    var inp = document.getElementById("scanFile");
    if (inp) inp.setAttribute("capture", "environment");
    return f;
  }

  /* ---------- downloads (Export my data) ---------- */
  function save(o) {
    if (N) return Promise.resolve(o.data instanceof Blob ? o.data.text() : String(o.data)).then(function (t) { return N.saveFile(o.filename || "my-fitness-backup.json", t); });
    return new Promise(function (res, rej) {
      try {
        var blob = o.data instanceof Blob ? o.data : new Blob([String(o.data)], { type: "application/json" });
        var url = URL.createObjectURL(blob), a = document.createElement("a");
        a.href = url; a.download = o.filename || "my-fitness-backup.json";
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
        res(true);
      } catch (e) { rej(e); }
    });
  }

  var services = {
    user: { id: function () { return whenUser().then(function (u) { return u.uid; }); } },
    db: { collection: collection },
    downloads: { save: save },
    rest: N ? N.rest : null,   /* rest timer: Android buzzes with the screen off */
    sample: labelScan()     /* Scan label: read on the phone (label-ocr.js), no AI key needed */
  };
  window.claude = { use: function (k) { return Promise.resolve(services[k] || null); } };

  /* ---------- account panel (Settings section): sign out, delete account ---------- */
  function unsynced() { try { var o = JSON.parse(localStorage.getItem(OUTBOX) || "{}"); return Object.keys(o).filter(function (k) { return k !== "__t"; }).length; } catch (e) { return 0; } }
  function wipeDevice() {
    try { [OUTBOX, LOCAL, OWNER].forEach(function (k) { localStorage.removeItem(k); }); } catch (e) {}
    return F.terminate(fs).then(function () { return F.clearIndexedDbPersistence(fs); }).catch(function () {});
  }
  function armed(btn, text, then) {
    if (btn.dataset.armed) { delete btn.dataset.armed; clearTimeout(btn._t); btn.textContent = btn.dataset.label; then(); return; }
    btn.dataset.label = btn.dataset.label || btn.textContent;
    btn.dataset.armed = "1"; btn.textContent = text;
    btn._t = setTimeout(function () { delete btn.dataset.armed; btn.textContent = btn.dataset.label; }, 5000);
  }
  function addAccountPanel() {
    var pane = document.getElementById("paneData");
    if (!pane || document.getElementById("mfAccount")) return;
    var p = document.createElement("div");
    p.className = "panel"; p.id = "mfAccount";
    var who = user.email || user.displayName || "";
    p.innerHTML =
      '<h2 class="sec" style="margin:0">' + T("Account", "Konto") + '</h2>' +
      '<p class="note" style="margin:0" id="mfWho"></p>' +
      '<div class="row"><button class="btn" id="mfSignOut" type="button">' + T("Sign out", "Log ud") + '</button></div>' +
      '<p class="note" style="margin:0">' + T("Delete my account removes all your data in My Fitness for good. Export a backup first if you want to keep it.",
        "Når du sletter din konto, forsvinder alle dine data i My Fitness for altid. Eksportér en backup først, hvis du vil beholde dem.") + '</p>' +
      '<div class="row"><button class="btn" id="mfDelete" type="button" style="color:var(--bad)">' + T("Delete my account", "Slet min konto") + '</button></div>' +
      '<p class="note" id="mfAccMsg" role="status" style="margin:0" hidden></p>';
    p.querySelector("#mfWho").textContent = T("Signed in as ", "Logget ind som ") + who;
    pane.insertBefore(p, pane.firstChild);
    var foot = document.createElement("div");
    foot.style.cssText = "text-align:center";
    foot.innerHTML = privacyBtn() + '<p class="note" id="mfVer" style="margin:2px 0 0;text-align:center">My Fitness v. ' + (window.__mfVersion || WEB_VERSION) + (window.__mfNative ? " (Android)" : " (web)") + "</p>";
    foot.firstChild.addEventListener("click", showPrivacy);
    pane.appendChild(foot);
    var msg = p.querySelector("#mfAccMsg");
    function say(t) { msg.textContent = t; msg.hidden = !t; }
    p.querySelector("#mfSignOut").addEventListener("click", function () {
      var n = unsynced(), b = this;
      armed(b, n ? T("Unsynced changes will be lost. Tap again", "Ikke-synkroniserede ændringer går tabt. Tryk igen") : T("Tap again to sign out", "Tryk igen for at logge ud"), function () {
        b.disabled = true; say(T("Signing out…", "Logger ud…"));
        F.signOut(auth).then(function () { return N && N.signOut(); }).then(wipeDevice).then(function () { location.reload(); });
      });
    });
    p.querySelector("#mfDelete").addEventListener("click", function () {
      var b = this;
      armed(b, T("Delete everything? Tap again", "Slet alt? Tryk igen"), function () {
        b.disabled = true; say(T("Deleting your data…", "Sletter dine data…"));
        var u = user;
        F.getDocsFromServer(F.query(colRef(u))).then(function (s) {
          var chunks = [], ids = s.docs.map(function (d) { return d.ref; });
          for (var i = 0; i < ids.length; i += 400) chunks.push(ids.slice(i, i + 400));
          return chunks.reduce(function (pr, ch) {
            return pr.then(function () { var wb = F.writeBatch(fs); ch.forEach(function (r) { wb.delete(r); }); return wb.commit(); });
          }, Promise.resolve());
        }).then(function () {
          return F.deleteUser(u).catch(function (e) {
            if (N && e && e.code === "auth/requires-recent-login") return N.signIn().then(function (idToken) { return F.reauthenticateWithCredential(u, F.GoogleAuthProvider.credential(idToken)); }).then(function () { return F.deleteUser(u); });
            if (e && e.code === "auth/requires-recent-login") return F.reauthenticateWithPopup(u, new F.GoogleAuthProvider()).then(function () { return F.deleteUser(u); });
            throw e;
          });
        }).then(wipeDevice).then(function () { location.reload(); }).catch(function (e) {
          b.disabled = false;
          say(T("Couldn't finish deleting (", "Kunne ikke slette det hele (") + (e && (e.code || e.message) || "?") + T("). Check your connection and try again.", "). Tjek forbindelsen, og prøv igen."));
        });
      });
    });
  }
})();
