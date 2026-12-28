"""My Fitness test kit: shared helpers (Python Playwright + local Chromium)."""
import json, os, time, datetime, copy
from playwright.sync_api import sync_playwright  # noqa: F401  (re-exported)

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOCK_JS = open(os.path.join(KIT, "mock", "mockdb.js"), encoding="utf-8").read()
CHROME = "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"
WIDTH, HEIGHT = 412, 915          # Pixel 8 Pro-ish CSS viewport

SECTIONS = {"train": ["log", "plan", "saved"], "prog": ["prog"], "food": ["lib", "macro", "svfood"],
            "run": ["run"], "day": ["today"], "week": ["week"], "guide": ["guide"], "data": ["data"]}
TAB_BTN = {"plan": "tabPlan", "log": "tabLog", "prog": "tabProg", "saved": "tabSaved",
           "lib": "tabLib", "svfood": "tabSvFood", "macro": "tabMacro", "run": "tabRun", "today": "tabDay",
           "week": "tabWeek", "guide": "tabGuide", "data": "tabData"}


def launch(pw, headless=True):
    exe = CHROME if os.path.exists(CHROME) else None
    return pw.chromium.launch(headless=headless, executable_path=exe,
                              args=["--disable-background-networking", "--disable-component-update", "--no-first-run"])


class Store:
    """The shared mock database (one user's collection: doc id -> data)."""
    def __init__(self, docs=None):
        self.docs = copy.deepcopy(docs or {})
        self.ver = 1
        self.log = []                                   # (time, op, id) for debugging

    def bind(self, ctx):
        ctx.expose_binding("__mf_get", lambda src, i: copy.deepcopy(self.docs.get(i)))
        ctx.expose_binding("__mf_set", lambda src, i, d: self._set(i, d))
        ctx.expose_binding("__mf_del", lambda src, i: self._del(i))
        ctx.expose_binding("__mf_all", lambda src: {"docs": copy.deepcopy(self.docs), "ver": self.ver})

    def _set(self, i, d):
        self.docs[i] = d; self.ver += 1; self.log.append((time.time(), "set", i)); return True

    def _del(self, i):
        self.docs.pop(i, None); self.ver += 1; self.log.append((time.time(), "del", i)); return True

    def put(self, i, d):
        """Write from 'outside' (like db_write). Bumps the version so open pages get a snapshot."""
        self._set(i, copy.deepcopy(d))


def iso(d):
    return d.strftime("%Y-%m-%d")


