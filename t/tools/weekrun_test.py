"""Run as a day activity in the Weekly Overview (2026-12-22)."""
import sys, datetime
sys.path.insert(0, ".")
from mfkit import *

HTML = sys.argv[1] if len(sys.argv) > 1 else "../../index.html"
T = datetime.date.today(); I = T.weekday(); K0 = iso(T - datetime.timedelta(I))
res = []
def ck(n, ok, d=""):
    res.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else " - " + str(d)))

with sync_playwright() as pw:
    br = launch(pw)
    for lang in ("en", "da"):
        RUN = "Run" if lang == "en" else "Løb"
        store = Store(seed_docs())
        ca, pa, ea = open_device(br, HTML, store, lang=lang)
        cb, pb, eb = open_device(br, HTML, store, lang=lang)
        open_tab(pa, "week")
        pa.evaluate("document.querySelector('details.wkday[data-day=\"%d\"]').open=true" % I); pa.wait_for_timeout(100)
        lab = pa.inner_text('label[for="wkW%d"]' % I)
        ck(lang + " the dropdown is called Activity of the day", lab == ("Activity of the day" if lang == "en" else "Dagens aktivitet"), lab)
        opts = pa.evaluate("[...document.querySelector('#wkW%d').options].map(o=>[o.value,o.textContent])" % I)
        ck(lang + " Run is offered right after Rest day", opts[1] == ["run", RUN], opts[:3])
        pa.select_option("#wkW%d" % I, "run"); pa.wait_for_timeout(1500)
        d = store.docs["weekplan"]["weeks"][K0]["days"][str(I)]
        ck(lang + " a planned run is saved as {r:1}", d["w"] == {"r": 1}, d)
        summ = pa.inner_text('details.wkday[data-day="%d"] .wksum' % I)
        ck(lang + " the day's summary says Run", RUN in summ, summ)
        ck(lang + " Run stays selected", pa.input_value("#wkW%d" % I) == "run")
        home(pa); tc = pa.inner_text("#todayCard")
        ck(lang + " the Today card shows the planned run with Open Running", RUN in tc and pa.is_visible("#tcRun") and pa.query_selector("#tcWo") is None, tc[:200])
        pa.click("#tcRun"); pa.wait_for_timeout(300)
        ck(lang + " Open Running opens the Running tab", pa.is_visible("#paneRun") if pa.query_selector("#paneRun") else pa.evaluate("!!document.querySelector('#tabRun[aria-selected=\"true\"], #tabRun.on')"))
        # the other device sees it, a reload keeps it
        open_tab(pb, "week"); ok = False
        for _ in range(20):
            pb.wait_for_timeout(300)
            if pb.input_value("#wkW%d" % I) == "run": ok = True; break
        ck(lang + " the other device sees the planned run", ok)
        pa.reload(); wait_ready(pa); open_tab(pa, "week")
        ck(lang + " still a run after reload", pa.input_value("#wkW%d" % I) == "run")
        # back to a workout: the Today card's Load workout returns
        o2 = pa.evaluate("[...document.querySelector('#wkW%d').options].map(o=>o.value)" % I)
        pa.select_option("#wkW%d" % I, o2[2]); pa.wait_for_timeout(1500)
        home(pa)
        ck(lang + " switching back to a workout shows Load workout again", pa.is_visible("#tcWo") and pa.query_selector("#tcRun") is None)
        ck(lang + " no errors, no overflow", not ea and not eb and overflow(pa) == 0, (ea, eb))
        ca.close(); cb.close()
    br.close()
print("%d/%d passed" % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
