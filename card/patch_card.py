"""Warm-up sets and exercise notes on the Workout card. python3 patch_card.py in.html out.html (in = after patch_foods.py)"""
import sys, re
h = open(sys.argv[1], encoding="utf-8").read()
def rep(a, b, n=1):
    global h
    assert h.count(a) == n, (h.count(a), a[:100])
    h = h.replace(a, b)

# ---- data ----
rep('info:true,tick:false,', 'info:true,tick:false,warm:true,note:true,notes:[],')
rep('state.info,state.tick])', 'state.info,state.tick,state.warm,state.note])', 2)
rep('''    state.info=v.info!==false;''', '''    state.warm=v.warm!==false;state.note=v.note!==false;   /* warm-up sets and notes on the exercises; on unless turned off */
    state.info=v.info!==false;''')
rep('info:state.info,tick:state.tick', 'info:state.info,tick:state.tick,warm:state.warm,note:state.note', 3)
rep('''  function cleanDoc(d){
''', '''  /* warm-up sets: kept next to the sets (e.warm = [{w: kg, r: reps}]) so nothing that counts sets, records or progress sees them */
  function cleanWarm(a){return (Array.isArray(a)?a:[]).filter(function(x){return x&&typeof x==="object"}).slice(0,MAXWARM).map(function(x){return {w:typeof x.w==="number"&&x.w>=0?x.w:null,r:typeof x.r==="number"&&x.r>=0?x.r:null}})}
  /* notes that stay with an exercise: [{n: name, t: text}], saved in their own doc "exnotes" (an older version of the app leaves it alone) */
  function cleanNotes(d){
    var seen={},out=[];
    (d&&Array.isArray(d.items)?d.items:[]).forEach(function(x){
      if(!x||typeof x.n!=="string"||typeof x.t!=="string"||!x.t.trim())return;
      var n=exName(x.n);if(seen["$"+n]||out.length>=400)return;seen["$"+n]=1;out.push({n:n,t:x.t.slice(0,MAXNOTE)});
    });
    return out;
  }
  function noteOf(n){var x=state.notes.filter(function(k){return k.n===n})[0];return x?x.t:""}
  function setNote(n,t){state.notes=state.notes.filter(function(k){return k.n!==n});if(t.trim())state.notes.push({n:n,t:t.slice(0,MAXNOTE)});touch("exnotes")}
  function cleanDoc(d){
''')
rep('var MAXSETS=6,', 'var MAXSETS=6, MAXWARM=6, MAXNOTE=200,')
rep('''      return {uid:e.uid||rid(),name:exName(e.name),group:cleanGroup(e.group),sets:n,rep:cleanRep(e.rep),weights:w,reps:r};
''', '''      var x={uid:e.uid||rid(),name:exName(e.name),group:cleanGroup(e.group),sets:n,rep:cleanRep(e.rep),weights:w,reps:r},wm=cleanWarm(e.warm);
      if(wm.length)x.warm=wm;
      return x;
''')
rep('"foodlib","weekplan"].indexOf(key)', '"foodlib","weekplan","exnotes"].indexOf(key)')
rep('''    if(key==="weekplan")return JSON''', '''    if(key==="exnotes")return {items:JSON.parse(JSON.stringify(state.notes))};
    if(key==="weekplan")return JSON''')
rep('''      else if(key==="weekplan"){var wkr''', '''      else if(key==="exnotes")state.notes=cleanNotes(v);
      else if(key==="weekplan"){var wkr''')
rep('foodLib:state.foodLib,week:state.week}', 'foodLib:state.foodLib,week:state.week,notes:state.notes}', 2)
rep('if(fl)state.foodLib=fl}', 'if(fl)state.foodLib=fl;state.notes=cleanNotes({items:r.notes})}')
rep('''incWeek=null,incDaily={}''', '''incWeek=null,incNotes=null,incDaily={}''')
rep('''        if(d.id==="weekplan"){incWeek=cleanWeek(data);return}''', '''        if(d.id==="weekplan"){incWeek=cleanWeek(data);return}
        if(d.id==="exnotes"){incNotes=cleanNotes(data);return}''')
