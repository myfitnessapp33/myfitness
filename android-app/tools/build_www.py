"""Make www/ (the files inside the Android app) from the web app in the folder above.
   python3 tools/build_www.py   (run in android-app/; "npm run www" bundles dist/ first)
   Same app as the web version, with three differences: native.js instead of the service worker (pwa.js),
   the Android bundle of fb.js, and the rest timer added to the Workout tab."""
import gzip, os, shutil
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ROOT=os.path.dirname(HERE);W=os.path.join(HERE,"www")
shutil.rmtree(W,ignore_errors=True);os.makedirs(W)
for f in ("adapter.js","label-ocr.js","fonts.css","bg.webp"): shutil.copy(os.path.join(ROOT,f),W)
for d in ("art","fonts","icons","ocr"): shutil.copytree(os.path.join(ROOT,d),os.path.join(W,d),ignore=shutil.ignore_patterns("reader"))   # ocr/reader (25 MB) is the web app's label reader
# Android's build tool unpacks .gz files and drops the ending, so Scan label got a 404. They go in unpacked instead.
for n in ("eng","dan"):
    g=os.path.join(W,"ocr",n+".traineddata.gz")
    with gzip.open(g,"rb") as i, open(g[:-3],"wb") as o: shutil.copyfileobj(i,o)
    os.remove(g)
