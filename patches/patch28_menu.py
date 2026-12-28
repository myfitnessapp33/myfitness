# test area 1798327495-f6eb -> bottom bar / slide-out menu (27 Dec 2026)
s=open('/home/claude/n28/base.html',encoding='utf-8').read()
def R(a,b,n=1):
    global s;assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
# ---- CSS
R("/* Daily tracker on the front page */\n","""/* Getting around: a bar at the bottom (body[data-way="bar"]) or a menu icon with cards on the home screen ("cards"). One menu, #mnDlg, for both. */
.navbar{--nb:64px;position:fixed;z-index:40;left:0;right:0;bottom:0;background:var(--surface);border-top:1px solid var(--line);padding-bottom:var(--safe-area-inset-bottom,env(safe-area-inset-bottom,0px))}
.navbar[hidden]{display:none}
.navbar>div{display:flex;max-width:720px;margin:0 auto}
.navbar button{flex:1 1 0;min-width:0;height:64px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:0 2px;border:0;background:none;color:var(--muted);font:600 12.5px/1.2 var(--body);cursor:pointer}
.navbar button span{max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.navbar button[aria-current="page"]{color:var(--accent)}
.navbar button:focus-visible{outline-offset:-4px}
body.typing .navbar{display:none}   /* the keyboard is open */
body[data-way="bar"] .wrap{padding-bottom:calc(96px + var(--safe-area-inset-bottom,env(safe-area-inset-bottom,0px)))}
html:has(body[data-way="bar"]){scroll-padding-bottom:96px}
body[data-way="bar"] #mfUpdate{bottom:calc(76px + var(--safe-area-inset-bottom,env(safe-area-inset-bottom,0px)))!important}
.mnbtn{flex:none;width:48px;height:48px;display:grid;place-items:center;border:1px solid var(--line);border-radius:10px;background:var(--glass);color:var(--ink);cursor:pointer}
.mnbtn:hover{border-color:var(--accent)}
.mnbtn[hidden]{display:none}
.top{position:relative}
body[data-view="home"] #mnTop{position:absolute;left:0;top:0}
body:not([data-view="home"]) #mnTop{display:none}
.mnic{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;flex:none}
.mndlg{position:fixed;inset:auto;margin:0;padding:12px;border:0;background:var(--surface);color:var(--ink);max-width:none;max-height:none;overflow:auto;overscroll-behavior:contain;box-sizing:border-box}
.mndlg::backdrop{background:rgba(10,14,18,.55)}
.mndlg[data-as="side"]{left:0;top:0;bottom:0;height:100%;width:min(80vw,320px);padding-top:calc(12px + var(--safe-area-inset-top,env(safe-area-inset-top,0px)));animation:mnside .2s ease-out}
.mndlg[data-as="up"]{left:max(0px,calc(50vw - 360px));right:max(0px,calc(50vw - 360px));bottom:0;width:auto;max-height:85%;border-radius:18px 18px 0 0;padding-bottom:calc(16px + var(--safe-area-inset-bottom,env(safe-area-inset-bottom,0px)));animation:mnup .2s ease-out}
@keyframes mnside{from{transform:translateX(-100%)}}
@keyframes mnup{from{transform:translateY(100%)}}
.mnhead{display:flex;align-items:center;justify-content:space-between;padding:0 0 6px 12px}
.mnhead h2{margin:0;font:700 26px var(--display);letter-spacing:.04em;text-transform:uppercase}
.mnitem{display:flex;align-items:center;gap:14px;width:100%;min-height:52px;padding:0 12px;border:0;border-radius:10px;background:none;color:var(--ink);font:600 17px var(--body);text-align:left;cursor:pointer}
.mnitem:hover{background:var(--field)}
.mnitem[aria-current="page"]{color:var(--accent);background:var(--field)}
.mnitem.mnend{position:relative;margin-top:17px}
.mnitem.mnend::before{content:"";position:absolute;left:12px;right:12px;top:-9px;border-top:1px solid var(--line)}
.favrow{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 10px;padding:8px 0;border-top:1px solid var(--line);font-weight:500}
.seg3{display:flex;margin-left:auto;border:1px solid var(--line);border-radius:9px;overflow:hidden}
.seg3 button{min-height:44px;padding:0 11px;border:0;border-left:1px solid var(--line);background:var(--glass);color:var(--ink);font:500 14px var(--body);cursor:pointer}
.seg3 button:first-child{border-left:0}
.seg3 button[aria-pressed="true"]{background:var(--accent);color:var(--accent-ink);font-weight:600}
.seg3 button:focus-visible{outline-offset:-4px}
.seg3 button:disabled{opacity:.5}
#setSecMsg:not(:empty){padding-bottom:10px}
/* Daily tracker on the front page */
""")
R("/* Front page: one pill button per area. Each area opens with its own tabs and a Menu button back. */","/* Home screen: the Today card, and one pill button per favourite when the bar at the bottom is off. */")
# ---- HTML
R('''  <header class="top">
''','''  <header class="top">
    <button class="mnbtn" id="mnTop" type="button" aria-label="Menu" aria-haspopup="dialog" hidden></button>
''')
R('<nav class="home" id="home" aria-label="Menu">','<nav class="home" id="home" aria-label="Home screen">')
R('<button class="btn" id="homeBtn" type="button">&larr; Menu</button>','<button class="mnbtn" id="mnSec" type="button" aria-label="Menu" aria-haspopup="dialog" hidden></button>')
R('''  <dialog class="gdlg" id="gDlg"''','''  <nav class="navbar" id="navBar" aria-label="Menu" hidden><div></div></nav>
  <dialog class="mndlg" id="mnDlg" aria-labelledby="mnTitle">
    <div class="mnhead"><h2 id="mnTitle">Menu</h2><button class="btn" id="mnClose" type="button" aria-label="Close">&times;</button></div>
    <nav id="mnBody" aria-label="Menu"></nav>
  </dialog>
  <dialog class="gdlg" id="gDlg"''')
