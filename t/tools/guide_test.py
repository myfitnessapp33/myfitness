"""Exercise guide checks (Menu card, exercise cards, the i buttons in Create Workout, "What does this plan train?").

    python3 guide_test.py path/to/index.html [--shots dir]

The page's folder must hold art/front.webp, art/back.webp, art/front-mask.png, art/back-mask.png (as in the artifact).
"""
import sys, argparse, json, os
from mfkit import *

ap = argparse.ArgumentParser(); ap.add_argument("html"); ap.add_argument("--shots")
a = ap.parse_args()
ok = tot = 0
def check(name, cond, info=""):
    global ok, tot
    tot += 1; ok += bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (("  " + str(info)) if (info and not cond) else ""))
def shot(page, name, el=None):
    if not a.shots: return
    os.makedirs(a.shots, exist_ok=True)
    p = os.path.join(a.shots, name + ".png")
    (page.query_selector(el) if el else page).screenshot(path=p)
DLG = """() => { const d = document.getElementById('gDlg'); const b = document.getElementById('gdBody');
  const figs = [...b.querySelectorAll('.gmaps figure')].map(f => { const r = f.querySelector('svg').getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)] });
  return { open: d.open, title: document.getElementById('gdTitle').textContent, figs: figs,
    paths: b.querySelectorAll('.gz path').length, chips: [...b.querySelectorAll('.gchips span')].map(s => s.textContent),
    cues: b.querySelectorAll('.gcues li').length, over: d.scrollWidth - d.clientWidth, text: b.innerText, raw: b.textContent, col: !!b.querySelector('.gcol'),
    imgs: [...b.querySelectorAll('svg image')].map(i => i.getAttribute('href')) } }"""
# the user's own exercises as of 2026-12-20 (26 have a guide; Lying Flippers is hidden and has none)
MINE = [("Arms","Incline Dumbbell Curl"),("Chest","Cable Fly"),("Chest","Cable Fly - Low to High"),("Chest","Cable Fly - High to Low"),
  ("Arms","1 Hand Triceps Pulldown"),("Shoulders","Cable Front Raise"),("Shoulders","Cable Lateral Raise"),("Back","Lat Pulldown - Neutral Grip"),
  ("Back","Lat Pulldown - Close Grip"),("Back","Chest Supported Row - High"),("Back","Lat Pulldown - Muscle Up"),("Back","1 Handed Lat Pull"),
  ("Legs","Leg Curl"),("Shoulders","Dumbbell Lateral Raise"),("Shoulders","High Incline Press"),("Arms","1 Hand Cable Curl"),("Core","Lying Leg Raise"),
  ("Core","Lying Flippers"),("Core","Toes To Bar"),("Core","Sit Ups"),("Back","Muscle Ups"),("Shoulders","Cuffed Lateral Raise"),("Chest","Chest Dips BW"),
  ("Shoulders","Archer Pulls"),("Legs","Lunges"),("Back","Shrugs"),("Chest","Chest Press")]
IMGS_OK = """() => Promise.all(['art/front.webp','art/back.webp','art/front-mask.png','art/back-mask.png','art/arm-front.webp','art/arm-back.webp','art/arm-side.webp','art/arm-front-mask.png','art/arm-back-mask.png','art/arm-side-mask.png'].map(u => new Promise(r => { const i = new Image(); i.onload = () => r(i.naturalWidth === 1024 && i.naturalHeight === 1536); i.onerror = () => r(false); i.src = u })))"""

