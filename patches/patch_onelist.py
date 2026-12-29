"""One food list: own foods and standard foods together in the same groups; the Saved foods card is gone. python3 patch_onelist.py in.html out.html"""
import sys, re
h = open(sys.argv[1], encoding="utf-8").read()
def rep(a, b, n=1):
    global h
    assert h.count(a) == n, (h.count(a), a[:110]); h = h.replace(a, b)
def cut(a, b, new=""):
    """from the first a up to (not including) the next b"""
    global h
    assert h.count(a) == 1, (h.count(a), a[:90]); i = h.index(a); j = h.index(b, i); h = h[:i] + new + h[j:]

# ---- the card goes, its Edit and Remove move to Changes in food ----
cut('''    <div class="panel">
      <h2 class="sec">Saved foods</h2>''', '''    <div class="panel">
      <h2 class="sec" id="libFormTitle">''')
cut('''#libFavs .li{display:grid''', '''@media (max-width:520px){
  #libFavs''')
cut('''@media (max-width:520px){
  #libFavs''', '\n', '') if False else None
i = h.index('@media (max-width:520px){\n  #libFavs'); j = h.index('\n}\n', i) + 3; h = h[:i] + '''.ofown{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;font-size:14px;color:var(--muted)}
.ofown[hidden]{display:none}
.ofown .rm{margin:0}
''' + h[j:]
rep('''      <div class="dayhead">
        <div class="f"><label for="ofBasis">''', '''      <div class="ofown" id="ofOwn" hidden></div>
      <div class="dayhead">
        <div class="f"><label for="ofBasis">''')
cut('''  function favPick(open){''', '''  $("#mealFavQ").addEventListener("input"''')
cut('''  $("#libFavList").addEventListener("click"''', '''  $("#libFavs").addEventListener("click"''')
rep('''  $("#libFavs").addEventListener("click"''', '''  /* the food named in Changes in food is one of the user's own: Edit and Remove */
  function ofClear(){["ofName","ofGrams","ofKcal","ofP","ofC","ofF"].forEach(function(id){$("#"+id).value=""});$("#ofBasis").value="0";$("#ofMsg").textContent=""}
  function ofOwnUpd(){
    var box=$("#ofOwn"),f=ofMealId?null:favByName(ofBase());box.hidden=!f;
    box.innerHTML=f?"<span>"+Tr("One of your own foods","En af dine egne fødevarer")+'</span><button class="btn" type="button" data-act="lfedit" data-id="'+esc(f.id)+'" aria-label="'+Tr("Edit ","Redigér ")+esc(f.name)+'">'+Tr("Edit","Redigér")+'</button><button class="rm" type="button" data-act="lfrm" data-id="'+esc(f.id)+'" aria-label="'+Tr("Remove ","Fjern ")+esc(f.name)+Tr(" from My foods"," fra Mine fødevarer")+'">'+(armedKey==="lf:"+f.id?Tr("Tap again","Tryk igen"):Tr("Remove","Fjern"))+"</button>":"";
  }
  $("#ofOwn").addEventListener("click"''')
cut('''    if(b.dataset.act==="lfclr")''', '''    if(b.dataset.act==="lfedit"){''')
rep('''      state.libEdit=id;
      $("#libBasis")''', '''      state.libEdit=id;$("#libGroup").value=f.g||"";
      $("#libBasis")''')
rep('''      state.libSel=null;
      touch("foodlib");renderLib();renderFood();''', '''      ofClear();
      $("#ofMsg").textContent=Tr('Removed "','Fjernede "')+f.name+Tr('" from My foods. What you have logged stays.','" fra Mine fødevarer. Det, du har logget, bliver stående.');
      touch("foodlib");renderLib();renderFood();ofUpd();''')
cut('''    if(state.libSel&&!favs.some''', '''    var mq=$("#mealFavQ")''', '    ofOwnUpd();\n')
m = re.search(r',?libSel:null', h); assert m and len(re.findall('libSel', h)) == 1, re.findall('.{20}libSel.{20}', h); h = h[:m.start()] + h[m.end():]
rep('''  function ofUpd(){
''', '''  function ofUpd(){
    ofOwnUpd();
''')

