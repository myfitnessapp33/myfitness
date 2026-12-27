"""The PWA build (pwa/ folder) with a stand-in Firebase (mock/fakefb.js served in place of fb.js).
    python3 pwa_test.py path/to/pwa_folder"""
import sys, os, json, time, datetime, threading, functools, http.server, socketserver
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mfkit import launch, sync_playwright, wait_ready, open_tab, home, iso, KIT, seed_docs

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "../../pwa")
FAKE = open(os.path.join(KIT, "mock", "fakefb.js"), encoding="utf-8").read()
MK = "day_" + datetime.date.today().strftime("%Y-%m")
res = []
def ck(n, ok, d=""): res.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else " - " + str(d)))

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
PORT = httpd.server_address[1]; threading.Thread(target=httpd.serve_forever, daemon=True).start()
URL = "http://127.0.0.1:%d/" % PORT

FS = {}
def bind(ctx):
    ctx.expose_binding("__fs_get", lambda s, p: FS.get(p))
    ctx.expose_binding("__fs_set", lambda s, p, d: FS.__setitem__(p, d) or True)
    ctx.expose_binding("__fs_del", lambda s, p: FS.pop(p, None) is not None or True)
    ctx.expose_binding("__fs_list", lambda s, pre: {k: v for k, v in FS.items() if k.startswith(pre + "/") and "/" not in k[len(pre) + 1:]})

def device(br, lang="en", sw=False):
    ctx = br.new_context(viewport={"width": 412, "height": 915}, service_workers="allow" if sw else "block")
    bind(ctx)
    ctx.add_init_script("try{if(!sessionStorage.getItem('s')){sessionStorage.setItem('s','1');localStorage.setItem('liftlog-lang-v1',%s)}}catch(e){}" % json.dumps(lang))
    ctx.route("**/fb.js", lambda r: r.fulfill(status=200, content_type="text/javascript", body=FAKE))
    p = ctx.new_page(); errs = []
    p.on("console", lambda m: m.type == "error" and "accounts.google" not in m.text and errs.append(m.text))
    p.on("pageerror", lambda e: errs.append("pageerror %s" % e))
    p.goto(URL); return ctx, p, errs

def skip(p):
    """a new account gets the welcome question (Simple / Standard / Everything): close it"""
    p.wait_for_timeout(700)
    if p.query_selector("#lvDlg") and p.evaluate("document.getElementById('lvDlg').open"): p.click("#lvClose"); p.wait_for_timeout(300)

def doc(uid, id):
    d = FS.get("users/%s/docs/%s" % (uid, id)); return json.loads(d["j"]) if d else None

