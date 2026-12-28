"""Rename one of your own exercises (2026-12-21): Create Workout -> Add exercise -> "Rename selected exercise".
The name must follow everywhere: own-exercise list, hidden keys, saved plans, every logged workout (Progress/history), guide card."""
import sys, argparse, datetime, os, json, time
sys.path.insert(0, ".")
from mfkit import *

ap = argparse.ArgumentParser(); ap.add_argument("html"); ap.add_argument("--shots")
a = ap.parse_args()
res = []
def ck(n, ok, d=""):
    res.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else " - " + str(d)))

T = datetime.date.today()
D3, D5 = iso(T - datetime.timedelta(3)), iso(T - datetime.timedelta(5))
OLD, NEW = "Cable Y Rase", "Cable Y Raise"   # an own exercise (not built in), misspelled

def seed():
    docs = seed_docs(); now = int(time.time() * 1000) - 3600_000
    docs["prefs"]["custom"] = [{"group": "Shoulders", "name": OLD}, {"group": "Back", "name": "Odd Row"}]
    pl = docs["plans"]["items"][0]
    pl["days"][0]["exercises"].append({"uid": "e9", "name": OLD, "group": "Shoulders", "sets": 3, "rep": "12-15"})
    ex = lambda w: {"uid": "c" + str(w), "name": OLD, "group": "Shoulders", "sets": 2, "rep": "12-15", "weights": [w, w], "reps": [12, 15]}
    docs["s_" + D5] = {"date": D5, "done": True, "exercises": [ex(7.5)], "_t": now}
    docs["s_" + D3] = {"date": D3, "done": True, "exercises": [ex(10)], "_t": now}
    return docs

def names_in(store):
    out = {"prefs": [c["name"] for c in store.docs["prefs"]["custom"]],
           "plans": [e["name"] for d in store.docs["plans"]["items"][0]["days"] for e in d["exercises"]],
           "sess": [e["name"] for k in ("s_" + D5, "s_" + D3) for e in store.docs[k]["exercises"]]}
    return out