rep('''      if(incWeek&&!pending.weekplan''', '''      if(incNotes&&!pending.exnotes&&JSON.stringify(incNotes)!==JSON.stringify(state.notes)){state.notes=incNotes;notesPaint()}
      if(incWeek&&!pending.weekplan''')
# import / rename
rep('''week:cleanWeek(r.week)};
''', '''week:cleanWeek(r.week),notes:cleanNotes({items:r.notes})};
''')
rep('''    if(d.week){Object.keys(d.week.weeks)''', '''    if(d.notes.length){state.notes=cleanNotes({items:d.notes.concat(state.notes)});touch("exnotes")}
    if(d.week){Object.keys(d.week.weeks)''')
rep('kb=state.bar;setIn(r);', 'kb=state.bar,kw=state.warm,kn=state.note;setIn(r);if(typeof r.warm!=="boolean")state.warm=kw;if(typeof r.note!=="boolean")state.note=kn;')
rep('''    if(state.progEx===o)state.progEx=nn;
''', '''    if(state.progEx===o)state.progEx=nn;
    if(noteOf(o)){var nt=noteOf(o);state.notes=state.notes.filter(function(k){return k.n!==o});setNote(nn,nt)}
''')

# ---- the card ----
rep('''  function editBox(e){
    var full=hasSets(e),''', '''  function hasWarm(e){return !!e.warm&&e.warm.some(function(x){return x.w!=null||x.r!=null})}
  function hasData(e){return hasSets(e)||hasWarm(e)}   /* anything typed in, so it isn't replaced or swapped without asking */
  function warmTxt(e){var a=(e.warm||[]).filter(function(x){return x.w!=null||x.r!=null});return setsTxt({name:"",sets:a.length,weights:a.map(function(x){return x.w}),reps:a.map(function(x){return x.r})})}
  /* the latest earlier workout with warm-ups for this exercise */
  function lastWarm(name){
    var ds=pastCache&&pastCache.date===state.date?pastCache.ds:Object.keys(state.sessions).filter(function(d){return d<state.date}).sort().reverse();
    for(var i=0;i<ds.length;i++){var e=state.sessions[ds[i]].exercises.filter(function(x){return x.name===name&&hasWarm(x)})[0];if(e)return warmTxt(e)}
    return "";
  }
  function warmBox(e){
    if(isTimed(e.name))return "";
    var l=lastWarm(e.name),w=e.warm||[];
    return '<div class="warm">'+(l?'<p class="nudge">'+Tr("Latest warm-up: ","Seneste opvarmning: ")+esc(l)+"</p>":"")+
      (w.length?'<div class="grid wgrid">'+w.map(function(x,i){var lab=esc(e.name)+Tr(" warm-up set "," opvarmningssæt ")+(i+1);
        return '<span class="sn">'+Tr("Warm ","Opv. ")+(i+1)+'</span><input type="number" inputmode="decimal" step="0.5" min="0" id="ww-'+e.uid+"-"+i+'" data-wk="w" data-s="'+i+'" data-u="'+e.uid+'" aria-label="'+lab+Tr(" weight in kg"," vægt i kg")+'" placeholder="kg" value="'+(x.w!=null?fmt(x.w):"")+'">'+
          '<input type="number" inputmode="numeric" step="1" min="0" id="wr-'+e.uid+"-"+i+'" data-wk="r" data-s="'+i+'" data-u="'+e.uid+'" aria-label="'+lab+' reps" placeholder="reps" value="'+(x.r!=null?x.r:"")+'">'+
          '<button class="wx" type="button" data-act="wdel" data-s="'+i+'" data-u="'+e.uid+'" aria-label="'+Tr("Remove","Fjern")+" "+lab+'">\\u00d7</button>'}).join("")+"</div>":"")+
      (w.length<MAXWARM?'<button class="wadd" type="button" data-act="wadd" data-u="'+e.uid+'" aria-label="'+Tr("Add a warm-up set to ","Tilføj et opvarmningssæt til ")+esc(e.name)+'">'+Tr("+ Warm-up set","+ Opvarmningssæt")+"</button>":"")+"</div>";
  }
  function noteP(e){var t=noteOf(e.name);return '<p class="exnote" data-note="'+esc(e.name)+'"'+(t?"":" hidden")+">"+esc(t)+"</p>"}
  /* notes changed on another device: only the text changes, so a set being typed is never redrawn */
  function notesPaint(){
    document.querySelectorAll("#list [data-note]").forEach(function(p){var t=noteOf(p.dataset.note);p.textContent=t;p.hidden=!t});
    document.querySelectorAll("#list [data-notein]").forEach(function(f){if(f!==document.activeElement)f.value=noteOf(f.dataset.notein)});
  }
  function editBox(e){
    var full=hasData(e),''')