# ---- groups for the user's own foods ----
cut('''  /* the top of an open list: My foods''', '''  function stdTag(s){''', '''  /* An open list starts with the groups: my own foods, saved meals (only in Changes in food), then the food groups. A group shows
     my own foods first, then the standard ones. seg: -1 = the groups, "own", "meals" or the number of a food group. */
  function segOf(v){return /^-?\\d+$/.test(v)?+v:v}
  function segName(s){return s==="own"?Tr("My own foods","Mine egne fødevarer"):s==="meals"?Tr("Saved meals","Gemte måltider"):DA?STDG[s][0]:STDG[s][1]}
  function segRow(s,n){return '<li class="stdg" role="option" data-sg="'+s+'"><span>'+segName(s)+(n?" ("+n+")":"")+'</span><span aria-hidden="true">\\u203a</span></li>'}
  function segRows(meals){
    var n=state.foodLib.favs.length;
    return (n?segRow("own",n):"")+(meals?segRow("meals",meals):"")+STDG.map(function(g,i){return segRow(i)}).join("");
  }
  function segBack(s){return '<li class="stdg stdb" role="option" data-sg="-1"><span aria-hidden="true">\\u2039</span>'+Tr("All groups","Alle grupper")+"</li>"+ofGroup(segName(s))}
  function ownFoods(){return state.foodLib.favs.slice().sort(function(a,b){return daCmp(a.name,b.name)})}
  function ownIn(s){return s==="own"?ownFoods():typeof s==="number"&&s>=0?ownFoods().filter(function(f){return favGroup(f)===s}):[]}
  function stdIn(s){return typeof s==="number"&&s>=0?stdAll().filter(function(x){return x.g===s&&!favByName(x.name)}):[]}
  function ownTag(f){return (f.b===100?Tr("My own · per 100 g","Min egen · pr. 100 g"):Tr("My own · one serving","Min egen · én portion"))+" · "+fmtInt(f.kcal)+" kcal"}
  /* the group of one of my own foods: the one chosen in Save a food, else a guess from its name (-1 = no idea, then it's only under My own foods) */
  function groupNo(k){for(var i=0;i<STDG.length;i++)if(STDG[i][1]===k)return i;return -1}
  function favGroup(f){var i=f.g?groupNo(f.g):-1;return i>=0?i:groupGuess(f.name)}
  /* common words that settle it before the name is compared with the standard foods; the first hit wins */
  var GRULE=[
    [/protein(pulver|shake)|whey|kasein|casein|protein powder|pudding|budding|ris ?a? ?la ?mande/,"Eggs, milk and cheese"],
    [/(protein|müsli|energi|snack)[ -]?bar|barebells|slik|candy|chokolade|chocolate|kage|cake|cookie|småkage|(^| )is$|ice cream|popcorn|kartoffelchips|(^| )chips/,"Sweets, cakes and snacks"],
    [/pizza|burger(?!bolle|ryg)|kebab|shawarma|durum|sushi|pomfrit|nuggets/,"Fast food and takeaway"],
    [/hummus|dressing|sauce|sovs|ketchup|sennep|mustard|syltetøj|marmelade/,"Sauces and extras"],
    [/pålæg|leverpostej|spegepølse|salami|hamburgerryg|skinke|(^| )ham( |$)/,"Cold cuts and spreads"],
    [/peanut ?butter|jordnøddesmør|mandelsmør|nødder|(^| )nuts/,"Nuts, seeds, oil and butter"],
    [/(^| )(rosenkål|grønt|vegetables|salat|salad)|grøntsager/,"Vegetables"],
    [/banan|bær( |$)|(^| )æbler?( |$)|vindrue|appelsin|(^| )pærer?( |$)/,"Fruit and berries"],
    [/wrap|tortilla|pita|bolle(r)?$|burgerbolle|toast|knækbrød|brød|(jasmin|basmati|brune? |fuldkorns|parboiled )ris|(^| )ris( |$)|nudler|noodles|spaghetti/,"Bread, grains, rice and potatoes"],
    [/ost( |$)|(^| )æg|cheese/,"Eggs, milk and cheese"]
  ];
  var GUESS={},GWORDS=null,GSTOP={};
  "uden med fra til og af på ca the with without and for rå råt raw kogt kogte ukogt ukogte boiled cooked uncooked stegt fried tilberedt skind skin fedt fat mager lean let light mild frost frozen dåse canned tør tørret dried naturel plain fuldkorn wholegrain hel hele whole rød røde red grøn grønne green hvid hvide white sort sorte black gul yellow mørk dark lys øko økologisk organic stor lille small large skiver sliced ny frisk fresh sukker sugar salt smag gram pris x takeaway fastfood".split(" ").forEach(function(w){GSTOP[w]=1});
  function gWords(s){return s.toLowerCase().split(/[^a-z0-9æøåéèüöä]+/).filter(function(w){return w.length>1&&!GSTOP[w]&&!/^\\d+$/.test(w)})}
  function groupGuess(name){
    var nm=String(name||"").trim().toLowerCase();if(!nm)return -1;
    if(GUESS["$"+nm]!=null)return GUESS["$"+nm];
    var g=-1,exact=stdAll().filter(function(s){return s.name.toLowerCase()===nm})[0];
    if(exact)g=exact.g;
    else{
      GRULE.some(function(r){if(r[0].test(nm)){g=groupNo(r[1]);return true}});
    }
    if(g<0){
      if(!GWORDS)GWORDS=STDF.map(function(r){return {g:r[8],w:gWords(r[0]+" "+r[1]+" "+r[2]),n:gWords(r[0]+" "+r[1])}});
      var ws=gWords(nm),best=0,vote=[];
      GWORDS.forEach(function(r){
        var sc=0;
        ws.forEach(function(w){
          if(r.n.indexOf(w)>=0)sc+=4;else if(r.w.indexOf(w)>=0)sc+=3;
          else if(r.w.some(function(k){return k.length>3&&w.length>k.length&&w.slice(-k.length)===k}))sc+=2;   /* Danish compounds: the last part says what it is */
        });
        if(sc>best){best=sc;vote=[]}
        if(sc&&sc===best)vote[r.g]=(vote[r.g]||0)+1;
      });
      var top=0;vote.forEach(function(n,i){if(n>top){top=n;g=i}});
    }
    return GUESS["$"+nm]=g;
  }
''')
rep('  var ofStd=null,ofSeg=-1,mStd=null,mSeg=-1;   /* open lists: standard foods or my own (null = not chosen yet), and which group */', '  var ofSeg=-1,mSeg=-1;   /* which group the open lists show */')
rep('''    else tag=(h.t==="f"?(it.b===100?Tr("Saved · per 100 g","Gemt · pr. 100 g"):Tr("Saved · one serving","Gemt · én portion")):Tr("Logged before","Logget før"))+" · "+fmtInt(it.kcal)+" kcal";''',
    '''    else tag=h.t==="f"?ownTag(it):Tr("Logged before","Logget før")+" · "+fmtInt(it.kcal)+" kcal";''')