l=os.path.join(W,"label-ocr.js"); t=open(l,encoding="utf-8").read(); assert t.count("gzip: true")==1
open(l,"w",encoding="utf-8").write(t.replace("gzip: true","gzip: false"))
for f in ("fb.js","native.js"): shutil.copy(os.path.join(HERE,"dist",f),W)
s=open(os.path.join(ROOT,"index.html"),encoding="utf-8").read()
def once(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a)); s=s.replace(a,b)
once('<link rel="manifest" href="manifest.webmanifest">\n','')
once('<script src="pwa.js"></script>\n','')
once('<script src="adapter.js"></script>\n','<script src="native.js"></script>\n<script src="adapter.js"></script>\n')
# ---- 2. rest timer ----
once('    <div id="list"></div>\n','    <div class="panel restbox" id="restBox"></div>\n    <div id="list"></div>\n')
once('.nudge{margin:0;','''.restbox{padding:12px 16px;gap:10px}.restbox.on,.restbox.over{position:sticky;top:8px;z-index:6;background:var(--surface)}
.restbox.over{border-color:var(--good,#2e9e5b);border-width:2px}
.restrow{display:flex;gap:8px;align-items:center}.restrow .btn{white-space:nowrap}.restrow select{flex:1;min-width:0;min-height:44px}
.restclock{flex:1;font:700 34px/1 var(--display);letter-spacing:.03em}.restauto{display:flex;gap:10px;align-items:center;font-size:14px;min-height:32px}.restauto input{width:20px;height:20px;margin:0}
.restfull{position:fixed;inset:0;width:100%;height:100%;max-width:none;max-height:none;margin:0;padding:24px;border:0;z-index:9999;background:#17713f;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;font:500 20px/1.3 var(--body);text-align:center;cursor:pointer}
.restfull b{font:700 clamp(72px,24vw,130px)/.95 var(--display);letter-spacing:.02em;text-transform:uppercase}
.nudge{margin:0;''')
once('''  function addToSession(group,name){''','''  /* ---------- rest timer (Workout tab) ----------
     Counts to a fixed end time, so a slow page never makes a rest longer. Vibrates only. A browser won't vibrate for a page that
     is hidden or behind a dark screen: the screen is kept on during a rest where that is allowed, and the phone app's
     "rest" service (adapter.js + sw.js) can send a notification instead. Settings stay on this device. */
  var RESTKEY="liftlog-rest-v1",RESTLENS=[30,45,60,90,120,150,180,240,300],rest={len:90,auto:false,full:true,end:0,over:false},restTick=null,restLock=null,restSvc=null,restBig=0;
  try{var rs0=JSON.parse(localStorage.getItem(RESTKEY)||"null");if(rs0){if(RESTLENS.indexOf(rs0.len)>=0)rest.len=rs0.len;rest.auto=rs0.auto===true;rest.full=rs0.full!==false}}catch(e){}
  function restSave(){try{localStorage.setItem(RESTKEY,JSON.stringify({len:rest.len,auto:rest.auto,full:rest.full}))}catch(e){}}
  function restFmt(s){return Math.floor(s/60)+":"+("0"+s%60).slice(-2)}
  function restAwake(on){
    try{
      if(on){if(!restSvc&&navigator.wakeLock&&!restLock)navigator.wakeLock.request("screen").then(function(l){if(rest.end)restLock=l;else l.release()}).catch(function(){})}
      else if(restLock){restLock.release();restLock=null}
    }catch(e){}
  }
  function renderRest(){
    var box=$("#restBox"),run=!!rest.end;
    /* the running box is lower than the idle one: the gap is kept, so the sets below never jump under a finger */
    if(!restBig&&!box.classList.contains("on")&&!box.classList.contains("over"))restBig=box.offsetHeight;
    box.style.marginBottom="";
    box.classList.toggle("on",run);box.classList.toggle("over",rest.over);
    box.innerHTML=run||rest.over
      ?'<div class="restrow"><span class="restclock" id="restClock" role="timer">'+(run?restFmt(Math.max(0,Math.ceil((rest.end-Date.now())/1000))):Tr("Next set!","Næste sæt!"))+'</span>'+
        (run?'<button class="btn" id="restMore" type="button">+30 s</button>':'')+'<button class="btn" id="restStop" type="button">'+(run?"Stop":"OK")+'</button></div>'
      :'<div class="restrow"><label for="restLen" class="sr">'+Tr("Rest length","Pausens længde")+'</label><select id="restLen">'+RESTLENS.map(function(n){return '<option value="'+n+'"'+(n===rest.len?" selected":"")+'>'+Tr("Rest ","Pause ")+restFmt(n)+'</option>'}).join("")+'</select>'+
        '<button class="btn primary" id="restGo" type="button">'+Tr("Start rest","Start pause")+'</button></div>'+
        '<label class="restauto"><input type="checkbox" id="restAuto"'+(rest.auto?" checked":"")+'>'+Tr("Start by itself when I enter reps","Start automatisk, når jeg indtaster reps")+'</label>'+
        '<label class="restauto"><input type="checkbox" id="restFullOn"'+(rest.full?" checked":"")+'>'+Tr("Fill the screen when the rest is over","Fyld skærmen, når pausen er slut")+'</label>'+
        '<p class="note">'+(restSvc?Tr("Vibrates when the rest is over, also with the screen off.","Vibrerer, når pausen er slut, også med slukket skærm."):Tr("Vibrates when the rest is over. Keep the app open with the screen on.","Vibrerer, når pausen er slut. Hold appen åben med skærmen tændt."))+'</p>';
    if((run||rest.over)&&restBig)box.style.marginBottom=Math.max(0,restBig-box.offsetHeight)+"px";else restBig=0;
  }
  function restStart(sec){
    rest.end=Date.now()+sec*1000;rest.over=false;
    clearInterval(restTick);restTick=setInterval(restCheck,250);
    restAwake(true);restUnfill();if(restSvc)restSvc.start(rest.end,rest.full);renderRest();
  }
  /* "Next set!" over the whole page, above open windows too (popover). Only when the rest ends while the app is on the screen. */
  function restUnfill(){var f=$("#restFull");if(f)f.remove()}
  function restFill(){
    restUnfill();var f=document.createElement("button"),t=Date.now();f.type="button";f.id="restFull";f.className="restfull";
    f.innerHTML="<b>"+Tr("Next set!","Næste sæt!")+"</b><span>"+Tr("Tap anywhere to go on","Tryk hvor som helst for at fortsætte")+"</span>";
    f.addEventListener("click",function(){if(Date.now()-t>600)restClear()});   /* a tap meant for the page below doesn't close it */
    document.body.appendChild(f);
    if(f.showPopover)try{f.popover="manual";f.showPopover()}catch(e){}
  }
  function restClear(){restUnfill();rest.end=0;rest.over=false;clearInterval(restTick);restAwake(false);if(restSvc)restSvc.stop();renderRest()}
  function restCheck(){
    if(!rest.end)return;
    var left=rest.end-Date.now();
    if(left>0){$("#restClock").textContent=restFmt(Math.ceil(left/1000));return}
    if(document.hidden)return;   /* shown as over when the page is back on the screen */
    rest.end=0;rest.over=true;clearInterval(restTick);restAwake(false);renderRest();if(rest.full&&left>-3000)restFill();
    if(left>-5000&&!restSvc)try{if(navigator.vibrate)navigator.vibrate([500,150,500,150,500])}catch(e){}
  }
  document.addEventListener("visibilitychange",function(){if(!document.hidden&&rest.end){restLock=null;restAwake(true);restCheck()}});
  $("#restBox").addEventListener("click",function(ev){
    var id=ev.target.id;
    if(id==="restGo")restStart(rest.len);
    else if(id==="restStop")restClear();
    else if(id==="restMore"){rest.end+=30000;if(restSvc)restSvc.start(rest.end,rest.full);restCheck()}
  });
  $("#restBox").addEventListener("change",function(ev){
    if(ev.target.id==="restLen")rest.len=+ev.target.value;else if(ev.target.id==="restAuto")rest.auto=ev.target.checked;else if(ev.target.id==="restFullOn")rest.full=ev.target.checked;
    restSave();
  });
  $("#list").addEventListener("change",function(ev){var t=ev.target;if(rest.auto&&t.dataset&&t.dataset.k==="r"&&t.value!==""&&state.date===ymd(new Date()))restStart(rest.len)});
  renderRest();
  function addToSession(group,name){''')
once('''  if(!use){startLocal()}
''','''  if(use)use("rest").then(function(r){restSvc=r||null;if(!rest.end&&!rest.over){$("#restBox").innerHTML="";renderRest()}}).catch(function(){});
  if(!use){startLocal()}
''')
once('Tr("Pick a photo of the label, with the nutrition table filling the frame.","Vælg et foto af etiketten, hvor næringstabellen fylder billedet.")',
     'Tr("Take a photo of the label, with the nutrition table filling the frame.","Tag et foto af etiketten, hvor næringstabellen fylder billedet.")')
# Scan label: Google's reader likes more detail than the 1600 pixels the other versions send
once('var m=1600,w=img.naturalWidth','var m=2400,w=img.naturalWidth')
# the version number at the bottom of Settings: the same as in Android's own app info (build.gradle)
once('<script src="adapter.js"></script>','<script>window.__mfVersion="0.1.%s"</script>\n<script src="adapter.js"></script>'%(os.environ.get("GITHUB_RUN_NUMBER") or "0"))
open(os.path.join(W,"index.html"),"w",encoding="utf-8").write(s)
print("www ready")