rep('''return '<div class="exedit"><div class="edsets">''', '''return '<div class="exedit"><div class="f ednote"><label for="nt-'+e.uid+'">'+Tr("Your note","Din note")+'</label><textarea id="nt-'+e.uid+'" rows="2" maxlength="'+MAXNOTE+'" data-notein="'+esc(e.name)+'" placeholder="'+Tr("E.g. seat on 4, narrow grip","F.eks. sæde på 4, smalt greb")+'">'+esc(noteOf(e.name))+'</textarea><p class="note">'+Tr("Stays with this exercise and shows every time you do it.","Følger øvelsen og vises, hver gang du laver den.")+'</p></div><div class="edsets">''')
rep('Tr("This only changes this workout, not your plan.","Det ændrer kun denne træning, ikke din plan.")', 'Tr("Sets, swap and remove only change this workout, not your plan.","Sæt, bytte og fjern ændrer kun denne træning, ikke din plan.")')
rep('''(ed?editBox(e):"")+
      '<p class="last">'+lastTxt+'</p>'+nudgeHtml(e,last)+
''', '''(ed?editBox(e):"")+noteP(e)+
      '<p class="last">'+lastTxt+'</p>'+nudgeHtml(e,last)+warmBox(e)+
''')
rep('''"<span>"+esc(setsTxt(e))+"</span></div>"''' if h.count('''"<span>"+esc(setsTxt(e))+"</span></div>"''') else '''"</b><span>"+esc(setsTxt(e))+"</span></div>"''',
    '''"</b><span>"+esc(setsTxt(e))+"</span>"+(state.warm&&hasWarm(e)?'<small class="dlw">'+Tr("Warm-up: ","Opvarmning: ")+esc(warmTxt(e))+"</small>":"")+"</div>"''')
rep('''    if(e.weights[i]!=null||e.reps[i]!=null){w.push(e.weights[i]);r.push(e.reps[i])}
''' if False else '''      if(w.length){e.weights=w;e.reps=r;e.sets=w.length;kept.push(e)}
''', '''      if(e.warm){e.warm=e.warm.filter(function(x){return x.w!=null||x.r!=null});if(!e.warm.length)delete e.warm}
      if(w.length){e.weights=w;e.reps=r;e.sets=w.length;kept.push(e)}
''')
rep('''    var logged=!!s&&s.exercises.some(function(e){return e.weights.some(function(v){return v!=null})||e.reps.some(function(v){return v!=null})});''', '''    var logged=!!s&&s.exercises.some(hasData);''', 2)
rep('''    var logged=!!s&&s.exercises.some(function(e){return e.weights.some(function(x){return x!=null})||e.reps.some(function(x){return x!=null})});''', '''    var logged=!!s&&s.exercises.some(hasData);''')
rep('''var e=findEx(t.dataset.u);if(!e||hasSets(e))return;
    var i=t.value.indexOf("|");''', '''var e=findEx(t.dataset.u);if(!e||hasData(e))return;
    delete e.warm;var i=t.value.indexOf("|");''')