cut('''      var fs=state.foodLib.favs.slice()''', '''    }
    delete list.dataset.all;''', '''      ofHits=ofSeg==="meals"?meals.map(function(m){return {t:"m",it:m}}):ownIn(ofSeg).map(function(f){return {t:"f",it:f}}).concat(stdIn(ofSeg).map(function(s){return {t:"d",it:s}}));
      list.innerHTML=ofSeg===-1?segRows(meals.length):segBack(ofSeg)+(ofHits.length?ofHits.map(ofLi).join(""):Tr('<li class="none">Nothing here yet</li>','<li class="none">Intet her endnu</li>'));
      list.scrollTop=0;list.dataset.all="1";list.hidden=false;$("#ofName").setAttribute("aria-expanded","true");$("#ofAll").setAttribute("aria-expanded","true");return;
''')
rep('''/* all=true: the ▾ button lists every saved meal, then every saved food, A–Z, without typing */''', '''/* all=true: the ▾ button opens the groups, without typing */''')
rep('''    var own=ofHits.length,std=stdFind(q,14);
    ofHits=ofHits.concat(std.map(''', '''    ofHits=ofHits.concat(stdFind(q,14).filter(function(s){return !favByName(s.name)}).map(''')
cut('''    list.innerHTML=ofHits.slice(0,own)''', '''    list.hidden=false;$("#ofName").setAttribute("aria-expanded","true");
  }''', '''    list.innerHTML=ofHits.map(ofLi).join("");
''')
rep('''    var b=ev.target.closest("[data-sv]"),g=ev.target.closest("[data-sg]");
    if(b||g)ev.stopPropagation();
    if(b){ofStd=b.dataset.sv==="std";ofSeg=-1;ofSuggest(true);return}
    if(g){ofSeg=+g.dataset.sg;ofSuggest(true);return}''', '''    var g=ev.target.closest("[data-sg]");
    if(g){ev.stopPropagation();ofSeg=segOf(g.dataset.sg);ofSuggest(true);return}''')
