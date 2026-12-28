"""Two devices on one account (mock db): checks per-item saving / merging."""
import sys, time, argparse, datetime
from mfkit import *

ap = argparse.ArgumentParser()
ap.add_argument("html")
ap.add_argument("--lang", default="en")
a = ap.parse_args()

TODAY = datetime.date.today()
MK = "day_" + TODAY.strftime("%Y-%m")
FK = "food_" + TODAY.strftime("%Y-%m")
D = iso(TODAY)
YEST = iso(TODAY - datetime.timedelta(1))
results = []


PUMP = []   # a page to wait on: the mock db is answered from Python, so never time.sleep()


def pause(secs):
    PUMP[-1].wait_for_timeout(int(secs * 1000))


def until(fn, secs=20):
    end = time.time() + secs
    while time.time() < end:
        try:
            if fn():
                return True
        except Exception:
            pass
        pause(0.3)
    return False


def day_val(store, field):
    return ((store.docs.get(MK) or {}).get("days", {}).get(D) or {}).get(field)


def tracker(page):
    open_tab(page, "today")


def typ(page, sel, val):
    """Type into a field, then leave it (the app never overwrites the field that has focus)."""
    page.fill(sel, str(val)); page.dispatch_event(sel, "input")
    page.evaluate("document.activeElement && document.activeElement.blur()"); page.wait_for_timeout(1200)


def kick(page):
    """Make a device retry its outbox now (instead of the 15 s timer)."""
    page.evaluate("window.dispatchEvent(new Event('online'))")


def check(name, ok, detail=""):
    results.append(ok); print(("PASS " if ok else "FAIL ") + name + (" - " + detail if detail and not ok else ""))


def two(br):
    store = Store(seed_docs())
    ca, pa, ea = open_device(br, a.html, store, lang=a.lang)
    cb, pb, eb = open_device(br, a.html, store, lang=a.lang)
    tracker(pa); tracker(pb)
    PUMP.append(pa)
    return store, (ca, pa, ea), (cb, pb, eb)


with sync_playwright() as pw:
    br = launch(pw)

    # 1 stale device adds a different field
    store, (ca, pa, _), (cb, pb, _) = two(br)
    pb.evaluate("window.__pause=true")
    typ(pa, "#tdSteps", 7000)
    typ(pb, "#tdNote", "note from B")
    pb.evaluate("window.__pause=false")
    ok = until(lambda: day_val(store, "steps") == 7000 and day_val(store, "note") == "note from B")
    ok = ok and until(lambda: pa.input_value("#tdNote") == "note from B" and pb.input_value("#tdSteps") == "7000")
    check("1 stale device adds another field: both kept", ok, str((store.docs.get(MK) or {}).get("days", {}).get(D)))
    ca.close(); cb.close()

    # 2 same field, newer wins
    store, (ca, pa, _), (cb, pb, _) = two(br)
    pb.evaluate("window.__pause=true")
    typ(pa, "#tdSteps", 5000)
    pause(0.5)
    typ(pb, "#tdSteps", 9000)            # later edit on the stale device
    pb.evaluate("window.__pause=false")
    ok = until(lambda: day_val(store, "steps") == 9000) and until(lambda: pa.input_value("#tdSteps") == "9000")
    check("2 same field on both: newer change wins", ok, "store steps=%s" % day_val(store, "steps"))
    ca.close(); cb.close()

    # 3 offline older edit loses + note
    store, (ca, pa, _), (cb, pb, _) = two(br)
    pb.evaluate("window.__offline=true")
    typ(pb, "#tdSteps", 1000)            # older, offline
    pause(0.5)
    typ(pa, "#tdSteps", 2000)            # newer, online
    until(lambda: day_val(store, "steps") == 2000, 5)
    pb.evaluate("window.__offline=false"); kick(pb)
    ok = until(lambda: pb.input_value("#tdSteps") == "2000") and day_val(store, "steps") == 2000
    note = until(lambda: "other device" in pb.inner_text("#status") or "anden enhed" in pb.inner_text("#status"), 6)
    check("3 offline older edit loses to newer", ok, "store=%s B shows %s" % (day_val(store, "steps"), pb.input_value("#tdSteps")))
    check("3b 'Updated from your other device' note shown", note)
    ca.close(); cb.close()

    # 4 food removal on A + food added on stale B
    store, (ca, pa, _), (cb, pb, _) = two(br)
    pb.evaluate("window.__pause=true")
    # A: remove yesterday's Proteinbar (a2) through Changes in food on My foods (two-tap)
    open_tab(pa, "lib")
    pa.fill("#ofDate", YEST); pa.dispatch_event("#ofDate", "change"); pa.wait_for_timeout(300)
    pa.click('[data-cf="a2"]'); pa.wait_for_timeout(300)
    pa.click("#cfDel"); pa.wait_for_timeout(200); pa.click("#cfDel"); pa.wait_for_timeout(1200)
    # B (stale): add a one-off food today on My foods
    open_tab(pb, "lib")
    for sel, v in (("#ofName", "Banan"), ("#ofKcal", "105"), ("#ofP", "1"), ("#ofC", "27"), ("#ofF", "0.3")):
        pb.fill(sel, v); pb.dispatch_event(sel, "input")
    pb.evaluate("document.activeElement && document.activeElement.blur()")
    pb.click("#ofAdd"); pb.wait_for_timeout(1200)
    pb.evaluate("window.__pause=false")
    names = lambda: [i["name"] for i in (store.docs.get(FK) or {}).get("items", [])]
    ok = until(lambda: "Banan" in names() and "Proteinbar" not in names())
    check("4 removal on A + add on stale B: both kept", ok, str(names()))
    ca.close(); cb.close()

    # 5 offline edit replayed from the outbox after reload
    store, (ca, pa, _), (cb, pb, _) = two(br)
    pb.evaluate("window.__offline=true")
    typ(pb, "#tdSteps", 4321)
    pb.reload(); wait_ready(pb)           # reload clears __offline -> online again
    kick(pb)
    ok = until(lambda: day_val(store, "steps") == 4321) and until(lambda: (tracker(pa) or True) and pa.input_value("#tdSteps") == "4321", 8)
    check("5 offline edit replayed from outbox after reload", ok, "store steps=%s" % day_val(store, "steps"))
    ca.close(); cb.close()

    br.close()

print("%d/%d passed" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