R('''data-da="Vis i menuen">Show in the menu</h2>
      <p class="note" style="margin:0" data-da="Slå det fra, du ikke bruger. Intet slettes: Slå det til igen, så er alt der stadig.">Turn off what you don't use. Nothing is deleted: turn it back on and everything is still there.</p>
      <div id="setSecs"></div>''','''data-da="Menu og favoritter">Menu and favourites</h2>
      <label class="setrow" style="border-top:0"><span data-da="Vis bjælken nederst">Show the bar at the bottom</span><input type="checkbox" role="switch" id="setBar"></label>
      <p class="note" style="margin:0" id="setSecNote"></p>
      <div id="setSecs"></div>
      <p class="note" style="margin:0;color:var(--bad)" id="setSecMsg" role="status"></p>''')
R("når du sætter flueben ved den på menuen. Slået fra","når du sætter flueben ved den på forsiden. Slået fra")
R("only counts once you tick it on the Menu. Off","only counts once you tick it on the home screen. Off")
# ---- state, saving, sync
R("off:[],info:true,tick:false,","off:[],fav:null,bar:barWas(),info:true,tick:false,")
R('  var state={date:','  /* the choice is also kept on the device, so the right one shows before the account has loaded */\n  function barWas(){try{return localStorage.getItem("mf-bar-v1")!=="0"}catch(e){return true}}\n  var state={date:')
R('OFFABLE=["run","food","day","week","prog","guide"],','OFFABLE=["run","food","day","week","prog","guide"],FAVABLE=["train"].concat(OFFABLE),FAV0=["train","food","day"],MAXFAV=3,')
R("JSON.stringify([state.place,state.gear,state.off,state.info,state.tick])","JSON.stringify([state.place,state.gear,state.off,state.fav,state.bar,state.info,state.tick])",2)
R("    state.tick=v.tick===true;","    state.fav=Array.isArray(v.fav)?FAVABLE.filter(function(k){return v.fav.indexOf(k)>=0}).slice(0,MAXFAV):null;   /* null = never chosen: FAV0 */\n    state.bar=v.bar!==false;   /* the bar at the bottom; false = menu icon and cards on the home screen */\n    state.tick=v.tick===true;")
R("off:state.off,info:state.info,tick:state.tick","off:state.off,fav:state.fav,bar:state.bar,info:state.info,tick:state.tick",2)
R("off:state.off.slice(),info:state.info","off:state.off.slice(),fav:state.fav&&state.fav.slice(),bar:state.bar,info:state.info")
R('var keep=state.info,kt=state.tick;setIn(r);','var keep=state.info,kt=state.tick,kf=state.fav,kb=state.bar;setIn(r);if(!Array.isArray(r.fav))state.fav=kf;if(typeof r.bar!=="boolean")state.bar=kb;')
# ---- getting around
R('    $(".tabs").hidden=SECS[sec].tabs.length<2;\n  }\n','''    $(".tabs").hidden=SECS[sec].tabs.length<2;renderNav();
  }
''')
R('$("#home").hidden=false;$("#secBar").hidden=true;$(".tabs").hidden=true;','$("#home").hidden=false;$("#secBar").hidden=true;$(".tabs").hidden=true;renderNav();')
R('  /* ---------- Settings (section "data"): where I train','''  /* ---------- the bar at the bottom, the menu, the cards on the home screen ----------
     Each part is a favourite (at most three), in the menu, or off. Favourites sit in the bar; without the bar they are cards on the home screen.
     Settings is always in the menu, Training is never off. */
  var NAVIC={home:'<path d="M4 11 12 4l8 7v9h-5v-6H9v6H4z"/>',train:'<path d="M3 9v6M6 7v10M18 7v10M21 9v6M6 12h12"/>',food:'<path d="M7 3v7a2 2 0 0 0 4 0V3M9 12v9M17 21v-7h-2V7c0-2 1-4 2-4z"/>',day:'<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M8 3v4M16 3v4M8 13l3 3 5-5"/>',menu:'<path d="M4 7h16M4 12h16M4 17h16"/>',run:'<circle cx="15" cy="4.5" r="1.7"/><path d="M5 10l4-3 4 1.5-3 5 4 2.5-1.5 5M10 13.5 8 17H4M13 8.5l2 3h4"/>',week:'<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 10v10M15 10v10"/>',prog:'<path d="M5 20v-9M12 20V5M19 20v-6"/>',guide:'<path d="M4 5h6a2 2 0 0 1 2 2v13a2 2 0 0 0-2-2H4zM20 5h-6a2 2 0 0 0-2 2v13a2 2 0 0 1 2-2h6z"/>',data:'<path d="M4 7h9M19 7h1M4 17h1M11 17h9"/><circle cx="16" cy="7" r="3"/><circle cx="8" cy="17" r="3"/>'};
  var NAVSHORT={home:Tr("Home","Forside"),train:Tr("Training","Træning"),food:Tr("Food","Mad"),day:Tr("Daily","Daglig"),run:Tr("Running","Løb"),week:Tr("Week","Uge"),prog:Tr("Progress","Fremskridt"),guide:"Guide",menu:"Menu"};
  function navIc(k){return '<svg class="mnic" viewBox="0 0 24 24" aria-hidden="true">'+NAVIC[k]+"</svg>"}
  function favs(){return (state.fav||FAV0).filter(function(k){return k==="train"||secOn(k)})}
  function favOf(k){return k!=="train"&&!secOn(k)?"off":favs().indexOf(k)>=0?"fav":"menu"}
  function renderNav(){
    var bar=state.bar,F=favs(),v=state.view||"home",inBar=v==="home"||F.indexOf(v)>=0;
    document.body.setAttribute("data-way",bar?"bar":"cards");
    var h=!bar?"":["home"].concat(F,["menu"]).map(function(k){return '<button type="button" data-nav="'+k+'"'+(k===v||k==="menu"&&!inBar?' aria-current="page"':"")+(k==="menu"?' aria-haspopup="dialog"':"")+(k==="day"?' aria-label="'+esc(SECS.day.name)+'"':"")+">"+navIc(k)+"<span>"+esc(NAVSHORT[k])+"</span></button>"}).join("");
    var box=$("#navBar").firstElementChild;if(box._h!==h){box._h=h;box.innerHTML=h}   /* only when something changed: keeps the focus */
    $("#navBar").hidden=!bar;$("#mnTop").hidden=$("#mnSec").hidden=bar;
    /* with the bar, the cards only show when the home screen would be empty */
    var show=!bar||$("#todayCard").hidden&&state.loaded;
    Object.keys(SECS).forEach(function(k){var b=$('#home [data-go="'+k+'"]');if(b)b.hidden=!show||F.indexOf(k)<0});
  }
  function navGo(k){if(k==="home")goHome();else if(k==="menu")menuOpen();else openSection(k)}
  var mnDlg=$("#mnDlg");
  function menuOpen(){
    var bar=state.bar,v=state.view||"home",L=(bar?[]:["home"]).concat(FAVABLE.filter(function(k){return favOf(k)==="menu"||!bar&&favOf(k)==="fav"}),["data"]);
    $("#mnBody").innerHTML=L.map(function(k){return '<button type="button" class="mnitem'+(k==="data"&&L.length>1?" mnend":"")+'" data-nav="'+k+'"'+(k===v?' aria-current="page"':"")+">"+navIc(k)+"<span>"+esc(k==="home"?NAVSHORT.home:SECS[k].name)+"</span></button>"}).join("");
    mnDlg.setAttribute("data-as",bar?"up":"side");
    if(mnDlg.open)return;if(mnDlg.showModal)mnDlg.showModal();else mnDlg.setAttribute("open","");
  }
  function menuClose(){if(mnDlg.close)mnDlg.close();else mnDlg.removeAttribute("open")}
  $("#mnTop").innerHTML=$("#mnSec").innerHTML=navIc("menu");
  $("#mnTop").addEventListener("click",menuOpen);$("#mnSec").addEventListener("click",menuOpen);$("#mnClose").addEventListener("click",menuClose);
  $("#navBar").addEventListener("click",function(ev){var b=ev.target.closest("[data-nav]");if(b)navGo(b.getAttribute("data-nav"))});
  mnDlg.addEventListener("click",function(ev){
    var b=ev.target.closest("[data-nav]");if(b){menuClose();navGo(b.getAttribute("data-nav"));return}
    if(ev.target===mnDlg){var r=mnDlg.getBoundingClientRect();if(ev.clientX<r.left||ev.clientX>r.right||ev.clientY<r.top||ev.clientY>r.bottom)menuClose()}   /* a tap beside it */
  });
  /* the bar gets out of the way while the keyboard is open */
  (function(){
    var vv=window.visualViewport,full={};
    function chk(){
      var w=window.innerWidth,h=Math.min(window.innerHeight,vv&&vv.scale<1.05?vv.height:window.innerHeight),a=document.activeElement;
      full[w]=Math.max(full[w]||0,h);
      var txt=a&&(a.tagName==="TEXTAREA"||a.tagName==="INPUT"&&!/^(checkbox|radio|button|file|range|color)$/.test(a.type));
      document.body.classList.toggle("typing",!!txt&&full[w]-h>140);
    }
    window.addEventListener("resize",chk);if(vv)vv.addEventListener("resize",chk);
    document.addEventListener("focusin",chk);document.addEventListener("focusout",function(){setTimeout(chk,60)});chk();
  })();
  renderNav();   /* right away, not first when the data has loaded */
  /* the phone's back button in the Android app (MainActivity): close what is open, then go home; false = leave the app */
  window.__mfBack=function(){
    var D=document.querySelectorAll("dialog[open]");
    if(D.length){D[D.length-1].close();return true}
    if(state.view&&state.view!=="home"){goHome();return true}
    return false;
  };

  /* ---------- Settings (section "data"): where I train''')
