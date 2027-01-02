"""One long A-Z food list, no groups. Runs on the page patch_onelist.py made. python3 patch_flat.py in.html out.html"""
import sys
h = open(sys.argv[1], encoding="utf-8").read()
def rep(a, b, n=1):
    global h
    assert h.count(a) == n, (h.count(a), a[:110]); h = h.replace(a, b)
def cut(a, b, new=""):
    global h
    assert h.count(a) == 1, (h.count(a), a[:90]); i = h.index(a); j = h.index(b, i); h = h[:i] + new + h[j:]
cut('.fpick-list li.stdg{', '#mealFavPick{min-width:0')
rep('''      <div class="dayhead"><div class="f wide"><label for="libGroup">Group</label><select id="libGroup"></select></div></div>\n''', '')
rep('"Group": "Gruppe", ', '')
rep('if(typeof r.g==="string"&&groupNo(r.g)>=0)e.g=r.g;', '')
cut('  var STDG=', '\n', '  var DRINKS=12;   /* the last number in a row of STDF is its kind of food; only drinks (12) are used, for the tip about dl */')
rep('STDG[s.g][1]==="Drinks"', 's.g===DRINKS')
cut('  /* An open list starts with the groups', '  function ownTag(f)', '''  /* an open list: every food A-Z, my own and the standard ones together */
  function foodsAZ(){
    return state.foodLib.favs.map(function(f){return {t:"f",it:f}}).concat(stdAll().filter(function(s){return !favByName(s.name)}).map(function(s){return {t:"d",it:s}}))
      .sort(function(a,b){return daCmp(a.it.name,b.it.name)});
  }
''')
cut('  /* the group of one of my own foods:', '  function stdTag(s)')
rep('  var ofSeg=-1,mSeg=-1;   /* which group the open lists show */\n', '')
rep('names that start with the text come first */', 'names that start with the text come first, each part A-Z */')
rep('return a.concat(b).slice(0,n);', 'var az=function(x,y){return daCmp(x.name,y.name)};return a.sort(az).concat(b.sort(az)).slice(0,n);')
rep('stdFind(q,14).filter(function(s){return !favByName(s.name)})', 'stdFind(q,40)'); rep('stdFind(mq,14).filter(function(s){return !favByName(s.name)})', 'stdFind(mq,40)')
cut('      ofHits=ofSeg==="meals"', '      list.scrollTop=0;list.dataset.all', '''      var fz=foodsAZ();ofHits=meals.map(function(m){return {t:"m",it:m}}).concat(fz);
      list.innerHTML=ofHits.map(function(h,i){return (meals.length&&i===0?ofGroup(Tr("Saved meals","Gemte måltider")):meals.length&&i===meals.length?ofGroup(Tr("All foods A–Z","Alle fødevarer A–Å")):"")+ofLi(h,i)}).join("");
''')
rep('/* all=true: the ▾ button opens the groups, without typing */', '/* all=true: the ▾ button lists the saved meals, then every food A-Z, without typing */')
rep('if(q)state.foodLib.favs.forEach(function(f){if(fmatch', 'if(q)state.foodLib.favs.slice().sort(function(a,b){return daCmp(a.name,b.name)}).forEach(function(f){if(fmatch')
rep('function(){ofSeg=-1;if(', 'function(){if(')
cut('    var g=ev.target.closest("[data-sg]");\n', '    var', '') if False else None
i = h.index('    var g=ev.target.closest("[data-sg]");'); j = h.index('return}\n', i) + 8; h = h[:i] + h[j:]
i = h.index('    var sg=ev.target.closest("[data-sg]");'); j = h.index('return}\n', i) + 8; h = h[:i] + h[j:]
cut('  /* "Automatic" says which', '  function updateLibBtn(){'); rep('function updateLibBtn(){libGroupUpd();', 'function updateLibBtn(){')
rep('$("#libGroup").value="";', ''); rep(',g:$("#libGroup").value}', '}'); rep('$("#libGroup").value=f.g||"";', '')
rep('if(e.g)f.g=e.g;else delete f.g;', ''); rep('if(e.g)old.g=e.g;', '')
rep('var nf={id:rid(),name:e.name,kcal:e.kcal,p:e.p,c:e.c,f:e.f,b:e.b||0};if(e.g)nf.g=e.g;state.foodLib.favs.push(nf);', 'state.foodLib.favs.push({id:rid(),name:e.name,kcal:e.kcal,p:e.p,c:e.c,f:e.f,b:e.b||0});')
# Build a meal: the long list is only drawn while it is open
rep('if($("#mealFavList").hidden&&mSeg!==-1){mSeg=-1;renderLib()}mealPick($("#mealFavList").hidden)', 'var l=$("#mealFavList"),o=l.hidden;l.hidden=!o;if(o)renderLib();mealPick(o)')
i = h.index('    var mq=$("#mealFavQ").value.trim(),mf='); j = h.index('    if(mealSel&&!stdById', i)
h = h[:i] + '''    var mq=$("#mealFavQ").value.trim(),mf=mq?favs.filter(function(f){return fmatch(f.name,mq)}):[],ms=mq?stdFind(mq,40):[];
    var mrows=mq?mf.map(function(f){return {t:"f",it:f}}).concat(ms.map(function(s){return {t:"d",it:s}})):$("#mealFavList").hidden?[]:foodsAZ();
''' + h[j:]
i = h.index('    $("#mealFavList").innerHTML=mtop+'); j = h.index('\n    ', h.index('ms.map(', i)); print(repr(h[i:j + 200]))
h = h[:i] + '''    $("#mealFavList").innerHTML=(mq&&!mrows.length?Tr('<li class="none">No foods match</li>','<li class="none">Ingen fødevarer matcher</li>'):"")+
      mrows.map(function(r){var f=r.it;return '<li role="option" data-id="'+esc(f.id)+'" aria-selected="'+(f.id===mealSel)+'" title="'+esc(f.name)+'">'+esc(f.name)+"<small>"+(r.t==="f"?ownTag(f):stdTag(f))+"</small></li>"}).join("");''' + h[j:]
rep('or tap ▾ to browse them by group. Pick', 'or tap ▾ to see them all A–Z. Pick', 2)
rep('eller tryk på ▾ for at se dem i grupper. Vælg', 'eller tryk på ▾ for at se dem alle fra A til Å. Vælg')
open(sys.argv[2], "w", encoding="utf-8").write(h); print("ok", len(h.encode()) // 1024, "KB")
