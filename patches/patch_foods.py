"""Standard foods (DTU's list) in the food search. python3 patch_foods.py in.html foods.json out.html
foods.json: [[da, en, extra search words, kcal, protein, carbs, fat, yield], ...] per 100 g.
yield = weight after cooking / weight before (raw meat and fish only), otherwise 0."""
import sys, json
src, data, out = sys.argv[1:4]
h = open(src, encoding="utf-8").read()
D = json.load(open(data, encoding="utf-8")); foods, seg = D["foods"], D["seg"]

def rep(old, new):
    global h
    assert h.count(old) == 1, (h.count(old), old[:90])
    h = h.replace(old, new)

# 1. the data and its helpers, in front of the card's code
rep('''  var ofArmed=false,ofTimer=null,ofHits=[],ofMealId=null;
''', '''  /* ---------- Standard foods: everyday foods from DTU's Danish Food Composition Database 6.1 (CC BY 4.0), picked and renamed by us ----------
     [Danish, English, extra search words, kcal, protein, carbs without fibre, fat, y, group] per 100 g. y > 0: raw meat or fish that weighs y times as much
     after cooking (our estimate); it gets a second line with numbers for the cooked weight. Order = what is shown first. */
  var STDF=''' + json.dumps(foods, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ''';
  var STDG=''' + json.dumps(seg, ensure_ascii=False, separators=(",", ":")) + ''';   /* the groups: [Danish, English] */
  var STD=null;
  function stdAll(){
    if(STD)return STD;STD=[];
    STDF.forEach(function(r,i){
      var nm=DA?r[0]:r[1],key=[r[0],r[1],r[2]].join(" | "),raw=r[7]>0;
      STD.push({id:"d:"+i,name:nm,key:key,kcal:r[3],p:r[4],c:r[5],f:r[6],b:100,raw:raw,g:r[8]});
      if(raw){
        var k=function(v){return Math.round(v/r[7]*10)/10},cut=function(s){return s.replace(/, (r\\u00e5t?|raw)$/,"")};
        STD.push({id:"d:"+i+"c",name:cut(nm)+Tr(", cooked (approx.)",", tilberedt (ca.)"),key:key,kcal:k(r[3]),p:k(r[4]),c:k(r[5]),f:k(r[6]),b:100,est:true,g:r[8]});
      }
    });
    return STD;
  }
  function stdById(id){return typeof id==="string"&&id.indexOf("d:")===0?stdAll().filter(function(s){return s.id===id})[0]||null:null}
  /* every typed word must start a word in the name (either language) or the extra words; names that start with the text come first */
  function stdFind(q,n){
    var ws=String(q||"").trim().split(/\\s+/).filter(Boolean);if(!ws.length||ws.join("").length<2)return [];
    var a=[],b=[];
    stdAll().forEach(function(s){
      if(!ws.every(function(w){return fmatch(s.key,w)})||favByName(s.name))return;
      (daKey(s.name).indexOf(daKey(ws[0]))===0?a:b).push(s);
    });
    return a.concat(b).slice(0,n);
  }
  /* the top of an open list: My foods | Standard foods; the standard side shows the groups, then the foods of one group */
  function stdSwitch(std){return '<li class="none stdsw" role="presentation"><button type="button" data-sv="own" aria-pressed="'+!std+'">'+Tr("My foods","Mine fødevarer")+'</button><button type="button" data-sv="std" aria-pressed="'+!!std+'">'+Tr("Standard foods","Standardfødevarer")+"</button></li>"}
  function stdGroups(){return STDG.map(function(g,i){return '<li class="stdg" role="option" data-sg="'+i+'">'+(DA?g[0]:g[1])+'<span aria-hidden="true">\u203a</span></li>'}).join("")}
  function stdBack(i){return '<li class="stdg stdb" role="option" data-sg="-1"><span aria-hidden="true">\u2039</span>'+Tr("All groups","Alle grupper")+"</li>"+ofGroup(DA?STDG[i][0]:STDG[i][1])}
  function stdIn(i){return stdAll().filter(function(s){return s.g===i})}
  function stdTag(s){return Tr("Per 100 g · ","Pr. 100 g · ")+fmtInt(s.kcal)+" kcal · P "+fmt(s.p)+(s.raw?Tr(" · weighed before cooking"," · vejet før tilberedning"):s.est?Tr(" · weighed after cooking"," · vejet efter tilberedning"):"")}
  function stdMsg(s){
    return s.raw?Tr("Weigh it before cooking. Weighed it afterwards? Pick the line that says cooked instead.","Vej det før tilberedning. Har du vejet det bagefter? Så vælg linjen, hvor der står tilberedt.")
      :s.est?Tr("Enter the weight after cooking. The numbers are an estimate, because meat and fish lose different amounts of water. Add oil or butter separately.","Indtast vægten efter tilberedning. Tallene er et skøn, fordi kød og fisk mister forskellige mængder vand. Tilføj olie eller smør for sig.")
      :STDG[s.g][1]==="Drinks"?Tr("Numbers are for 100 g, which is about 1 dl. A can of 33 cl is about 330 g.","Tallene gælder for 100 g, som svarer til cirka 1 dl. En dåse på 33 cl er cirka 330 g.")
      :Tr("Numbers are for 100 g. Set the amount you ate.","Tallene gælder for 100 g. Angiv mængden, du spiste.");
  }
  var ofArmed=false,ofTimer=null,ofHits=[],ofMealId=null;
''')

# 2. the card's list
rep('''    if(h.t==="m")tag=Tr("Saved meal","Gemt måltid")''', '''    if(h.t==="d")tag=stdTag(it);
    else if(h.t==="m")tag=Tr("Saved meal","Gemt måltid")''')
rep('''    ofHits=hits.slice(0,8);
    if(!ofHits.length){''', '''    ofHits=hits.slice(0,8);
    var own=ofHits.length,std=stdFind(q,14);
    ofHits=ofHits.concat(std.map(function(s){return {t:"d",it:s}}));
    if(!ofHits.length){''')
rep('''    list.innerHTML=ofHits.map(ofLi).join("");
''', '''    list.innerHTML=ofHits.slice(0,own).map(ofLi).join("")+(std.length?ofGroup(Tr("Standard foods","Standardfødevarer"))+std.map(function(s,i){return ofLi({t:"d",it:s},own+i)}).join(""):"");
''')
rep('''    if(h.t==="f"&&it.b===100){$("#ofBasis").value="100"''', '''    if((h.t==="f"||h.t==="d")&&it.b===100){$("#ofBasis").value="100"''')
rep('''    $("#ofMsg").textContent=h.t==="f"?''', '''    $("#ofMsg").textContent=h.t==="d"?stdMsg(it):h.t==="f"?''')

rep('''      var h="";
      if(meals.length)h+=''', '''      var h="";
      if(ofStd==null)ofStd=!ofHits.length;
      list.dataset.all="1";list.hidden=false;$("#ofName").setAttribute("aria-expanded","true");$("#ofAll").setAttribute("aria-expanded","true");
      if(ofStd){
        ofHits=ofSeg<0?[]:stdIn(ofSeg).map(function(s){return {t:"d",it:s}});
        list.innerHTML=stdSwitch(true)+(ofSeg<0?stdGroups():stdBack(ofSeg)+ofHits.map(ofLi).join(""));list.scrollTop=0;return;
      }
      h=stdSwitch(false);
      if(meals.length)h+=''')
rep('''      list.innerHTML=h||Tr('<li class="none">Nothing saved yet</li>''', '''      list.innerHTML=ofHits.length?h:h+Tr('<li class="none">Nothing saved yet</li>''')
rep('''  $("#ofList").addEventListener("click",function(ev){var li=''', '''  $("#ofList").addEventListener("click",function(ev){
    var b=ev.target.closest("[data-sv]"),g=ev.target.closest("[data-sg]");
    if(b||g)ev.stopPropagation();
    if(b){ofStd=b.dataset.sv==="std";ofSeg=-1;ofSuggest(true);return}
    if(g){ofSeg=+g.dataset.sg;ofSuggest(true);return}
    var li=''')
rep('''  var ofArmed=false,ofTimer=null,ofHits=[],ofMealId=null;''', '''  var ofStd=null,ofSeg=-1,mStd=null,mSeg=-1;   /* open lists: standard foods or my own (null = not chosen yet), and which group */
  var ofArmed=false,ofTimer=null,ofHits=[],ofMealId=null;''')

# 3. Build a meal
rep('''    if(mealSel&&!favs.some(function(f){return f.id===mealSel}))mealSel=null;
    var mcur=favs.filter(function(f){return f.id===mealSel})[0];''', '''    if(mStd==null)mStd=!favs.length;
    var ms=mq?stdFind(mq,14):mStd&&mSeg>=0?stdIn(mSeg):[],mtop=mq?"":stdSwitch(mStd)+(mStd?(mSeg<0?stdGroups():stdBack(mSeg)):"");
    if(!mq&&mStd)mf=[];
    if(mealSel&&!stdById(mealSel)&&!favs.some(function(f){return f.id===mealSel}))mealSel=null;
    var mcur=favs.filter(function(f){return f.id===mealSel})[0]||stdById(mealSel);''')
rep('''mq?(mf.length?mf.length+(mf.length===1?" match"''', '''mq?(mf.length+ms.length?(mf.length+ms.length)+(mf.length+ms.length===1?" match"''')
rep('''    $("#mealFavList").innerHTML=(mq&&!mf.length?Tr('<li class="none">No saved foods match</li>','<li class="none">Ingen gemte fødevarer matcher</li>'):"")''',
    '''    $("#mealFavList").innerHTML=mtop+(mq&&!mf.length&&!ms.length?Tr('<li class="none">No foods match</li>','<li class="none">Ingen fødevarer matcher</li>'):"")''')
rep('''esc(f.name)+'">'+esc(f.name)+"</li>"}).join("");
    var D=state.mealDraft;''', '''esc(f.name)+'">'+esc(f.name)+"</li>"}).join("")+
      (ms.length?(mq?ofGroup(Tr("Standard foods","Standardfødevarer")):"")+ms.map(function(s){return '<li role="option" data-id="'+s.id+'" aria-selected="'+(s.id===mealSel)+'">'+esc(s.name)+"<small>"+stdTag(s)+"</small></li>"}).join(""):"");
    var D=state.mealDraft;''')
rep('''    var li=ev.target.closest("li[data-id]");if(!li)return;
    mealPick(false);$("#mealFavQ").value="";mealSel=li.dataset.id;$("#mealMsg").textContent="";renderLib();''',
    '''    var sb=ev.target.closest("[data-sv]"),sg=ev.target.closest("[data-sg]");
    if(sb||sg){ev.stopPropagation();if(sb){mStd=sb.dataset.sv==="std";mSeg=-1}else mSeg=+sg.dataset.sg;renderLib();$("#mealFavList").scrollTop=0;return}
    var li=ev.target.closest("li[data-id]");if(!li)return;
    mealPick(false);$("#mealFavQ").value="";mealSel=li.dataset.id;var sf=stdById(mealSel);$("#mealMsg").textContent=sf?stdMsg(sf):"";renderLib();''')
rep('''    var f=state.foodLib.favs.filter(function(x){return x.id===mealSel})[0];
    if(!f||state.mealDraft.length>=MAXMEALITEMS)return;''', '''    var f=state.foodLib.favs.filter(function(x){return x.id===mealSel})[0]||stdById(mealSel);
    if(!f||state.mealDraft.length>=MAXMEALITEMS)return;''')
rep('placeholder="Search saved foods" aria-label="Search saved foods to add"', 'placeholder="Search foods" aria-label="Search foods to add"')
rep('Put foods together once and add the whole meal in one tap. Add saved foods below.</p>', 'Put foods together once and add the whole meal in one tap. Search your saved foods and the standard foods below.</p>')

# 4. texts and the credit DTU asks for
rep('>Type a name or tap ▾ to pick a saved meal or food, or enter something new, like a restaurant dish. Add it to this day only, or add it and save it to My foods.</p>',
    '>Type a name to search your own foods and the standard foods, or tap ▾ to browse them. You can also enter something new, like a restaurant dish. Add it to this day only, or add it and save it to My foods.</p>')
rep('''      <div id="tdChg"></div>
      <p class="note" id="tdChgMsg" role="status" style="margin:0"></p>
''', '''      <div id="tdChg"></div>
      <p class="note" id="tdChgMsg" role="status" style="margin:0"></p>
      <p class="note" id="stdCredit" style="margin:0;font-size:12px">Standard foods: The Danish Food Composition Database (fcdb.fooddata.dk), version 6.1, May 2026, National Food Institute, Technical University of Denmark (CC BY 4.0). Chicken breast without skin: USDA FoodData Central. We picked the foods, shortened the names and estimated the cooked weights.</p>
''')
rep('.fpick-list li:hover{', '''.fpick-list li.stdsw{position:sticky;top:-4px;z-index:1;display:flex;gap:8px;padding:8px 10px;background:var(--surface);border-bottom:1px solid var(--line)}
.stdsw button{flex:1;min-height:40px;border:1px solid var(--line);border-radius:8px;background:none;color:var(--ink);font:600 14px var(--body,inherit);cursor:pointer}.stdsw button[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}
.fpick-list li.stdg{display:flex;justify-content:space-between;align-items:center;min-height:42px;font-size:15px}.fpick-list li.stdb{justify-content:flex-start;gap:8px;color:var(--accent);font-weight:600}
.fpick-list li:hover{''')
rep('.fpick-list li:hover{background', '#mealFavPick{min-width:0;max-width:100%}#mealFavBtn{max-width:100%;min-width:0}#mealFavBtnTxt{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n.fpick-list li:hover{background')
rep('.ofgrp{font:700 12px', '.ofgrp,.fpick-list li.ofgrp{font:700 12px')
rep('#ofList li small{display:block', '#ofList li small,#mealFavList li small{display:block')

import re
def txt(old_en, new_en, new_da):
    """swap a key of TXT / ATT"""
    global h
    m = re.search(r'"%s": "((?:[^"\\]|\\.)*)"' % re.escape(old_en), h)
    assert m, old_en
    h = h[:m.start()] + '"%s": "%s"' % (new_en, new_da) + h[m.end():]
txt("Type a name or tap ▾ to pick a saved meal or food, or enter something new, like a restaurant dish. Add it to this day only, or add it and save it to My foods.",
    "Type a name to search your own foods and the standard foods, or tap ▾ to browse them. You can also enter something new, like a restaurant dish. Add it to this day only, or add it and save it to My foods.",
    "Skriv et navn for at søge i dine egne fødevarer og standardfødevarerne, eller tryk på ▾ for at se dem alle. Du kan også indtaste noget nyt, f.eks. en restaurantret. Tilføj det kun til denne dag, eller tilføj det, og gem det i Mine fødevarer.")
txt("Put foods together once and add the whole meal in one tap. Add saved foods below.",
    "Put foods together once and add the whole meal in one tap. Search your saved foods and the standard foods below.",
    "Sæt fødevarer sammen én gang, og tilføj hele måltidet med ét tryk. Søg i dine gemte fødevarer og standardfødevarerne nedenfor.")
txt("Search saved foods to add", "Search foods to add", "Søg efter fødevarer, du vil tilføje")
m = re.search(r'var TXT=\{', h); assert m
h = h[:m.end()] + '"Standard foods: The Danish Food Composition Database (fcdb.fooddata.dk), version 6.1, May 2026, National Food Institute, Technical University of Denmark (CC BY 4.0). Chicken breast without skin: USDA FoodData Central. We picked the foods, shortened the names and estimated the cooked weights.": "Standardfødevarer: Den Danske Fødevaredatabase (fcdb.fooddata.dk), version 6.1, maj 2026, DTU Fødevareinstituttet (CC BY 4.0). Kyllingebryst uden skind: USDA FoodData Central. Vi har udvalgt fødevarerne, forkortet navnene og anslået vægten efter tilberedning.", ' + h[m.end():]
m = re.search(r'[ ,]ATT ?= ?\{', h); assert m
h = h[:m.end()] + '"Search foods": "Søg efter fødevarer", ' + h[m.end():]
open(out, "w", encoding="utf-8").write(h)
print("ok", len(foods), "foods,", len(h.encode()) // 1024, "KB")
