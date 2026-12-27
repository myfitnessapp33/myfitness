"""Built-in exercises (2026-12-21). Old data must land on the built-in names with its history."""
import sys, json, datetime, time
sys.path.insert(0, ".")
from mfkit import *

HTML = sys.argv[1] if len(sys.argv) > 1 else "../../index.html"
res = []
def ck(n, ok, d=""):
    res.append(bool(ok)); print(("PASS " if ok else "FAIL ") + n + ("" if ok else " - " + str(d)))

T = datetime.date.today(); D4, D6 = iso(T - datetime.timedelta(4)), iso(T - datetime.timedelta(6))
NEW = ["Flutter Kicks", "Hack Squat", "Hip Adduction", "Hip Abduction", "Pec Deck", "Reverse Pec Deck", "Machine Row", "Machine Shoulder Press",
       "Triceps Kickback", "Plank", "Crunch", "Mountain Climber", "Dumbbell Pullover"]
# his own list as saved before the change (live prefs 2026-12-21)
MINE = [("Arms", "Incline Dumbbell Curl"), ("Chest", "Cable Fly"), ("Back", "Lat Pulldown - Muscle Up"), ("Core", "Lying Flippers"),
        ("Shoulders", "Coughed Lateral Raise"), ("Legs", "Lunges"), ("Back", "Shrugs"), ("Chest", "Chest Press")]

def seed():
    docs = seed_docs(); now = int(time.time() * 1000) - 3600_000
    docs["prefs"]["custom"] = [{"group": g, "name": n} for g, n in MINE] + [{"group": "Arms", "name": "My Odd Curl"}]
    docs["prefs"]["hidden"] = ["Core|Lying Flippers", "Legs|Standing Calf Raise"]
    ex = lambda n, g, w: {"uid": "u" + n[:3] + str(w), "name": n, "group": g, "sets": 2, "rep": "12-15", "weights": [w, w], "reps": [12, 12]}
    docs["s_" + D6] = {"date": D6, "done": True, "exercises": [ex("Standing Calf Raise", "Legs", 80), ex("Coughed Lateral Raise", "Shoulders", 8)], "_t": now}
    docs["s_" + D4] = {"date": D4, "done": True, "exercises": [ex("Standing Calf Raise", "Legs", 90), ex("cable fly", "Chest", 15), ex("Lying Flippers", "Core", 0)], "_t": now}
    docs["plans"]["items"][0]["days"][2]["exercises"].append({"uid": "e8", "name": "Standing Calf Raise", "group": "Legs", "sets": 3, "rep": "12-15"})
    return docs

def opts(p, sel="#ppSel"):
    return p.evaluate("[...document.querySelectorAll('%s option')].map(o=>o.value)" % sel)