with sync_playwright() as pw:
    br = launch(pw)
    for lang in ("en", "da"):
        store = Store(seed())
        ca, pa, ea = open_device(br, a.html, store, lang=lang, height=1400)
        cb, pb, eb = open_device(br, a.html, store, lang=lang, height=1400)
        open_tab(pa, "plan")
        pa.select_option("#ppSel", "Chest|Barbell Bench Press"); pa.dispatch_event("#ppSel", "change"); pa.wait_for_timeout(100)
        ck(lang + " rename is disabled for a built-in exercise", pa.is_disabled("#ppRen"))
        ck(lang + " Workout tab picker has no rename", pa.query_selector("#plRen") is None)
        pa.select_option("#ppSel", "Shoulders|" + OLD); pa.dispatch_event("#ppSel", "change"); pa.wait_for_timeout(100)
        ck(lang + " rename is enabled for his own exercise", pa.is_enabled("#ppRen"))
        pa.click("#ppRen"); pa.wait_for_timeout(200)
        ck(lang + " rename box opens with the current name", pa.is_visible("#ppRenBox") and pa.input_value("#ppRenName") == OLD)
        ck(lang + " rename box fits at 412 px", overflow(pa) <= 0 and pa.evaluate("[...document.querySelectorAll('#ppRenBox .btn')].every(b=>b.getBoundingClientRect().height<50)"), overflow(pa))
        if a.shots:
            os.makedirs(a.shots, exist_ok=True); pa.mouse.move(0, 0); pa.locator("#pickPlan").screenshot(path=os.path.join(a.shots, lang + "-rename-open.png"))
        # clash with another exercise (any capitals) is refused
        pa.fill("#ppRenName", "barbell bench press"); pa.click("#ppRenSave"); pa.wait_for_timeout(300)
        ck(lang + " a name already in use is refused with a message", pa.is_visible("#ppRenBox") and "Barbell Bench Press" in pa.inner_text("#ppRenMsg") and names_in(store)["prefs"][0] == OLD, pa.inner_text("#ppRenMsg"))
        # cancel closes
        pa.click("#ppRenCancel"); pa.wait_for_timeout(150)
        ck(lang + " Cancel closes the box", pa.is_hidden("#ppRenBox"))
        # the real rename
        pa.click("#ppRen"); pa.wait_for_timeout(150); pa.fill("#ppRenName", "  Cable   Y Raise "); pa.click("#ppRenSave"); pa.wait_for_timeout(1800)
        msg = pa.inner_text("#ppRenMsg"); print("  msg:", msg)
        n = names_in(store)
        ck(lang + " own-exercise list renamed (spaces tidied)", NEW in n["prefs"] and OLD not in n["prefs"], n["prefs"])
        ck(lang + " saved plan renamed", NEW in n["plans"] and OLD not in n["plans"], n["plans"])
        ck(lang + " both logged workouts renamed", n["sess"] == [NEW, NEW], n["sess"])
        ck(lang + " message counts 2 workouts and 1 plan day", "2" in msg and "1" in msg and NEW in msg, msg)
        ck(lang + " picker now shows the new name selected", pa.input_value("#ppSel") == "Shoulders|" + NEW and pa.is_hidden("#ppRenBox"))
        ck(lang + " plan card shows the new name", NEW in pa.inner_text("#planList") and OLD not in pa.inner_text("#planList"))
        # Progress keeps the history under the new name
        open_tab(pa, "prog")
        opts = pa.evaluate("[...document.querySelectorAll('#progSel option')].map(o=>o.value)")
        ck(lang + " Progress lists the new name only", NEW in opts and OLD not in opts, opts)
        pa.select_option("#progSel", NEW); pa.dispatch_event("#progSel", "change"); pa.wait_for_timeout(300)
        ptxt = pa.inner_text("#paneProg")
        ck(lang + " Progress shows both sessions' history for it", "10" in ptxt and ("2 " in ptxt or "2\n" in ptxt or "sessions" in ptxt.lower() or "pas" in ptxt.lower()), ptxt[:300])
        # a built-in name, or an old name of a built-in one, is refused (any capitals)
        open_tab(pa, "plan"); pa.select_option("#ppSel", "Shoulders|" + NEW); pa.dispatch_event("#ppSel", "change"); pa.wait_for_timeout(100)
        pa.click("#ppRen"); pa.wait_for_timeout(100); pa.fill("#ppRenName", "standing calf raise"); pa.click("#ppRenSave"); pa.wait_for_timeout(300)
        ck(lang + " an old built-in name is refused too", "Calf Raise" in pa.inner_text("#ppRenMsg") and pa.is_visible("#ppRenBox"), pa.inner_text("#ppRenMsg"))
        pa.click("#ppRenCancel"); pa.wait_for_timeout(100)
        # second device follows
        open_tab(pb, "plan"); ok = False
        for _ in range(25):
            pb.wait_for_timeout(300)
            if pb.query_selector('#ppSel option[value="Shoulders|%s"]' % NEW) and not pb.query_selector('#ppSel option[value="Shoulders|%s"]' % OLD):
                ok = True; break
        ck(lang + " the other device gets the new name", ok)
        # reload: still renamed (nothing old written back)
        pa.reload(); wait_ready(pa); pa.wait_for_timeout(800)
        n = names_in(store)
        ck(lang + " after reload everything still has the new name", OLD not in json.dumps(n), n)
        ck(lang + " no errors", not ea and not eb, (ea, eb))
        ca.close(); cb.close()
    # case-only fix through "Add your own exercise" also renames history now
    store = Store(seed())
    ctx, p, e = open_device(br, a.html, store)
    open_tab(p, "plan")
    p.click("#pickPlan details.custom summary"); p.fill("#ppCName", "CABLE y rase"); p.select_option("#ppCGroup", "Shoulders"); p.click("#ppCBtn"); p.wait_for_timeout(1800)
    n = names_in(store)
    ck("en capitals fixed via Add your own exercise: history follows too", n["sess"] == ["CABLE y rase"] * 2 and n["prefs"][0] == "CABLE y rase" and "CABLE y rase" in n["plans"], n)
    ctx.close(); br.close()
print("%d/%d passed" % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