with sync_playwright() as pw:
    br = launch(pw)
    docs = seed_docs(); docs["prefs"]["custom"] = [{"group": g, "name": n} for g, n in MINE]; docs["prefs"]["hidden"] = ["Core|Lying Flippers"]
    store = Store(docs)
    ctx, page, errs = open_device(br, a.html, store, height=1400)
    check("art files load at 1024x1536 (whole body + 3 arm close-ups)", all(page.evaluate(IMGS_OK)))
    # ---- Menu card and list
    check("Menu has an Exercise guide card", page.query_selector('[data-go="guide"]') is not None)
    open_tab(page, "guide")
    n = page.eval_on_selector_all(".gbtn", "e => e.length")
    check("guide lists all 108 built-in entries (107 exercises, Dumbbell Pullover in Chest and Back)", n == 108, n)
    mine = page.eval_on_selector_all('.gbtn[data-g="Back"]', "e => e.map(b => b.dataset.gx)")
    check("his exercises (built-in now) sit in their group, A-Z", "Lat Pulldown - Muscle Up" in mine and mine == sorted(mine, key=str.lower), mine)
    heads = page.eval_on_selector_all("#gList h3.ghd", "e => e.map(h => h.textContent)")
    chips = page.eval_on_selector_all("#gFilter .chip", "e => e.map(c => c.textContent)")
    check("groups A-Z in English (headings and filter chips)", heads == ["Arms", "Back", "Chest", "Core", "Legs", "Shoulders"] and chips == ["All"] + heads, (heads, chips))
    shot(page, "en-guide-list")
    page.click('#gFilter [data-g="Arms"]'); page.wait_for_timeout(150)
    check("filter Arms shows 14", page.eval_on_selector_all(".gbtn", "e => e.length") == 14, page.eval_on_selector_all(".gbtn", "e => e.length"))
    page.click('#gFilter [data-g="All"]'); page.wait_for_timeout(150)
    names = page.eval_on_selector_all(".gbtn", "e => e.map(b => b.dataset.gx)")
    bad = []
    for nm in names:
        page.click('.gbtn[data-gx="%s"]' % nm); page.wait_for_timeout(120)
        d = page.evaluate(DLG)
        if not (d["open"] and d["title"] == nm and d["figs"] and d["paths"] and d["chips"] and d["cues"] == 3 and d["over"] <= 0
                and "Common mistake" in d["raw"] and "Variation" in d["raw"]):
            bad.append((nm, d["figs"], d["paths"], len(d["chips"]), d["cues"], d["over"]))
        if len(d["figs"]) == 2 and not d["col"] and abs(d["figs"][0][1] - d["figs"][1][1]) > 2:
            bad.append((nm, "views differ in height", d["figs"]))
        if any(f[1] > 302 for f in d["figs"]):
            bad.append((nm, "taller than 300 px", d["figs"]))
        page.keyboard.press("Escape"); page.wait_for_timeout(80)
    check("every exercise card opens with map, chips, 3 cues, mistake, variation, no overflow", not bad, bad[:6])
    check("Escape closes the card", not page.evaluate("document.getElementById('gDlg').open"))
    # specific cards
    page.click('.gbtn[data-gx="Hammer Curl"]'); page.wait_for_timeout(200)
    d = page.evaluate(DLG); shot(page, "en-card-hammer", "#gDlg")
    check("Hammer Curl: the front arm close-up only, 4 zones", len(d["figs"]) == 1 and d["paths"] == 4, (d["figs"], d["paths"]))
    check("Hammer Curl chips: high first", set(d["chips"][:2]) == {"Brachioradialis", "Brachialis"}, d["chips"])
    page.keyboard.press("Escape")
    IMGS = "() => [...document.querySelectorAll('#gdBody .gmaps svg > image')].map(i => i.getAttribute('href'))"
    for nm, want in (("Hammer Curl", ["art/arm-front.webp"]), ("Barbell Curl", ["art/arm-front.webp"]), ("Triceps Pushdown", ["art/arm-back.webp"]),
                     ("Lateral Raise", ["art/arm-side.webp"]), ("Front Raise", ["art/arm-side.webp", "art/arm-front.webp"]),
                     ("Barbell Bench Press", ["art/front.webp", "art/back.webp"]), ("Back Squat", ["art/front.webp", "art/back.webp"])):
        page.click('.gbtn[data-gx="%s"]' % nm); page.wait_for_timeout(150)
        got = page.evaluate(IMGS)
        check("%s uses %s" % (nm, " + ".join(w.split("/")[1] for w in want)), got == want, got)
        if nm == "Lateral Raise": shot(page, "en-card-lateral", "#gDlg")
        page.keyboard.press("Escape"); page.wait_for_timeout(80)
    page.click('.gbtn[data-gx="Back Squat"]'); page.wait_for_timeout(200)
    d = page.evaluate(DLG); shot(page, "en-card-squat", "#gDlg")
    check("Back Squat: front and back, same height", len(d["figs"]) == 2 and abs(d["figs"][0][1] - d["figs"][1][1]) <= 2, d["figs"])
    page.keyboard.press("Escape")
    page.click('.gbtn[data-gx="Incline Dumbbell Press"]'); page.wait_for_timeout(200)
    shot(page, "en-card-incline", "#gDlg")
    page.keyboard.press("Escape")
    page.click('.gbtn[data-gx="Barbell Bench Press"]'); page.wait_for_timeout(200)
    page.click("#gdBody .glink"); page.wait_for_timeout(200)
    check("variation link opens that exercise", page.evaluate(DLG)["title"] == "Incline Barbell Bench Press")
    page.keyboard.press("Escape")
    page.click('.gbtn[data-gx="Cable Lateral Raise"]'); page.wait_for_timeout(200); page.click("#gdBody .glink"); page.wait_for_timeout(200)
    check("variation link between his own exercises (Cable Lateral Raise -> Cuffed Lateral Raise)", page.evaluate(DLG)["title"] == "Cuffed Lateral Raise")
    shot(page, "en-card-cuffed", "#gDlg")
    page.keyboard.press("Escape")
    page.click('.gbtn[data-gx="Lat Pulldown - Muscle Up"]'); page.wait_for_timeout(200); shot(page, "en-card-lpmu", "#gDlg")
    page.keyboard.press("Escape")
    page.click('.gbtn[data-gx="Cable Fly - Low to High"]'); page.wait_for_timeout(200)
    d = page.evaluate(DLG); shot(page, "en-card-lowhigh", "#gDlg")
    check("Low to High fly: upper chest high", d["chips"][0] == "Upper chest", d["chips"])
    page.mouse.click(5, 5); page.wait_for_timeout(150)
    check("tap outside closes the card", not page.evaluate("document.getElementById('gDlg').open"))
    # plan view from the guide page (seeded plan: Bench Press, Overhead Press, Barbell Row, Biceps Curl, Squat)
    page.click("#gPlanBtn"); page.wait_for_timeout(250)
    d = page.evaluate(DLG); shot(page, "en-plan-view", "#gDlg")
    check("plan view: whole body front + back", len(d["figs"]) == 2 and d["paths"] > 0, d["figs"])
    check("plan view counts sets (Overhead Press 3 sets -> front shoulder 3)", "Front shoulder\n3 sets" in d["text"] or "Front shoulder\t3 sets" in d["text"], d["text"][:400])
    check("plan view lists exercises without a guide", "not counted: Bench Press, Biceps Curl, Squat" in d["text"], d["text"][-200:])
    check("plan view lists muscles not trained", "Not trained" in d["raw"] and "Calves" in d["raw"])
    page.click('#gdBody [data-pd="1"]'); page.wait_for_timeout(200)
    d = page.evaluate(DLG)
    check("day chip shows one day (Pull: Barbell Row)", "Sets on this day" in d["text"] and "Lats\n1.5 sets" not in d["text"] and "Lats\n3 sets" in d["text"], d["text"][:300])
    page.keyboard.press("Escape")
    # ---- Create Workout
    open_tab(page, "plan")
    check("i only on exercises with a guide (Push day: Overhead Press, not Bench Press)", page.eval_on_selector_all('#planList [data-act="pinfo"]', "e => e.map(b => b.dataset.n)") == ["Overhead Press"])
    page.select_option("#ppSel", "Chest|Barbell Bench Press"); page.wait_for_timeout(100)
    check("picker i enabled for a built-in exercise", page.is_enabled("#ppInfo"))
    page.click("#ppInfo"); page.wait_for_timeout(200)
    check("picker i opens the card", page.evaluate(DLG)["title"] == "Barbell Bench Press")
    page.keyboard.press("Escape")
    page.click("#ppAdd"); page.wait_for_timeout(300)
    nb = page.eval_on_selector_all('#planList [data-act="pinfo"]', "e => e.length")
    check("added exercise shows an i", nb == 2, nb)
    shot(page, "en-create-workout", "#daysPanel")
    page.click('#planList [data-act="pinfo"][data-n="Barbell Bench Press"]'); page.wait_for_timeout(200)
    check("i on the exercise opens its card", page.evaluate(DLG)["title"] == "Barbell Bench Press")
    page.keyboard.press("Escape")
    page.click("#planTrains"); page.wait_for_timeout(250)
    d = page.evaluate(DLG)
    check("What does this plan train? includes the new exercise", "Lower chest\n3 sets" in d["text"], d["text"][:300])
    page.keyboard.press("Escape")
    # custom exercise: picker i disabled
    page.click("#pickPlan details.custom summary"); page.fill("#ppCName", "My Odd Move"); page.click("#ppCBtn"); page.wait_for_timeout(200)
    check("picker i disabled for a custom exercise", not page.is_enabled("#ppInfo"))
    page.select_option("#ppSel", "Arms|Hammer Curl"); page.dispatch_event("#ppSel", "change"); page.wait_for_timeout(100)
    check("picker i enabled again after picking a built-in one", page.is_enabled("#ppInfo"))
    page.select_option("#ppSel", "Shoulders|Cuffed Lateral Raise"); page.dispatch_event("#ppSel", "change"); page.wait_for_timeout(100)
    check("picker i enabled for one of his own exercises", page.is_enabled("#ppInfo"))
    page.fill("#ppCName", "cuffed lateral raise"); page.select_option("#ppCGroup", "Shoulders"); page.click("#ppCBtn"); page.wait_for_timeout(200)
    check("typing a built-in name in other capitals picks the built-in one", page.is_enabled("#ppInfo") and page.input_value("#ppSel") == "Shoulders|Cuffed Lateral Raise", page.input_value("#ppSel"))
    page.click("#ppInfo"); page.wait_for_timeout(200)
    d = page.evaluate(DLG)
    check("its card opens with the cuffed raise content", d["title"] == "Cuffed Lateral Raise" and "Cuff around your wrist" in d["raw"], d["title"])
    page.keyboard.press("Escape")
    shot(page, "en-picker", "#pickPlan")
    check("no overflow on Create Workout", overflow(page) <= 0, overflow(page))
    # Workout tab picker has the i too
    open_tab(page, "log")
    check("Workout tab picker has the i", page.query_selector("#plInfo") is not None)
    check("no page errors (EN)", not errs, errs[:3])
    ctx.close()
    # ---- Danish
    store = Store(seed_docs())
    ctx, page, errs = open_device(br, a.html, store, lang="da", height=1400)
    check("DA menu card", page.text_content('[data-go="guide"]') == "Øvelsesguide")
    open_tab(page, "guide")
    heads = page.eval_on_selector_all("#gList h3.ghd", "e => e.map(h => h.textContent)")
    chips = page.eval_on_selector_all("#gFilter .chip", "e => e.map(c => c.textContent)")
    check("DA groups A-Z in Danish (headings and filter chips)", heads == ["Arme", "Ben", "Bryst", "Core", "Ryg", "Skuldre"] and chips == ["Alle"] + heads, (heads, chips))
    shot(page, "da-guide-list")
    page.click('.gbtn[data-gx="Incline Dumbbell Press"]'); page.wait_for_timeout(200)
    d = page.evaluate(DLG); shot(page, "da-card-incline", "#gDlg")
    check("DA card text", "Sådan gør du" in d["raw"] and "Typisk fejl" in d["raw"] and "Øvre bryst" in d["chips"], d["chips"])
    check("DA exercise name stays English", d["title"] == "Incline Dumbbell Press")
    page.keyboard.press("Escape")
    page.click("#gPlanBtn"); page.wait_for_timeout(250)
    d = page.evaluate(DLG); shot(page, "da-plan-view", "#gDlg")
    check("DA plan view", "Hvad træner denne plan?" == d["title"] and "Ikke trænet" in d["raw"] and "sæt" in d["raw"])
    page.keyboard.press("Escape")
    open_tab(page, "plan")
    check("DA plan button", page.inner_text("#planTrains") == "Hvad træner denne plan?")
    check("DA picker i label", page.get_attribute("#ppInfo", "aria-label") == "Om denne øvelse")
    check("no page errors (DA)", not errs, errs[:3])
    ctx.close()
    # ---- dark mode card
    ctx = br.new_context(viewport={"width": WIDTH, "height": 1400}, color_scheme="dark")
    store = Store(seed_docs()); store.bind(ctx)
    ctx.add_init_script("try{localStorage.setItem('liftlog-lang-v1','en')}catch(e){}\n" + MOCK_JS)
    page = ctx.new_page(); page.goto("file://" + os.path.abspath(a.html)); wait_ready(page)
    open_tab(page, "guide"); page.click('.gbtn[data-gx="Deadlift"]'); page.wait_for_timeout(300)
    shot(page, "dark-card-deadlift", "#gDlg")
    check("dark mode card opens", page.evaluate(DLG)["open"])
    ctx.close(); br.close()
print("%d/%d passed" % (ok, tot))
sys.exit(0 if ok == tot else 1)