with sync_playwright() as pw:
    br = launch(pw)
    # 1 sign-in screen, Danish
    ctx, p, errs = device(br, "da")
    p.wait_for_selector("#mfGate", state="visible", timeout=8000)
    ck("da sign-in screen in Danish", "Log ind med Google" in p.inner_text("#mfGate"), p.inner_text("#mfGate"))
    ctx.close()
    # 2 sign in -> app opens on an empty account
    ca, pa, ea = device(br)
    pa.wait_for_selector("#mfGate", state="visible", timeout=8000)
    ck("sign-in screen shown before sign-in, app not usable", pa.is_visible("#mfSignIn"))
    pa.click("#mfSignIn"); wait_ready(pa); skip(pa)
    ck("after sign-in the gate hides and the menu shows", pa.is_hidden("#mfGate") and pa.is_visible('#navBar [data-nav="train"]'))
    # 3 save something
    open_tab(pa, "today"); pa.fill("#tdSteps", "7000"); pa.dispatch_event("#tdSteps", "input")
    pa.evaluate("document.activeElement&&document.activeElement.blur()")
    for _ in range(30):
        pa.wait_for_timeout(300)
        d = doc("uA", MK)
        if d and (d.get("days", {}).get(iso(datetime.date.today())) or {}).get("steps") == 7000: break
    raw = FS.get("users/uA/docs/" + MK)
    ck("an edit is saved under users/<uid>/docs as JSON text", raw and isinstance(raw.get("j"), str) and list(raw.keys()) == ["j"] and doc("uA", MK)["days"][iso(datetime.date.today())]["steps"] == 7000, raw)
    # 4 second device sees it
    cb, pb, eb = device(br)
    pb.wait_for_selector("#mfGate", state="visible", timeout=8000); pb.click("#mfSignIn"); wait_ready(pb)
    open_tab(pb, "today"); ok = False
    for _ in range(20):
        pb.wait_for_timeout(300)
        if pb.input_value("#tdSteps") == "7000": ok = True; break
    ck("a second device signed in to the same account sees it", ok, pb.input_value("#tdSteps"))
    cb.close()
    # 5 export downloads a file
    open_tab(pa, "data")
    with pa.expect_download(timeout=8000) as dl:
        pa.click("#exportBtn")
    name = dl.value.suggested_filename; body = open(dl.value.path(), encoding="utf-8").read()
    ck("Export downloads a backup file", name.startswith("my-fitness-backup-") and json.loads(body).get("app") == "My Fitness" and json.loads(body)["daily"], name)
    # 6 account panel + sign out (two-tap) clears this device
    import re as _re
    want = "My Fitness v. %s (web)" % _re.search(r'VERSION = "mf-([^"]+)"', open(os.path.join(ROOT, "sw.js"), encoding="utf-8").read()).group(1)
    ck("the version number in Settings is the one in sw.js", pa.text_content("#mfVer") == want, (pa.text_content("#mfVer"), want))
    pa.locator("#mfVer").scroll_into_view_if_needed(); pa.screenshot(path="/tmp/ver.png")
    ck("Data shows the account and who is signed in", pa.is_visible("#mfAccount") and "a@example.com" in pa.inner_text("#mfWho"))
    pa.screenshot(path="/tmp/pwa-settings.png", full_page=True)
    pa.click("#mfSignOut"); pa.wait_for_timeout(200)
    ck("sign out needs a second tap", pa.is_hidden("#mfGate") and "again" in pa.inner_text("#mfSignOut").lower())
    pa.click("#mfSignOut")
    pa.wait_for_selector("#mfGate", state="visible", timeout=8000)
    ls = pa.evaluate("[localStorage.getItem('liftlog-outbox-v1'),localStorage.getItem('mf-owner')]")
    ck("after sign out: sign-in screen, outbox and owner cleared", ls == [None, None], ls)
    ca.close()
    # 7 another person on the same phone never gets the first person's unsynced edits
    cc, pc, ec = device(br)
    pc.wait_for_selector("#mfGate", state="visible", timeout=8000); pc.click("#mfSignIn"); wait_ready(pc); skip(pc)
    open_tab(pc, "today")
    pc.evaluate("window.__offline=true"); pc.fill("#tdNote", "A's private note"); pc.dispatch_event("#tdNote", "input")
    pc.evaluate("document.activeElement&&document.activeElement.blur()"); pc.wait_for_timeout(1500)
    had = pc.evaluate("localStorage.getItem('liftlog-outbox-v1')")
    # A's session ends without a proper sign-out (e.g. signed out elsewhere); B signs in on this phone
    pc.evaluate("localStorage.removeItem('fake-fb-user');window.__fakeNextUser={uid:'uB',email:'b@example.com'}")
    pc.reload(); pc.evaluate("window.__fakeNextUser={uid:'uB',email:'b@example.com'}")
    pc.wait_for_selector("#mfGate", state="visible", timeout=8000); pc.click("#mfSignIn"); wait_ready(pc); skip(pc)
    pc.evaluate("window.dispatchEvent(new Event('online'))"); pc.wait_for_timeout(2500)
    bday = doc("uB", MK) or {}
    leaked = "A's private note" in json.dumps(bday)
    ck("someone else signing in on the same phone does not get A's unsynced edits", had and "private note" in had and not leaked, (bool(had), bday))
    ck("B starts with an empty account (A's data not shown)", pc.evaluate("(()=>{var s=document.querySelector('#tdSteps');return s?s.value:''})()") == "")
    # 8b Scan label: on-device text recognition fills the Save a food form
    lab = br.new_page(device_scale_factor=2.5)
    lab.set_content("<html><body style='margin:0;background:#cfc6b4'><div id=w style='padding:30px;display:inline-block'><div style='background:#fbfaf6;padding:16px;border:2px solid #222;font:15px Arial;transform:rotate(1.5deg)'><b>N\u00e6ringsindhold pr. 100 g</b><table style='border-collapse:collapse;min-width:300px'>"
        + "".join("<tr><td style='border-top:1px solid #333;padding:3px 8px'>%s</td><td style='border-top:1px solid #333;padding:3px 8px;text-align:right'>%s</td></tr>" % r for r in
                  [("Energi","1550 kJ / 370 kcal"),("Fedt","12 g"),("heraf m\u00e6ttede fedtsyrer","2,1 g"),("Kulhydrat","50 g"),("heraf sukkerarter","5,0 g"),("Protein","10 g"),("Salt","1,2 g")])
        + "</table></div></div></body></html>")
    lab.locator("#w").screenshot(path="/tmp/label-test.jpg", type="jpeg", quality=75); lab.close()
    open_tab(pc, "lib")
    ck("Scan label button shows in the real app and asks for the camera", pc.is_visible("#scanBtn") and pc.get_attribute("#scanFile", "capture") == "environment")
    pc.set_input_files("#scanFile", "/tmp/label-test.jpg")
    for _ in range(60):
        pc.wait_for_timeout(500)
        if pc.input_value("#libKcal"): break
    got = [pc.input_value(x) for x in ("#libBasis", "#libKcal", "#libP", "#libC", "#libF")]
    ck("a label photo fills the form (per 100 g, 370 kcal, P 10, C 50, F 12)", got == ["100", "370", "10", "50", "12"], (got, pc.inner_text("#scanMsg")))
    print("  scan message:", pc.inner_text("#scanMsg"))
    # 8c Exercise guide: the drawings load under the CSP and a card opens (CSP errors would show in "no console errors")
    open_tab(pc, "guide"); pc.click('.gbtn[data-gx="Back Squat"]'); pc.wait_for_timeout(600)
    art = pc.evaluate("Promise.all(['art/front.webp','art/back.webp','art/front-mask.png','art/back-mask.png','art/arm-front.webp','art/arm-back.webp','art/arm-side.webp','art/arm-front-mask.png','art/arm-back-mask.png','art/arm-side-mask.png'].map(u=>new Promise(r=>{const i=new Image();i.onload=()=>r(i.naturalWidth===1024);i.onerror=()=>r(false);i.src=u})))")
    ck("exercise guide: card opens and the drawings load", pc.evaluate("document.getElementById('gDlg').open && document.querySelectorAll('#gdBody svg image').length === 4") and all(art), art)
    pc.keyboard.press("Escape")
    # 8 delete account
    open_tab(pc, "today"); pc.fill("#tdSteps", "1234"); pc.dispatch_event("#tdSteps", "input"); pc.evaluate("document.activeElement.blur()"); pc.wait_for_timeout(1500)
    nb = len([k for k in FS if k.startswith("users/uB/")])
    open_tab(pc, "data"); pc.click("#mfDelete"); pc.wait_for_timeout(200)
    ck("delete account needs a second tap", "again" in pc.inner_text("#mfDelete").lower() and nb > 0, nb)
    pc.click("#mfDelete"); pc.wait_for_selector("#mfGate", state="visible", timeout=8000)
    ck("delete account removes all of B's data and the account, A's data untouched",
       not [k for k in FS if k.startswith("users/uB/")] and doc("uA", MK) is not None and pc.evaluate("localStorage.getItem('fake-fb-user')") is None,
       [k for k in FS if k.startswith("users/uB/")])
    errs_all = ea + ec
    ck("no console errors (CSP included)", not errs_all, errs_all)
    cc.close()
    # 9 offline: the app shell opens from the service worker
    cd, pd, ed = device(br, sw=True)
    pd.wait_for_selector("#mfGate", state="visible", timeout=8000)
    for _ in range(30):
        pd.wait_for_timeout(300)
        if pd.evaluate("navigator.serviceWorker && navigator.serviceWorker.getRegistration().then(r=>!!(r&&r.active))"): break
    pd.reload(); pd.wait_for_timeout(800)
    ctl = pd.evaluate("!!navigator.serviceWorker.controller")
    cd.set_offline(True); pd.reload(); pd.wait_for_timeout(1500)
    shell = pd.evaluate("!!document.querySelector('#mfGate') && !!document.querySelector('[data-go=\"train\"]')")
    ck("service worker controls the page", ctl)
    ck("offline: the app opens from the device (sign-in screen + app shell)", shell)
    cd.set_offline(False)
    man = pd.evaluate("fetch('manifest.webmanifest').then(r=>r.json())")
    icons = pd.evaluate("Promise.all(['icons/icon-192.png','icons/icon-512.png','icons/icon-maskable-512.png','icons/icon-180.png','fonts.css'].map(u=>fetch(u).then(r=>r.ok)))")
    ck("manifest and icons load", man.get("display") == "standalone" and all(icons), (man.get("display"), icons))
    cached = pd.evaluate("caches.keys().then(ks=>Promise.all(ks.map(k=>caches.open(k).then(c=>c.keys()).then(rs=>rs.map(r=>r.url))))).then(a=>[].concat(...a).filter(u=>u.indexOf('/art/')>=0).length)")
    ck("the guide's drawings (whole body + 3 arm close-ups) are kept on the device for offline use", cached == 10, cached)
    cd.close()
    # 10 an account with more than 1000 saved items: newest and oldest workout and the week plan are there
    T = datetime.date.today(); day = lambda i: iso(T - datetime.timedelta(i)); big = seed_docs()
    for i in range(3, 1503):
        big["s_" + day(i)] = {"date": day(i), "done": True, "_t": 1, "exercises": [{"uid": "u%d" % i, "name": "Bench Press", "group": "Chest", "sets": 1, "rep": "8-12", "weights": [60], "reps": [8]}]}
    for k, v in big.items(): FS["users/uC/docs/" + k] = {"j": json.dumps(v)}
    ce, pe, ee = device(br); pe.evaluate("window.__fakeNextUser={uid:'uC',email:'c@example.com'}")
    pe.wait_for_selector("#mfGate", state="visible", timeout=8000); pe.click("#mfSignIn"); wait_ready(pe); pe.wait_for_timeout(1500)
    def has(d):
        open_tab(pe, "log"); pe.fill("#dateInput", d); pe.dispatch_event("#dateInput", "change"); pe.wait_for_timeout(250)
        return pe.inner_text("#sumEx") != "0"
    ck("over 1000 saved items: newest, middle and oldest workout are there", has(day(2)) and has(day(700)) and has(day(1502)))
    open_tab(pe, "week"); wk = " ".join(pe.evaluate("[...document.querySelectorAll('#weekBody .wksum')].map(s=>s.textContent)"))
    ck("over 1000 saved items: the week plan is there, nothing deleted, no errors", "Push" in wk and all("users/uC/docs/" + k in FS for k in big) and not ee, (wk[:80], ee))
    ce.close()
    br.close()
httpd.shutdown()
print("%d/%d passed" % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
