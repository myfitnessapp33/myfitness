"""Warm-up sets and exercise notes. python3 card_test.py index.html"""
import sys,json,datetime;sys.path.insert(0,'.')
from mfkit import *
HTML=sys.argv[1];T=datetime.date.today();D=iso(T);res=[]
def ck(n,ok,d=""):res.append(bool(ok));print(("PASS " if ok else "FAIL ")+n+("" if ok else " - "+str(d)))
P="Barbell Bench Press"
def ses(day,done=True,**k):
  return {"date":day,"done":done,"exercises":[dict({"uid":"b"+day,"name":P,"group":"Chest","sets":3,"rep":"8-10","weights":[80,80,80],"reps":[10,10,10]},**k),{"uid":"p"+day,"name":"Plank","group":"Core","sets":1,"rep":"","weights":[None],"reps":[45]}]}
def blank(day):
  s=ses(day,False);s["exercises"][0].update(weights=[None]*3,reps=[None]*3);s["exercises"][1].update(reps=[None]);return s
def seed():
  d={k:v for k,v in seed_docs().items() if not k.startswith("s_")};a,b=iso(T-datetime.timedelta(9)),iso(T-datetime.timedelta(4))
  d["s_"+a]=ses(a,warm=[{"w":40,"r":10},{"w":60,"r":5}]);d["s_"+b]=ses(b);d["s_"+D]=blank(D);return d