with sync_playwright() as pw:
    br = launch(pw)
    for lang in ("en", "da"):
        store = Store(seed())
        ctx, p, errs = open_device(br, HTML, store, lang=lang, height=1400)
        open_tab(p, "plan"); o = opts(p)
        miss = [n for n in NEW if not any(v.endswith("|" + n) for v in o)]
        ck(lang + " the 12 new exercises are in the list", not miss, miss)
        ck(lang + " Dumbbell Pullover is under both Chest and Back", "Chest|Dumbbell Pullover" in o and "Back|Dumbbell Pullover" in o)
        ck(lang + " Calf Raise replaces Standing Calf Raise", "Legs|Calf Raise" not in o and not any("Standing Calf Raise" in v for v in o),
           [v for v in o if "Calf" in v])   # he had hidden it: the hidden key follows the new name
        ck(lang + " his former own exercises are in the list once, in their group", o.count("Arms|Incline Dumbbell Curl") == 1 and o.count("Chest|Cable Fly") == 1
           and "Shoulders|Cuffed Lateral Raise" in o and not any("Coughed" in v for v in o), [v for v in o if "Cable Fly" in v or "Lateral" in v])
        ck(lang + " an own exercise that isn't built in stays (My Odd Curl)", "Arms|My Odd Curl" in o)
        ck(lang + " Lying Flippers (hidden by mistake) is back as the built-in Flutter Kicks", "Core|Flutter Kicks" in o and not any("Flippers" in v for v in o), [v for v in o if v.startswith("Core|")])
        p.select_option("#ppSel", "Shoulders|Cuffed Lateral Raise"); p.dispatch_event("#ppSel", "change"); p.wait_for_timeout(100)
        ck(lang + " a former own exercise is built in now (no Rename, guide i works)", p.is_disabled("#ppRen") and p.is_enabled("#ppInfo"))
        p.select_option("#ppSel", "Arms|My Odd Curl"); p.dispatch_event("#ppSel", "change"); p.wait_for_timeout(100)
        ck(lang + " an own exercise can still be renamed", p.is_enabled("#ppRen"))
        # plan and history follow the new name
        p.click('#dayChips .day[data-i="2"]'); p.wait_for_timeout(200)
        pl = p.inner_text("#planList")
        ck(lang + " the saved plan's Legs day shows Calf Raise", "Calf Raise" in pl and "Standing" not in pl, pl[:200])
        open_tab(p, "prog"); po = opts(p, "#progSel")
        ck(lang + " Progress has Calf Raise (2 sessions) and Cuffed/Cable Fly under the built-in names", "Calf Raise" in po and "Standing Calf Raise" not in po
           and "Cuffed Lateral Raise" in po and "Cable Fly" in po and "cable fly" not in po and "Coughed Lateral Raise" not in po
           and "Flutter Kicks" in po and "Lying Flippers" not in po, po)
        p.select_option("#progSel", "Calf Raise"); p.dispatch_event("#progSel", "change"); p.wait_for_timeout(300)
        t = p.inner_text("#paneProg")
        ck(lang + " Calf Raise history has both workouts (80 and 90 kg)", "90" in t and "80" in t, t[:200])
        # typing the old name, or other capitals, picks the built-in one
        open_tab(p, "plan"); p.click("#pickPlan details.custom summary")
        n0 = len(store.docs["prefs"]["custom"])
        p.fill("#ppCName", "standing calf raise"); p.select_option("#ppCGroup", "Legs"); p.click("#ppCBtn"); p.wait_for_timeout(1500)
        ck(lang + " typing the old name picks Calf Raise (and un-hides it), adds nothing", p.input_value("#ppSel") == "Legs|Calf Raise"
           and not any("alf" in c["name"] for c in store.docs["prefs"]["custom"]), (p.input_value("#ppSel"), store.docs["prefs"]["custom"]))
        saved = [c["name"] for c in store.docs["prefs"]["custom"]]
        ck(lang + " once prefs are saved, only the real own exercises are left in them", sorted(saved) == ["My Odd Curl"], saved)
        ck(lang + " the hidden key moved to the new name, the mistaken one is gone", "Legs|Standing Calf Raise" not in store.docs["prefs"]["hidden"]
           and not any("Flippers" in k or "Flutter" in k for k in store.docs["prefs"]["hidden"]), store.docs["prefs"]["hidden"])
        # guide cards for the new ones, in the right language
        open_tab(p, "guide")
        g = p.eval_on_selector_all(".gbtn", "e=>e.map(b=>b.dataset.gx)")
        ck(lang + " every new exercise has a card in the guide", all(n in g for n in NEW) and g.count("Dumbbell Pullover") == 2, [n for n in NEW if n not in g])
        p.click('.gbtn[data-gx="Hack Squat"]'); p.wait_for_timeout(300)
        raw = p.evaluate("document.getElementById('gdBody').textContent")
        ck(lang + " Hack Squat card in " + lang, ("Forlår" in raw and "Typisk fejl" in raw) if lang == "da" else ("Quads" in raw and "Common mistake" in raw), raw[:160])
        p.keyboard.press("Escape")
        p.click('.gbtn[data-gx="Calf Raise"]'); p.wait_for_timeout(300)
        ck(lang + " Calf Raise card opens", p.evaluate("document.getElementById('gdTitle').textContent") == "Calf Raise")
        p.keyboard.press("Escape")
        ck(lang + " no errors", not errs, errs)
        ctx.close()
    br.close()
print("%d/%d passed" % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