rep('''  $("#ofAll").addEventListener("click",function(){if(''', '''  $("#ofAll").addEventListener("click",function(){ofSeg=-1;if(''')

rep('''  $("#ofName").addEventListener("keydown",function(ev){if(ev.key==="Escape")ofHide();if(''', '''  document.addEventListener("keydown",function(ev){if(ev.key==="Escape"&&!$("#ofList").hidden)ofHide()});
  $("#ofName").addEventListener("keydown",function(ev){if(''')

# ---- Build a meal ----
rep('''  $("#mealFavBtn").addEventListener("click",function(){mealPick(''', '''  $("#mealFavBtn").addEventListener("click",function(){if($("#mealFavList").hidden&&mSeg!==-1){mSeg=-1;renderLib()}mealPick(''')
rep('''    var sb=ev.target.closest("[data-sv]"),sg=ev.target.closest("[data-sg]");
    if(sb||sg){ev.stopPropagation();if(sb){mStd=sb.dataset.sv==="std";mSeg=-1}else mSeg=+sg.dataset.sg;renderLib()''', '''    var sg=ev.target.closest("[data-sg]");
    if(sg){ev.stopPropagation();mSeg=segOf(sg.dataset.sg);renderLib()''')
cut('''    var mq=$("#mealFavQ").value.trim(),mf=''', '''    if(mealSel&&!stdById''', '''    var mq=$("#mealFavQ").value.trim(),mf=mq?favs.filter(function(f){return fmatch(f.name,mq)}):ownIn(mSeg);
    var ms=mq?stdFind(mq,14).filter(function(s){return !favByName(s.name)}):stdIn(mSeg),mtop=mq?"":mSeg===-1?segRows(0):segBack(mSeg);
''')
rep('''(favs.length?Tr("Choose a saved food (","Vælg en gemt fødevare (")+favs.length+")":Tr("No saved foods yet","Ingen gemte fødevarer endnu"));''', '''Tr("Choose a food","Vælg en fødevare");''')
rep('''title="'+esc(f.name)+'">'+esc(f.name)+"</li>"}).join("")+
      (ms.length?(mq?ofGroup(Tr("Standard foods","Standardfødevarer")):"")+ms.map(''', '''title="'+esc(f.name)+'">'+esc(f.name)+"<small>"+ownTag(f)+"</small></li>"}).join("")+
      (ms.length?ms.map(''')
rep("This meal is empty. Add saved foods above.", "This meal is empty. Add foods above."); rep("Måltidet er tomt. Tilføj gemte fødevarer ovenfor.", "Måltidet er tomt. Tilføj fødevarer ovenfor.")
rep('''works like the Saved foods one: search''', '''works like the list in Changes in food: search''')