R('''    Object.keys(SECS).forEach(function(k){var b=$('#home [data-go="'+k+'"]');if(b)b.hidden=!secOn(k)});
    $("#wkIntro")''','''    if(state.loaded)try{localStorage.setItem("mf-bar-v1",state.bar?"1":"0")}catch(e){}
    renderNav();
    $("#wkIntro")''')
R('''    $("#setSecs").innerHTML=secRows("data-sets");
  }
  /* one switch per part of the menu; Training and Settings are always there */''','''    $("#setBar").checked=state.bar;$("#setBar").disabled=!state.loaded;
    $("#setSecNote").textContent=(state.bar?Tr("Your favourites, up to three, are in the bar. The rest is in the menu.","Dine favoritter, højst tre, er i bjælken. Resten er i menuen."):Tr("Your favourites, up to three, are on the home screen. Everything is in the menu.","Dine favoritter, højst tre, er på forsiden. Alt er i menuen."))+Tr(" Nothing is deleted when you turn something off."," Intet slettes, når du slår noget fra.");
    if($("#setSecMsg").parentNode===$("#setSecs"))$("#setSecs").after($("#setSecMsg"));
    $("#setSecs").innerHTML=FAVABLE.map(function(k){
      var now=favOf(k);
      return '<div class="favrow" role="group" aria-label="'+esc(SECS[k].name)+'"><span>'+esc(SECS[k].name)+'</span><span class="seg3">'+[["fav",Tr("Favourite","Favorit")],["menu","Menu"],["off",Tr("Off","Fra")]].slice(0,k==="train"?2:3).map(function(o){
        return '<button type="button" data-sets="'+k+'" data-v="'+o[0]+'" aria-pressed="'+(now===o[0])+'"'+d+">"+o[1]+"</button>"}).join("")+"</span></div>"}).join("");
  }
  /* the welcome box: one switch per part; Training and Settings are always there */''')
