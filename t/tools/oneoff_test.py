"""One-off food card + Changes in food on My foods (live from 2026-12-13): 66 checks in EN and DA.
    python3 oneoff_test.py path/to/index.html   (screenshots of the card go to /tmp/oneoff-*.png)"""
import sys,datetime,json,time;sys.path.insert(0,'.')
from mfkit import *
HTML=sys.argv[1] if len(sys.argv)>1 else '../../index.html';T=datetime.date.today();D=iso(T);FK="food_"+T.strftime("%Y-%m")
res=[]
def ck(n,ok,d=""):res.append(ok);print(("PASS " if ok else "FAIL ")+n+("" if ok else " - "+str(d)))
def typ(p,sel,v):p.fill(sel,str(v));p.dispatch_event(sel,"input")
def items(store):return (store.docs.get(FK) or {}).get("items",[])
def favs(store):return store.docs["foodlib"]["favs"]
with sync_playwright() as pw:
  br=launch(pw)
  for lang in ("en","da"):
    store=Store(seed_docs());ctx,p,errs=open_device(br,HTML,store,lang=lang);PUMP=p
    # tabs
    p.dispatch_event('[data-go="food"]','click');p.wait_for_timeout(300)
    tabs=p.evaluate("[...document.querySelectorAll('.tab[data-sec=food]')].filter(b=>!b.hidden).map(b=>b.id)")
    ck(lang+" Food section tabs = My foods, Macros, Saved meals",tabs==["tabLib","tabMacro","tabSvFood"],tabs)
    ck(lang+" opens on My foods with Changes in food at top",p.is_visible("#ofPanel") and p.evaluate("document.querySelector('#paneLib').firstElementChild.id")=="ofPanel")
    # the ▾ button lists every saved food A–Z without typing; picking fills the form
    p.click("#ofAll");p.wait_for_timeout(200)
    allv=p.evaluate("[...document.querySelectorAll('#ofList li[data-oi]')].map(l=>l.firstChild.textContent)")
    grp=p.evaluate("[...document.querySelectorAll('#ofList li.ofgrp')].length")
    ck(lang+" ▾ lists saved meals, then saved foods, A–Z, under two headings",allv==["Morgenmad - Skyr og rugbrød","Proteinbar","Rugbrød","Skyr (Rema)"] and grp==2,(allv,grp))
    p.click("#ofAll");p.wait_for_timeout(150)
    ck(lang+" ▾ again closes the list",p.is_hidden("#ofList"))
    p.click("#ofAll");p.wait_for_timeout(150);p.click('#ofList li[data-oi="3"]');p.wait_for_timeout(150)
    ck(lang+" picking from ▾ fills a per-100 g food",p.input_value("#ofName")=="Skyr (Rema)" and p.input_value("#ofBasis")=="100" and p.input_value("#ofKcal")=="63",(p.input_value("#ofName"),p.input_value("#ofBasis"),p.input_value("#ofKcal")))
    p.click("#ofAll");p.wait_for_timeout(150);p.click("#ofDate");p.wait_for_timeout(150)
    ck(lang+" tapping elsewhere closes the list",p.is_hidden("#ofList"))
    for sel in ("#ofName","#ofGrams","#ofKcal","#ofP","#ofC","#ofF"):p.fill(sel,"")
    p.select_option("#ofBasis","0");p.dispatch_event("#ofBasis","change")
    # a saved meal from the card: one entry in the chosen category, numbers locked
    p.evaluate("document.activeElement && document.activeElement.blur()");p.wait_for_timeout(300)
    p.click("#ofAll");p.wait_for_timeout(150);p.click('#ofList li[data-oi="0"]');p.wait_for_timeout(200)
    ck(lang+" picking a meal sets its category and locks the numbers",p.input_value("#ofMeal")=="Breakfast" and p.is_disabled("#ofKcal") and p.is_disabled("#ofBasis") and p.is_disabled("#ofSave") and p.input_value("#ofKcal")=="377.5" and p.evaluate("document.querySelector('#ofSave').getBoundingClientRect().height<50"),(p.input_value("#ofMeal"),p.input_value("#ofKcal")))
    print("  meal sum:",p.inner_text("#ofSum"),"| save:",p.inner_text("#ofSave"))
    p.select_option("#ofMeal","Dinner");p.dispatch_event("#ofMeal","change");n0=len(items(store))
    p.click("#ofAdd");p.wait_for_timeout(1300)
    new=[i for i in items(store) if i["name"]=="Morgenmad - Skyr og rugbrød" and i["meal"]=="Dinner" and i["date"]==D]
    ck(lang+" Add to day logs the meal as one entry with its foods, in the chosen meal",len(items(store))==n0+1 and len(new)==1 and len(new[0].get("items",[]))==2 and new[0].get("src")=="m:m1" and new[0]["kcal"]==377.5,new)
    ck(lang+" card cleared, numbers unlocked after adding a meal",p.input_value("#ofName")=="" and not p.is_disabled("#ofKcal"))
    typ(p,"#ofName","morgen");p.wait_for_timeout(150)
    first=p.evaluate("(document.querySelector('#ofList li[data-oi]')||{}).textContent||''")
    ck(lang+" typing finds saved meals too",first.startswith("Morgenmad - Skyr og rugbrød"),first)
    p.click('#ofList li[data-oi="0"]');p.wait_for_timeout(150);typ(p,"#ofName","Morgenmad x");p.wait_for_timeout(150)
    ck(lang+" typing after picking a meal leaves meal mode",not p.is_disabled("#ofKcal") and p.input_value("#ofKcal")=="" and not p.is_disabled("#ofBasis"))
    p.fill("#ofName","");p.dispatch_event("#ofName","input");p.evaluate("document.activeElement && document.activeElement.blur()")
    # Saved meals tab: Edit and Remove only, no day picker
    open_tab(p,"svfood")
    acts=p.evaluate("[...document.querySelectorAll('#libMeals [data-act]')].map(b=>b.dataset.act)")
    ck(lang+" Saved meals tab offers Edit and Remove only, no day picker",acts==["lmedit","lmrm"] and p.query_selector("#mlDate") is None,acts)
    # grouped by category: Breakfast, Lunch, Dinner, Snack, then meals without one; A–Z inside
    fl=json.loads(json.dumps(store.docs["foodlib"]));it1=fl["meals"][0]["items"]
    fl["meals"]+= [{"id":"m2","name":"Zebra frokost","meal":"Lunch","items":it1},{"id":"m3","name":"Aften","meal":"Dinner","items":it1},
                   {"id":"m4","name":"Alfa frokost","meal":"Lunch","items":it1},{"id":"m5","name":"Gammelt måltid","items":it1}]
    fl["_t"]=int(time.time()*1000);store.put("foodlib",fl)
    for _ in range(20):
      p.wait_for_timeout(300)
      if len(p.query_selector_all("#libMeals article"))==5:break
    heads=p.evaluate("[...document.querySelectorAll('#libMeals h3.mlgrp')].map(h=>h.textContent)")
    order=p.evaluate("[...document.querySelectorAll('#libMeals article h3')].map(h=>h.textContent)")
    exp_h=(["Breakfast (1)","Lunch (2)","Dinner (1)","No category (1)"] if lang=="en" else ["Morgenmad (1)","Frokost (2)","Aftensmad (1)","Uden kategori (1)"])
    ck(lang+" Saved meals grouped by category in order, with counts",heads==exp_h,heads)
    ck(lang+" meals A–Z inside each group",order==["Morgenmad - Skyr og rugbrød","Alfa frokost","Zebra frokost","Aften","Gammelt måltid"],order)
    ck(lang+" group headings left-aligned, no overflow",p.evaluate("[...document.querySelectorAll('#libMeals h3.mlgrp')].every(h=>getComputedStyle(h).textAlign==='left')") and overflow(p)==0)
    p.mouse.move(0,0);p.locator("#paneSvFood").screenshot(path="/tmp/savedmeals-%s.png"%lang)
    open_tab(p,"lib")
    # Saved foods is now for editing/removing only
    ck(lang+" Saved foods has no Add-to-day strip",p.query_selector("#libDate") is None and p.query_selector("#libMeal") is None)
    p.click("#libFavBtn");p.wait_for_timeout(150);p.click("#libFavList li >> nth=0");p.wait_for_timeout(200)
    acts=p.evaluate("[...document.querySelectorAll('#libFavCard [data-act]')].map(b=>b.dataset.act)")
    ck(lang+" picked saved food offers Edit, Clear, Remove only",acts==["lfedit","lfclr","lfrm"],acts)
    p.click('#libFavCard [data-act="lfclr"]');p.wait_for_timeout(150)
    # serving one-off, add only
    typ(p,"#ofName","Pizza Margherita");typ(p,"#ofKcal","850");typ(p,"#ofP","32");typ(p,"#ofC","98");typ(p,"#ofF","34");p.select_option("#ofMeal","Dinner");p.dispatch_event("#ofMeal","change")
    ck(lang+" grams disabled for one serving",p.is_disabled("#ofGrams"))
    print("  sum:",p.inner_text("#ofSum"))
    p.click("#ofAdd");p.wait_for_timeout(1300)
    it=[i for i in items(store) if i["name"]=="Pizza Margherita"]
    ck(lang+" Add to day logs it (not saved)",len(it)==1 and it[0]["kcal"]==850 and it[0]["meal"]=="Dinner" and it[0]["date"]==D and not any(f["name"]=="Pizza Margherita" for f in favs(store)),(it,))
    print("  msg:",p.inner_text("#ofMsg"))
    ck(lang+" form cleared",p.input_value("#ofName")=="" and p.input_value("#ofKcal")=="")
    # per 100 g + calculator + save
    typ(p,"#ofName","Pasta carbonara");p.select_option("#ofBasis","100");p.dispatch_event("#ofBasis","change")
    ck(lang+" per 100 g enables grams, defaults 100",(not p.is_disabled("#ofGrams")) and p.input_value("#ofGrams")=="100")
    typ(p,"#ofGrams","350");typ(p,"#ofP","10");typ(p,"#ofC","25");typ(p,"#ofF","12");p.click("#ofCalc");p.wait_for_timeout(200)
    ck(lang+" calculator fills kcal (4/4/9)",p.input_value("#ofKcal")=="248",p.input_value("#ofKcal"))
    print("  sum:",p.inner_text("#ofSum"))
    p.click("#ofSave");p.wait_for_timeout(1300)
    it=[i for i in items(store) if i["name"].startswith("Pasta carbonara")]
    fv=[f for f in favs(store) if f["name"]=="Pasta carbonara"]
    ck(lang+" Add and save: logged scaled with (350 g) + saved per 100 g",len(it)==1 and it[0]["name"]=="Pasta carbonara (350 g)" and it[0]["kcal"]==868 and len(fv)==1 and fv[0]["b"]==100 and fv[0]["kcal"]==248 and it[0].get("src")=="f:"+fv[0]["id"],(it,fv))
    print("  msg:",p.inner_text("#ofMsg"))
    # name memory: saved food and logged-before
    typ(p,"#ofName","pasta");p.wait_for_timeout(150)
    sug=p.evaluate("[...document.querySelectorAll('#ofList li')].map(l=>l.innerText.replace(/\\n/g,' | '))")
    ck(lang+" suggestions show saved food",any("Pasta carbonara" in x for x in sug),sug)
    p.click("#ofList li >> nth=0");p.wait_for_timeout(150)
    ck(lang+" picking saved per-100 g food fills basis 100 + numbers",p.input_value("#ofBasis")=="100" and p.input_value("#ofKcal")=="248" and p.is_disabled("#ofSave"),(p.input_value("#ofBasis"),p.input_value("#ofKcal"),p.inner_text("#ofSave")))
    print("  save button:",p.inner_text("#ofSave"))
    typ(p,"#ofName","pizz");p.wait_for_timeout(150)
    sug=p.evaluate("[...document.querySelectorAll('#ofList li')].map(l=>l.innerText.replace(/\\n/g,' | '))");print("  sugg:",sug)
    p.click("#ofList li >> nth=0");p.wait_for_timeout(150)
    ck(lang+" picking logged-before fills serving numbers",p.input_value("#ofBasis")=="0" and p.input_value("#ofKcal")=="850" and p.input_value("#ofP")=="32")
    # update saved with other numbers: two-tap
    typ(p,"#ofName","Pasta carbonara");p.select_option("#ofBasis","100");p.dispatch_event("#ofBasis","change");typ(p,"#ofKcal","260");typ(p,"#ofP","10");typ(p,"#ofC","25");typ(p,"#ofF","12");typ(p,"#ofGrams","100")
    p.evaluate("document.activeElement.blur()");p.wait_for_timeout(250)
    print("  save button (differs):",p.inner_text("#ofSave"))
    n0=len(items(store));p.click("#ofSave");p.wait_for_timeout(300)
    ck(lang+" updating a saved food needs a second tap",len(items(store))==n0 and ("again" in p.inner_text("#ofSave").lower() or "igen" in p.inner_text("#ofSave").lower()),p.inner_text("#ofSave"))
    p.click("#ofSave");p.wait_for_timeout(1300)
    fv=[f for f in favs(store) if f["name"]=="Pasta carbonara"]
    ck(lang+" second tap updates saved + logs (and today's entry from it follows)",fv[0]["kcal"]==260 and len(items(store))==n0+1 and any(i["name"]=="Pasta carbonara (100 g)" and i["kcal"]==260 for i in items(store)) and any(i["name"]=="Pasta carbonara (350 g)" and i["kcal"]==910 for i in items(store)),[(i["name"],i["kcal"]) for i in items(store)])
    # Changes in food: list today, save-to-my-foods on one-off
    p.evaluate("document.activeElement && document.activeElement.blur()")
    rows=p.evaluate("[...document.querySelectorAll('#tdChg .cfrow b')].map(b=>b.textContent)");print("  today rows:",rows)
    pid=[i for i in items(store) if i["name"]=="Pizza Margherita"][0]["id"]
    p.click('[data-cf="%s"]'%pid);p.wait_for_timeout(200)
    ck(lang+" Change view offers Save to My foods for the one-off",p.is_visible("#cfFav"))
    p.click("#cfFav");p.wait_for_timeout(1200)
    fv=[f for f in favs(store) if f["name"]=="Pizza Margherita"]
    ck(lang+" Save to My foods saves as one serving",len(fv)==1 and fv[0]["b"]==0 and fv[0]["kcal"]==850,fv)
    p.click("#cfCancel");p.wait_for_timeout(150)
    # Daily Tracker no longer has the panel, bars still count food
    open_tab(p,"today")
    ck(lang+" Daily Tracker has no Changes in food panel",p.query_selector("#tdChg") is not None and not p.evaluate("!!document.querySelector('#today #tdChg')"))
    kc=p.evaluate("[...document.querySelectorAll('#tdFood .row')].map(r=>r.innerText)")[0];print("  kcal bar:",kc.replace("\n"," "))
    # Today card snack button
    home(p);b=p.query_selector("#tcFood")
    if b:
      b.click();p.wait_for_timeout(400)
      ck(lang+" 'Had an extra snack?' opens My foods, focuses the name, meal Snack",p.is_visible("#ofPanel") and p.evaluate("document.activeElement&&document.activeElement.id")=="ofName" and p.input_value("#ofMeal")=="Snack")
    print("  overflow",overflow(p),"errors",errs)
    ck(lang+" no errors",not errs,errs)
    p.evaluate("document.activeElement && document.activeElement.blur()")
    open_tab(p,"lib");typ(p,"#ofName","Burger");typ(p,"#ofKcal","700");p.evaluate("document.activeElement.blur()");p.wait_for_timeout(200)
    p.locator("#ofPanel").screenshot(path="/tmp/oneoff-%s.png"%lang)
    typ(p,"#ofName","r");p.wait_for_timeout(200);p.locator("#ofPanel").screenshot(path="/tmp/oneoff-suggest-%s.png"%lang)
    ctx.close()
  br.close()
print("%d/%d passed"%(sum(res),len(res)))
