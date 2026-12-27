"""Weekly Overview with one plan per week (2026-12-13): arrows back/ahead, blank new weeks, old repeating plan -> this week.
    python3 week_test.py path/to/index.html"""
import sys,datetime;sys.path.insert(0,'.')
from mfkit import *
HTML=sys.argv[1] if len(sys.argv)>1 else '../../index.html'
T=datetime.date.today();MON=T-datetime.timedelta(T.weekday());K0=iso(MON);K1=iso(MON+datetime.timedelta(7));KM1=iso(MON-datetime.timedelta(7))
res=[]
def ck(n,ok,d=""):res.append(ok);print(("PASS " if ok else "FAIL ")+n+("" if ok else " - "+str(d)))
def days_shown(p):return p.evaluate("[...document.querySelectorAll('#weekBody .wksum')].map(s=>s.textContent)")
with sync_playwright() as pw:
  br=launch(pw)
  for lang in ("en","da"):
    store=Store(seed_docs())          # seed weekplan is the OLD format {days:{...}} (repeating plan)
    ca,pa,ea=open_device(br,HTML,store,lang=lang);cb,pb,eb=open_device(br,HTML,store,lang=lang)
    open_tab(pa,"week")
    print("  head:",pa.inner_text("#weekHead").replace("\n"," | "))
    ck(lang+" old repeating plan shows as this week's plan",any("Push" in x or "Pull" in x or "Legs" in x for x in days_shown(pa)),days_shown(pa))
    ck(lang+" no 'This week' button on this week, both arrows there",pa.is_hidden("#wkNow") and pa.is_visible("#wkPrev") and pa.is_visible("#wkNext"))
    # next week: blank
    pa.click("#wkNext");pa.wait_for_timeout(250)
    print("  head:",pa.inner_text("#weekHead").replace("\n"," | "),"| note:",pa.inner_text("#weekNote"))
    sh=days_shown(pa)
    ck(lang+" next week is blank",all(("Rest" in x or "Hvile" in x) and ("0 " in x) for x in sh),sh)
    ck(lang+" next week shows 'nothing planned' note and 'This week' button",pa.inner_text("#weekNote")!="" and pa.is_visible("#wkNow"))
    ck(lang+" no day marked today in next week",pa.query_selector(".wktoday") is None)
    ck(lang+" days of another week start closed",pa.evaluate("[...document.querySelectorAll('details.wkday')].every(d=>!d.open)"))
    ck(lang+" week buttons on one line each",pa.evaluate("[...document.querySelectorAll('.wknav .btn')].filter(b=>!b.hidden).every(b=>b.getBoundingClientRect().height<50)"))
    # plan Monday of next week
    pa.evaluate("document.querySelector('details.wkday[data-day=\"0\"]').open=true");pa.wait_for_timeout(100)
    opts=pa.evaluate("[...document.querySelector('#wkW0').options].map(o=>o.value)")
    pa.select_option("#wkW0",opts[2]);pa.wait_for_timeout(300)   # [0] rest, [1] run, [2] first workout
    fopts=pa.evaluate("[...document.querySelector('select[data-wk=f][data-day=\"0\"][data-slot=\"0\"]').options].map(o=>o.value)")
    pa.select_option('select[data-wk=f][data-day="0"][data-slot="0"]',fopts[-1]);pa.wait_for_timeout(1500)
    wp=store.docs.get("weekplan",{})
    ck(lang+" next week's plan saved under its Monday, old format gone",K1 in wp.get("weeks",{}) and "days" not in wp and wp["weeks"][K1]["days"]["0"]["w"] is not None,list(wp.get("weeks",{}).keys()))
    ck(lang+" this week's plan unchanged",K0 in wp["weeks"] and len(wp["weeks"][K0]["days"])==7,wp["weeks"].get(K0,{}).get("days",{}).keys())
    # other device sees it
    open_tab(pb,"week");pb.click("#wkNext");ok=False
    for _ in range(20):
      pb.wait_for_timeout(300)
      if any("Push" in x or "Pull" in x or "Legs" in x for x in days_shown(pb)[:1]):ok=True;break
    ck(lang+" other device sees next week's plan",ok,days_shown(pb)[:1])
    # back two weeks: last week (blank, past note)
    pa.click("#wkPrev");pa.click("#wkPrev");pa.wait_for_timeout(250)
    print("  head:",pa.inner_text("#weekHead").replace("\n"," | "),"| note:",pa.inner_text("#weekNote"))
    ck(lang+" last week: past-week note",("past" in pa.inner_text("#weekNote").lower()) or ("tidligere" in pa.inner_text("#weekNote").lower()))
    pa.click("#wkNow");pa.wait_for_timeout(250)
    ck(lang+" 'This week' returns to this week",pa.is_hidden("#wkNow") and pa.query_selector(".wktoday") is not None)
    # leaving and coming back from the menu shows this week
    pa.click("#wkNext");pa.wait_for_timeout(150);home(pa);pa.dispatch_event('[data-go="week"]','click');pa.wait_for_timeout(250)
    ck(lang+" opening Weekly Overview from the menu shows this week",pa.is_hidden("#wkNow"))
    # Today card still reads this week
    home(pa);tc=pa.inner_text("#todayCard")
    ck(lang+" Today card still shows this week's plan for today",("Morgenmad - Skyr og rugbrød" in tc) and (T.weekday()>=5 or "Push" in tc or "Pull" in tc or "Legs" in tc),tc[:200])
    ck(lang+" no errors, no overflow",not ea and not eb and overflow(pa)==0,(ea,eb))
    ca.close();cb.close()
  br.close()
print("%d/%d passed"%(sum(res),len(res)))
# the old repeating plan is saved as this week's plan right after loading, without any edit
with sync_playwright() as pw:
  br=launch(pw);store=Store(seed_docs());ctx,p,e=open_device(br,HTML,store)
  for _ in range(20):
    p.wait_for_timeout(300)
    if "weeks" in store.docs.get("weekplan",{}):break
  wp=store.docs["weekplan"]
  ok="weeks" in wp and "days" not in wp and list(wp["weeks"].keys())==[K0]
  print(("PASS" if ok else "FAIL")+" old plan saved as this week's right after loading",list(wp.get("weeks",{}).keys()));ctx.close();br.close()