rep('''  /* Edit on a card: sets, swap and remove, for this workout only */
''', '''  /* warm-up sets and the note */
  $("#list").addEventListener("input",function(ev){
    var t=ev.target,d=t.dataset;if(!d||!state.loaded)return;
    if(d.notein!=null){setNote(d.notein,t.value);notesPaint();return}
    if(!d.wk)return;
    var e=findEx(d.u),x=e&&e.warm&&e.warm[+d.s];if(!x)return;
    var v=num(t.value);if(d.wk==="w")x.w=v;else x.r=v==null?null:Math.round(v);
    touch(state.date);if(edU===e.uid){var bx=t.closest("article").querySelector(".exedit");if(bx)bx.outerHTML=editBox(e)}
  });
  $("#list").addEventListener("click",function(ev){
    var b=ev.target.closest("[data-act=wadd],[data-act=wdel]");if(!b||!state.loaded)return;
    var u=b.dataset.u,e=findEx(u);if(!e)return;
    if(b.dataset.act==="wadd"){if(!e.warm)e.warm=[];if(e.warm.length>=MAXWARM)return;e.warm.push({w:null,r:null})}
    else{if(!e.warm)return;e.warm.splice(+b.dataset.s,1);if(!e.warm.length)delete e.warm}
    renderLog();touch(state.date);
    var f=b.dataset.act==="wadd"?document.getElementById("ww-"+u+"-"+(e.warm.length-1)):$("#list").querySelector('[data-act=wadd][data-u="'+u+'"]');
    if(f)f.focus({preventScroll:true});
  });
  /* Edit on a card: sets, swap and remove, for this workout only */
''')

# ---- settings ----
rep('''$("#list").classList.toggle("noinfo",!state.info);''', '''$("#list").classList.toggle("nowarm",!state.warm);$("#list").classList.toggle("nonote",!state.note);$("#list").classList.toggle("noinfo",!state.info);''')
rep('''$("#setInfo").checked=state.info;$("#setInfo").disabled=!state.loaded;''', '''$("#setInfo").checked=state.info;$("#setInfo").disabled=!state.loaded;$("#setWarm").checked=state.warm;$("#setWarm").disabled=!state.loaded;$("#setNote").checked=state.note;$("#setNote").disabled=!state.loaded;''')
rep('''  $("#setInfo").addEventListener(''', '''  $("#setWarm").addEventListener("change",function(){if(!state.loaded)return;state.warm=this.checked;touch("prefs");applySettings()});
  $("#setNote").addEventListener("change",function(){if(!state.loaded)return;state.note=this.checked;touch("prefs");applySettings()});
  $("#setInfo").addEventListener(''')
rep('''data-da="Tryk på i for at se, hvordan øvelsen laves.">Tap i to see how the exercise is done.</p>
''', '''data-da="Tryk på i for at se, hvordan øvelsen laves.">Tap i to see how the exercise is done.</p>
      <label class="setrow"><span data-da="Opvarmningssæt">Warm-up sets</span><input type="checkbox" role="switch" id="setWarm"></label>
      <p class="note" style="margin:0" data-da="Indtast din opvarmning, og se den næste gang. Den tæller ikke med i sæt, rekorder eller fremskridt.">Enter your warm-up and see it next time. It never counts towards sets, records or progress.</p>
      <label class="setrow"><span data-da="Noter til øvelserne">Notes on exercises</span><input type="checkbox" role="switch" id="setNote"></label>
      <p class="note" style="margin:0" data-da="Tryk på Redigér på en øvelse for at skrive en note, f.eks. sædets højde. Slår du dem fra, bliver dine noter gemt.">Tap Edit on an exercise to write a note, such as the seat height. Turning them off keeps your notes.</p>
''')
rep('''#list.noinfo .ginfo{display:none}''', '''#list.noinfo .ginfo{display:none}
#list.nowarm .warm,#list.nonote .exnote,#list.nonote .ednote{display:none}
.exnote{margin:0;padding:8px 10px;border-left:3px solid var(--accent);background:var(--field);border-radius:0 6px 6px 0;font-size:15px;line-height:1.4;white-space:pre-line;overflow-wrap:anywhere}
.exnote[hidden]{display:none}
.warm{display:flex;flex-direction:column;gap:8px}
.wadd{align-self:flex-start;min-height:40px;padding:0 2px;border:0;background:none;color:var(--accent);font:600 14px var(--body);cursor:pointer}
.wx{min-height:44px;border:0;background:none;color:var(--muted);font-size:22px;cursor:pointer}
.dlw{color:var(--muted);font-size:13px}
.exedit textarea{width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--field);color:var(--ink);font:16px/1.4 var(--body);resize:vertical}''')
rep('''.grid.timeonly{''', '''.grid.wgrid{grid-template-columns:56px 1fr 90px 32px}
.grid.timeonly{''')
open(sys.argv[2], "w", encoding="utf-8").write(h)
print("ok", len(h.encode()) // 1024, "KB")