with sync_playwright() as pw:
  br=launch(pw)
  for lang in("en","da"):
    en=lang=="en";s=Store(seed());ctx,p,errs=open_device(br,HTML,s,lang=lang);open_tab(p,"log");A='article[data-u="b%s"] '%D
    def fill(q,v,w=1300):p.fill(q,v);p.wait_for_timeout(w)
    ex=lambda:s.docs["s_"+D]["exercises"][0]
    ck(lang+" latest warm-up in blue, also when the last workout had none","40 kg × 10 / 60 kg × 5" in p.inner_text(A+".warm .nudge"),p.inner_text(A))
    ck(lang+" no warm-up button on a timed exercise",len(p.query_selector_all(".wadd"))==1)
    p.click(A+".wadd");p.wait_for_timeout(100);ck(lang+" new row, weight field ready",p.evaluate("document.activeElement.dataset.wk")=="w")
    fill(A+'[data-wk="w"]',"50");fill(A+'[data-wk="r"]',"8");p.click(A+".wadd");p.wait_for_timeout(1300)
    ck(lang+" saved apart from the sets",ex().get("warm")==[{"w":50,"r":8},{"w":None,"r":None}] and ex()["weights"]==[None]*3,ex())
    ck(lang+" not counted in the totals",p.inner_text("#sumSets")=="0",p.inner_text("#sumSets"))
    ck(lang+" empty row stays while the account answers",len(p.query_selector_all(A+'[data-wk="w"]'))==2)
    p.click("#grindBtn");p.wait_for_timeout(200);ck(lang+" warm-ups alone don't finish a workout",p.inner_text("#grindMsg")!="" and p.is_visible(A+".wadd"))
    if p.query_selector("#loadBtn") and p.is_enabled("#loadBtn"):
      p.click("#loadBtn");p.wait_for_timeout(200);ck(lang+" loading a day asks before it drops warm-ups",("again" if en else "igen") in p.inner_text("#loadBtn") and p.is_visible(A));p.wait_for_timeout(4200)
    # note
    ck(lang+" no empty note shown",not p.is_visible(A+".exnote"))
    p.click(A+'[data-act="edit"]');p.wait_for_timeout(100);ck(lang+" no swap once a warm-up is typed",not p.query_selector(A+'[data-act="swap"]'))
    p.locator(A).screenshot(path="/tmp/card-%s-edit.png"%lang)
    fill(A+"textarea","Sæde på 4 <b>x</b>");ck(lang+" note saved in its own doc",s.docs.get("exnotes",{}).get("items")==[{"n":P,"t":"Sæde på 4 <b>x</b>"}],s.docs.get("exnotes"))
    ck(lang+" note on the card, as plain text",p.inner_text(A+".exnote")=="Sæde på 4 <b>x</b>")
    # second device
    c2,p2,e2=open_device(br,HTML,s,lang=lang);open_tab(p2,"log");ck(lang+" second device has note and warm-ups",p2.inner_text(A+".exnote").startswith("Sæde") and p2.input_value(A+'[data-wk="w"]')=="50")
    p2.click(A+'[data-act="edit"]');p.click(A+'[data-act="edit"]');p.wait_for_timeout(100);p.fill('[id="w-b%s-0"]'%D,"82.5")
    p2.fill(A+"textarea","Ny note");p2.wait_for_timeout(1600);p.wait_for_timeout(500)
    ck(lang+" a note from another device appears without redrawing",p.inner_text(A+".exnote")=="Ny note" and p.evaluate("document.activeElement.id")=="w-b%s-0"%D,p.inner_text(A+".exnote"));ck(lang+" no errors on device 2",not e2,e2);c2.close()
    for i in range(3):p.fill('[id="w-b%s-%d"]'%(D,i),"80");p.fill('[id="r-b%s-%d"]'%(D,i),"10")
    p.wait_for_timeout(1300);ck(lang+" 3 sets counted, not 4",p.inner_text("#sumSets")=="3")
    p.locator(A).screenshot(path="/tmp/card-%s.png"%lang)
    ck(lang+" fits",p.evaluate("document.documentElement.scrollWidth<=innerWidth"))
    p.click("#grindBtn");p.wait_for_timeout(1300);ck(lang+" finished: empty warm-up row gone, listed under the workout",ex()["warm"]==[{"w":50,"r":8}] and "50 kg × 8" in p.inner_text(".donelist"),(ex(),p.inner_text(".donelist")))
    p.locator(".donelist").screenshot(path="/tmp/card-%s-done.png"%lang);p.click("#reopenBtn");p.wait_for_timeout(300)
    p.click(A+'[data-act="wdel"]');p.wait_for_timeout(1300);ck(lang+" × removes a warm-up set","warm" not in ex() and p.inner_text("#sumSets")=="3",ex())
    # settings
    open_tab(p,"data");p.locator("#setWarm").scroll_into_view_if_needed();p.locator("#setWarm").locator("xpath=ancestor::div[1]").screenshot(path="/tmp/card-%s-set.png"%lang)
    p.click("#setWarm");p.click("#setNote");p.wait_for_timeout(1300);ck(lang+" both switches saved",s.docs["prefs"].get("warm") is False and s.docs["prefs"].get("note") is False)
    open_tab(p,"log");p.click(A+'[data-act="edit"]');p.wait_for_timeout(100);ck(lang+" off: no warm-up, no note, no note field",not p.is_visible(A+".warm") and not p.is_visible(A+".exnote") and not p.is_visible(A+"textarea"));ck(lang+" off keeps the notes",s.docs["exnotes"]["items"])
    p.reload();wait_ready(p);open_tab(p,"log");ck(lang+" still off after a reload",not p.is_visible(A+".warm"))
    ck(lang+" no errors",not errs,errs);ctx.close()
  # rename, import, offline
  d=seed();d["prefs"]=dict(d["prefs"],custom=[{"name":"My Press","group":"Chest"}]);d["exnotes"]={"items":[{"n":"My Press","t":"slow"}]};s=Store(d);ctx,p,errs=open_device(br,HTML,s)
  open_tab(p,"data");bk={"app":"My Fitness","exported":"2026-12-28T00:00:00Z","sessions":{"2026-01-05":ses("2026-01-05",warm=[{"w":30,"r":12}])},"notes":[{"n":P,"t":"from backup"}]}
  p.fill("#impText",json.dumps(bk));p.dispatch_event("#impText","input");p.wait_for_timeout(200)
  if not p.is_visible("#impGo"):[b.click() for b in p.query_selector_all("#paneData button") if b.is_visible() and "pasted" in b.inner_text().lower()][:1];p.wait_for_timeout(300)
  p.click("#impGo");p.wait_for_timeout(1500);ck("import brings notes and warm-ups, keeps other notes",{x["n"]:x["t"] for x in s.docs["exnotes"]["items"]}=={P:"from backup","My Press":"slow"} and s.docs["s_2026-01-05"]["exercises"][0]["warm"]==[{"w":30,"r":12}],s.docs["exnotes"])
  open_tab(p,"log");p.evaluate("window.__offline=true");A='article[data-u="b%s"] '%D;p.click(A+".wadd");p.fill(A+'[data-wk="w"]',"45");p.click(A+'[data-act="edit"]');p.fill(A+"textarea","offline note");p.wait_for_timeout(1000);p.reload();wait_ready(p);p.wait_for_timeout(2000)
  ck("typed offline: both reach the account after a reload",s.docs["s_"+D]["exercises"][0].get("warm")==[{"w":45,"r":None}] and any(x["t"]=="offline note" for x in s.docs["exnotes"]["items"]),s.docs["exnotes"]);ck("no errors",not errs,errs);ctx.close()
print("%d/%d passed"%(sum(res),len(res)));sys.exit(not all(res))