i=s.index('  $("#setSecs").addEventListener("change"');j=s.index('  });\n',i)+6
s=s[:i]+'''  $("#setBar").addEventListener("change",function(){if(!state.loaded)return;state.bar=this.checked;touch("prefs");applySettings()});
  $("#setSecs").addEventListener("click",function(ev){
    var b=ev.target.closest("[data-sets]");if(!b||!state.loaded)return;
    var k=b.dataset.sets,v=b.dataset.v,F=favs(),msg=$("#setSecMsg");msg.textContent="";
    if(favOf(k)===v)return;
    if(v==="fav"&&F.length>=MAXFAV){msg.textContent=Tr("You already have three favourites. Move one to Menu first.","Du har allerede tre favoritter. Flyt først en af dem til Menu.");b.closest(".favrow").after(msg);return}
    F=F.filter(function(x){return x!==k});if(v==="fav")F.push(k);
    state.fav=FAVABLE.filter(function(x){return F.indexOf(x)>=0});
    state.off=state.off.filter(function(x){return x!==k});if(v==="off")state.off.push(k);
    touch("prefs");settingsChanged();var f=$('[data-sets="'+k+'"][data-v="'+v+'"]');if(f)f.focus({preventScroll:true});
  });
'''+s[j:]
R('  $("#homeBtn").addEventListener("click",goHome);\n','')
R('c.hidden=h===bare&&!x.w&&!foods.length;','c.hidden=h===bare&&!x.w&&!foods.length;renderNav();')
R('    if(!state.loaded){c.hidden=true;return}','    if(!state.loaded){c.hidden=true;renderNav();return}')
R("(its own card on the Menu)","(its own part of the menu)")
R('ATT={','ATT={"Home screen":"Forside",')
R('What do you want in your menu? Training is always there. You can change the rest any time in Settings.','What do you want to use? Training is always there. You can change the rest any time in Settings.')
R('Hvad vil du have i din menu? Træning er der altid. Resten kan du altid ændre i Indstillinger.','Hvad vil du bruge? Træning er der altid. Resten kan du altid ændre i Indstillinger.')
open('/home/claude/n28/index.html','w',encoding='utf-8').write(s)