def seed_docs(today=None):
    """A small, realistic account: 1 plan, foods + meal, period, week plan, a session,
    food + daily tracker entries for the last 3 days. Month docs carry per-item times."""
    t = today or datetime.date.today()
    d0, d1, d2 = iso(t), iso(t - datetime.timedelta(1)), iso(t - datetime.timedelta(2))
    mk = t.strftime("%Y-%m")
    now = int(time.time() * 1000) - 3600_000
    ex = lambda uid, n, g, s, rep: {"uid": uid, "name": n, "group": g, "sets": s, "rep": rep}
    plans = {"items": [{"id": "pl1", "name": "Push Pull Legs", "days": [
        {"id": "dA", "name": "Push", "exercises": [ex("e1", "Bench Press", "Chest", 3, "8-12"), ex("e2", "Overhead Press", "Shoulders", 3, "8-12")]},
        {"id": "dB", "name": "Pull", "exercises": [ex("e3", "Barbell Row", "Back", 3, "8-12"), ex("e4", "Biceps Curl", "Arms", 3, "10-15")]},
        {"id": "dC", "name": "Legs", "exercises": [ex("e5", "Squat", "Legs", 3, "5-8")]}]}], "_t": now}
    sess = {"date": d2, "done": True, "exercises": [
        {"uid": "x1", "name": "Bench Press", "group": "Chest", "sets": 3, "rep": "8-12", "weights": [80, 80, 80], "reps": [12, 12, 12]},
        {"uid": "x2", "name": "Overhead Press", "group": "Shoulders", "sets": 3, "rep": "8-12", "weights": [50, 50, 47.5], "reps": [9, 8, 10]}], "_t": now}
    favs = [
        {"id": "f1", "name": "Skyr (Rema)", "kcal": 63, "p": 11, "c": 4, "f": 0.2, "b": 100},
        {"id": "f2", "name": "Rugbrød", "kcal": 220, "p": 6, "c": 40, "f": 3, "b": 100},
        {"id": "f3", "name": "Proteinbar", "kcal": 200, "p": 20, "c": 18, "f": 7, "b": 0}]
    meal_items = [{"name": "Skyr (Rema) (250 g)", "kcal": 157.5, "p": 27.5, "c": 10, "f": 0.5},
                  {"name": "Rugbrød (100 g)", "kcal": 220, "p": 6, "c": 40, "f": 3}]
    foodlib = {"favs": favs, "meals": [{"id": "m1", "name": "Morgenmad - Skyr og rugbrød", "meal": "Breakfast", "items": meal_items}], "_t": now}
    food = {"items": [
        {"id": "a1", "date": d1, "meal": "Breakfast", "name": "Morgenmad - Skyr og rugbrød", "kcal": 377.5, "p": 33.5, "c": 50, "f": 3.5, "src": "m:m1", "items": meal_items},
        {"id": "a2", "date": d1, "meal": "Snack", "name": "Proteinbar", "kcal": 200, "p": 20, "c": 18, "f": 7, "src": "f:f3"},
        {"id": "a3", "date": d2, "meal": "Lunch", "name": "Rugbrød (150 g)", "kcal": 330, "p": 9, "c": 60, "f": 4.5, "src": "f:f2"}],
        "_u": {"a1": now, "a2": now, "a3": now}, "_d": {}, "_t": now}
    day = {"days": {d2: {"steps": 9000, "sleep": 450, "q": 7, "bw": 92.4},
                    d1: {"steps": 11500, "sleep": 420, "q": 8, "bw": 92.1, "water": 3.2, "note": "Good day"}},
           "_f": {d2: {"steps": now, "sleep": now, "q": now, "bw": now},
                  d1: {"steps": now, "sleep": now, "q": now, "bw": now, "water": now, "note": now}}, "_t": now}
    first = iso(t.replace(day=1))
    period = {"periods": [{"id": "p1", "from": first, "to": iso(t + datetime.timedelta(20)), "kcal": 2570, "protein": 200, "carbs": 150, "fat": 130}], "_t": now}
    week = {"days": {str(i): {"w": {"p": "pl1", "d": i % 3, "n": ["Push", "Pull", "Legs"][i % 3]} if i < 5 else None,
                              "f": [{"t": "m", "id": "m1", "n": "Morgenmad - Skyr og rugbrød"}, None, None]} for i in range(7)}, "_t": now}
    runs = {"items": [{"id": "r1", "date": d2, "name": "Run", "km": 5, "sec": 1650}], "_t": now}
    prefs = {"custom": [], "hidden": [], "stepGoal": 10000, "_t": now}
    return {"prefs": prefs, "plans": plans, "s_" + d2: sess, "foodlib": foodlib, "food_" + mk: food,
            "day_" + mk: day, "foodplan": period, "weekplan": week, "runs": runs}


def open_device(browser, html, store=None, lang="en", width=WIDTH, height=HEIGHT, wait=True, pre=""):
    """A new 'device' (browser context) showing the app. store=None -> local mode.
    Returns (ctx, page, errors). errors collects console errors + page errors (bg.webp filtered out)."""
    ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
    pre += "try{if(!sessionStorage.getItem('mf-seeded')){sessionStorage.setItem('mf-seeded','1');localStorage.setItem('liftlog-lang-v1',%s)}}catch(e){}\n" % json.dumps(lang)
    if store is None:
        pre += "window.__MF_NO_CLAUDE=true;\n"
    else:
        store.bind(ctx)
    ctx.add_init_script(pre + MOCK_JS)
    page = ctx.new_page()
    errs = []
    page.on("console", lambda m: m.type == "error" and "bg.webp" not in m.text and "ERR_FILE_NOT_FOUND" not in m.text and errs.append(m.text))
    page.on("pageerror", lambda e: errs.append("pageerror: %s" % e))
    page.goto("file://" + os.path.abspath(html))
    if wait:
        wait_ready(page)
    return ctx, page, errs


def wait_ready(page, timeout=15000):
    page.wait_for_selector('#home',state='visible', timeout=timeout)
    page.wait_for_timeout(800)


def home(page):
    page.dispatch_event('#navBar [data-nav="home"]', "click"); page.wait_for_timeout(250)


def open_tab(page, tab):
    sec = [s for s, ts in SECTIONS.items() if tab in ts][0]
    home(page)
    page.dispatch_event('[data-go="%s"]' % sec,'click'); page.wait_for_timeout(250)
    btn = page.query_selector("#" + TAB_BTN[tab])
    if btn and btn.is_visible():
        btn.click(); page.wait_for_timeout(300)


def overflow(page):
    """Horizontal overflow in px (0 = fine at this width)."""
    return page.evaluate("Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-window.innerWidth")