# ---- Save a food: the group ----
rep('''autocomplete="off" placeholder="For example Greek yoghurt"></div>
      </div>
''', '''autocomplete="off" placeholder="For example Greek yoghurt"></div>
      </div>
      <div class="dayhead"><div class="f wide"><label for="libGroup">Group</label><select id="libGroup"></select></div></div>
''')
rep('''  function updateLibBtn(){''', '''  /* "Automatic" says which group the name would land in */
  function libGroupUpd(){
    var s=$("#libGroup"),g=groupGuess($("#libName").value),t=Tr("Automatic","Automatisk")+(g>=0?": "+segName(g):"");
    if(!s.options.length)s.innerHTML='<option value=""></option>'+STDG.map(function(x){return '<option value="'+x[1]+'">'+(DA?x[0]:x[1])+"</option>"}).join("");
    s.options[0].textContent=t;
  }
  function updateLibBtn(){libGroupUpd();''')
rep('''$("#libBasis").value="100";state.libEdit=null;''', '''$("#libBasis").value="100";$("#libGroup").value="";state.libEdit=null;''')
rep('''b:$("#libBasis").value==="100"?100:0};
    if(state.libEdit){''', '''b:$("#libBasis").value==="100"?100:0,g:$("#libGroup").value};
    if(state.libEdit){''')
rep('''f.f=e.f;f.b=e.b;mc=''', '''f.f=e.f;f.b=e.b;if(e.g)f.g=e.g;else delete f.g;if(ofBase().toLowerCase()===oldNm.toLowerCase()){ofClear();ofUpd()}mc=''')
rep('''old.f=e.f;old.b=e.b||0;syncMealsFav''', '''old.f=e.f;old.b=e.b||0;if(e.g)old.g=e.g;syncMealsFav''')
rep('''    state.foodLib.favs.push({id:rid(),name:e.name,kcal:e.kcal,p:e.p,c:e.c,f:e.f,b:e.b||0});''', '''    var nf={id:rid(),name:e.name,kcal:e.kcal,p:e.p,c:e.c,f:e.f,b:e.b||0};if(e.g)nf.g=e.g;state.foodLib.favs.push(nf);''')
rep('''e.id=typeof r.id==="string"&&r.id?r.id:rid();favs.push(e);''', '''e.id=typeof r.id==="string"&&r.id?r.id:rid();if(typeof r.g==="string"&&groupNo(r.g)>=0)e.g=r.g;favs.push(e);''')
rep('''<optgroup label="Saved foods">','<optgroup label="Gemte fødevarer">\'''', '''<optgroup label="My own foods">','<optgroup label="Mine egne fødevarer">\'''')

# ---- texts and styles ----
rep('Choose a saved food to add', 'Choose a food to add', 2); rep('Vælg en gemt fødevare, der skal tilføjes', 'Vælg en fødevare, der skal tilføjes')
cut('''.fpick-list li.stdsw{''', '''.fpick-list li.stdg{''')
rep('Search your saved foods and the standard foods below.</p>', 'Search all foods below.</p>')
rep('Type a name to search your own foods and the standard foods, or tap ▾ to browse them. You can', 'Type a name to search all foods, or tap ▾ to browse them by group. Pick one of your own to edit or remove it. You can', 2)
rep('for at søge i dine egne fødevarer og standardfødevarerne, eller tryk på ▾ for at se dem alle. Du', 'for at søge i alle fødevarer, eller tryk på ▾ for at se dem i grupper. Vælg en af dine egne for at redigere eller fjerne den. Du')
rep('one tap. Search your saved foods and the standard foods below.": "', 'one tap. Search all foods below.": "'); rep('Søg i dine gemte fødevarer og standardfødevarerne nedenfor.', 'Søg i alle fødevarer nedenfor.')
rep('/* Saved foods picker: our own list', '/* Food picker: our own list')
for k in ("Pick a saved food to edit or remove it. To add food to a day, use Changes in food above.", "Saved foods", "Search saved foods", "Choose a saved food"):
    h, n = re.subn(r'"%s": "[^"]*"(, ?|\s*,\s*)?' % re.escape(k), '', h); print(k[:30], n)
m = re.search(r'var TXT=\{', h); h = h[:m.end()] + '"Group": "Gruppe", ' + h[m.end():]
open(sys.argv[2], "w", encoding="utf-8").write(h); print("ok", len(h.encode()) // 1024, "KB")