VISIBLE_TEXT_JS = r"""
() => {
  const out = [];
  const vis = el => { const s = getComputedStyle(el); const r = el.getBoundingClientRect();
    return s.display !== 'none' && s.visibility !== 'hidden' && (r.width > 0 || r.height > 0); };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) { const t = n.textContent.replace(/\s+/g, ' ').trim();
    if (t && n.parentElement && !n.parentElement.closest('script,style') && vis(n.parentElement)) out.push(t); }
  document.querySelectorAll('[placeholder],[aria-label],[title],option,optgroup[label]').forEach(el => {
    if (el.tagName !== 'OPTION' && el.tagName !== 'OPTGROUP' && !vis(el)) return;
    ['placeholder','aria-label','title','label'].forEach(a => { const v = el.getAttribute(a); if (v && v.trim()) out.push('@' + a + ':' + v.trim()); });
    if (el.tagName === 'OPTION' && el.textContent.trim()) out.push('@option:' + el.textContent.trim()); });
  return out;
}
"""


def texts(page):
    return page.evaluate(VISIBLE_TEXT_JS)


def click_if(page, sel, wait=300):
    el = page.query_selector(sel)
    if el and el.is_visible():
        el.click(); page.wait_for_timeout(wait); return True
    return False


def crawl(page, shots_dir=None, tag=""):
    """Visit every tab plus some open states. Returns list of (state, overflow_px, texts)."""
    out = []

    def snap(name):
        if shots_dir:
            os.makedirs(shots_dir, exist_ok=True)
            page.screenshot(path=os.path.join(shots_dir, "%s%s.png" % (tag, name)), full_page=True)
        out.append((name, overflow(page), texts(page)))

    home(page); snap("home")
    for sec, tabs in SECTIONS.items():
        for t in tabs:
            open_tab(page, t); snap(t)
            if t == "prog" and click_if(page, '.subtab[data-pt="weight"]'):
                snap("prog-weight"); click_if(page, '.subtab[data-pt="strength"]')
            if t == "macro" and click_if(page, '#perList [data-act="pered"]'):
                snap("macro-period-edit"); click_if(page, "#perCancel")
            if t == "lib":
                # My foods: one-off card with suggestions open, then Changes in food on a day with food (seed: yesterday)
                page.fill("#ofName", "r"); page.dispatch_event("#ofName", "input"); page.wait_for_timeout(200)
                snap("lib-oneoff-suggest")
                page.fill("#ofName", ""); page.dispatch_event("#ofName", "input")
                page.evaluate("document.activeElement && document.activeElement.blur()")
                y = iso(datetime.date.today() - datetime.timedelta(1))
                page.fill("#ofDate", y); page.dispatch_event("#ofDate", "change"); page.wait_for_timeout(300)
                if click_if(page, "[data-cf]") and page.query_selector(".cfbox"):
                    snap("lib-change-open"); click_if(page, "#cfCancel")
                page.click("#ofToday"); page.wait_for_timeout(200)
            if t == "guide":
                # Exercise guide: one exercise card and the plan view in the dialog
                if click_if(page, '.gbtn[data-gx="Incline Dumbbell Press"]', 500):
                    snap("guide-card"); click_if(page, "#gdClose")
                if click_if(page, "#gPlanBtn", 500):
                    snap("guide-plan"); click_if(page, "#gdClose")
            if t == "plan" and click_if(page, "#planTrains", 500):
                snap("plan-trains"); click_if(page, "#gdClose")
            if t == "week":
                page.evaluate("document.querySelectorAll('details.wkday').forEach(d=>d.open=true)")
                page.wait_for_timeout(200); snap("week-all-open")
    home(page)
    return out


SAME_IN_DANISH = {"Protein", "Reps", "Data", "Menu", "Snack", "Top", "My Fitness", "kcal", "kg", "g", "km",
                  "Dansk", "English", "Language / Sprog", "Core", "← Menu", "Protein (g)", "Protein g"}


def compare_langs(en_states, da_states, allow=()):
    """Texts identical in EN and DA on the same state = possibly untranslated.
    Ignores numbers/units (no run of 3+ letters) and the allow list. Texts found on every
    state (header, hidden selects) are reported once under "(every screen)"."""
    import re
    allow = set(allow) | SAME_IN_DANISH
    word = re.compile(r"[A-Za-zÆØÅæøå]{3,}")
    per = []
    for (n, _, te), (_, _, td) in zip(en_states, da_states):
        same = {s for s in set(te) & set(td)
                if s not in allow and s.split(":", 1)[-1] not in allow and word.search(s.split(":", 1)[-1])}
        per.append((n, same))
    common = set.intersection(*[s for _, s in per]) if per else set()
    issues = [("(every screen)", sorted(common))] if common else []
    issues += [(n, sorted(s - common)) for n, s in per if s - common]
    return issues
