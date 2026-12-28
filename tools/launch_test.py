"""Launch checks for the guide + the web app build. python3 launch_test.py app.html pwa_folder"""
import sys,re,json,threading,functools,http.server,socketserver
from playwright.sync_api import sync_playwright
app,root=sys.argv[1:3];n=t=0
def ck(name,c,i=''):
    global n,t;t+=1;n+=bool(c);print(('PASS ' if c else 'FAIL ')+name+('' if c else '  '+str(i)[:500]))
O='Chest Supported Row - High';N='Chest Supported High Row';ST={'v':1,'d':{}}
def seed():
    x=lambda nm,g,w:{"uid":nm[:3]+str(w),"name":nm,"group":g,"sets":3,"rep":"8-12","weights":[w]*3,"reps":[10]*3}
    p=lambda nm,g:{"uid":"e"+nm[:4],"name":nm,"group":g,"sets":3,"rep":"8-12"}
    return {"prefs":{"custom":[{"group":"Arms","name":"My Odd Curl"}],"hidden":[],"stepGoal":10000,"_t":1},
     "plans":{"items":[{"id":"p1","name":"Plan","days":[{"id":"d1","name":"Pull","exercises":[p(O,"Back"),p("Overhead Press","Shoulders"),p("My Odd Curl","Arms")]},{"id":"d2","name":"Legs","exercises":[p("Back Squat","Legs")]}]}],"_t":1},
     "s_2026-12-18":{"date":"2026-12-18","done":True,"exercises":[x(O,"Back",50)],"_t":1},"s_2026-12-20":{"date":"2026-12-20","done":True,"exercises":[x(O,"Back",55),x("My Odd Curl","Arms",12)],"_t":1}}
MOCK="""(()=>{const fz=o=>{if(o&&typeof o==='object'){Object.values(o).forEach(fz);Object.freeze(o)}return o};const sn=(i,d)=>({id:i,exists:d!=null,data:()=>fz(d)});
const all=async(f)=>{const r=await window.__all();return{v:r.v,docs:Object.keys(r.d).sort().filter(k=>!f||(r.d[k].date||'')>f).slice(0,1000).map(k=>sn(k,r.d[k]))}};
const li=(ld,cb)=>{let l=-1;(function p(){ld().then(s=>{if(s.v!==l){l=s.v;cb(s.one||s)}setTimeout(p,250)})})();return()=>{}};const lm=f=>({get:()=>all(f),onSnapshot:cb=>li(()=>all(f),cb)});
const db={collection:()=>({limit:()=>lm(),where:(a,b,v)=>({limit:()=>lm(v)}),doc:i=>({get:async()=>sn(i,(await window.__all()).d[i]),set:o=>window.__set(i,JSON.parse(JSON.stringify(o))),delete:()=>window.__del(i),onSnapshot:cb=>li(async()=>{const r=await window.__all();return{v:r.v,one:sn(i,r.d[i])}},cb)})})};
window.claude={use:k=>Promise.resolve(k==='user'?{id:async()=>'u'}:k==='db'?db:null)}})();"""
def st_set(s,i,d): ST['d'][i]=d;ST['v']+=1;return True
FB="""(()=>{const L=[],A={currentUser:null},S=()=>JSON.parse(localStorage.getItem('fs')||'{}'),W=o=>localStorage.setItem('fs',JSON.stringify(o)),cur=()=>JSON.parse(localStorage.getItem('fu')||'null'),sc=u=>{localStorage.setItem('fu',JSON.stringify(u));L.forEach(f=>f(u))},sn=(p,d)=>({id:p.split('/').pop(),ref:{_p:p},exists:()=>d!=null,data:()=>d}),ls=q=>{const s=S(),k=Object.keys(s).filter(x=>x.startsWith(q._p+'/')).sort();const d=k.slice(0,q._n||1e9).map(x=>sn(x,s[x]));return{docs:d,empty:!d.length,metadata:{fromCache:false}}};
window.__fb={initializeApp:()=>({}),getAuth:()=>A,onAuthStateChanged:(a,f)=>{L.push(f);setTimeout(()=>{a.currentUser=cur();f(cur())},50)},GoogleAuthProvider:function(){this.setCustomParameters=()=>{}},signInWithPopup:async()=>{const u={uid:'uA',email:'a@example.com'};A.currentUser=u;sc(u);return{user:u}},signInWithRedirect:async()=>{},getRedirectResult:async()=>null,signOut:async()=>{A.currentUser=null;sc(null)},deleteUser:async()=>{},reauthenticateWithPopup:async()=>{},initializeFirestore:()=>({}),persistentLocalCache:()=>({}),persistentMultipleTabManager:()=>({}),collection:(f,...a)=>({_p:a.join('/')}),doc:(c,i)=>({_p:c._p+'/'+i}),query:(c,l)=>({_p:c._p,_n:l&&l._n}),limit:n=>({_n:n}),getDocFromServer:async r=>sn(r._p,S()[r._p]),getDocsFromServer:async q=>ls(q),setDoc:async(r,d)=>{const s=S();s[r._p]=d;W(s)},deleteDoc:async r=>{const s=S();delete s[r._p];W(s)},onSnapshot:(q,f)=>{let l;const p=()=>{const r=ls(q),k=JSON.stringify(r.docs.map(d=>[d.id,d.data()]));if(k!==l){l=k;f(r)}};p();const h=setInterval(p,250);return()=>clearInterval(h)},terminate:async()=>{},clearIndexedDbPersistence:async()=>{},writeBatch:()=>({delete(){},commit:async()=>{}})}})();"""
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=socketserver.ThreadingTCPServer(('127.0.0.1',0),functools.partial(H,directory=root));threading.Thread(target=sv.serve_forever,daemon=True).start();URL='http://127.0.0.1:%d/'%sv.server_address[1]
TI="document.getElementById('gdTitle').textContent"
SW=re.search(r'VERSION = "([^"]+)"',open(root+'/sw.js',encoding='utf-8').read())[1]   # the cache name
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--disable-background-networking'])
    def dev(lang):
        c=b.new_context(viewport={'width':412,'height':1200});c.expose_binding('__all',lambda s:json.loads(json.dumps(ST)));c.expose_binding('__set',st_set);c.expose_binding('__del',lambda s,i:ST['d'].pop(i,None) and True)
        c.add_init_script("try{localStorage.setItem('liftlog-lang-v1','%s')}catch(e){}"%lang+MOCK);g=c.new_page();e=[];g.on('pageerror',lambda x:e.append(str(x)));g.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and e.append(m.text));g.goto('file://'+app);g.wait_for_selector('#home',state='visible');g.wait_for_timeout(900);return g,e
    def go(g,s,tab=None):
        g.dispatch_event('#navBar [data-nav="home"]','click');g.wait_for_timeout(150)
        g.dispatch_event('[data-go="%s"]'%s,'click');g.wait_for_timeout(250)
        if tab:g.click('#'+tab);g.wait_for_timeout(300)
    for lang in('en','da'):
        ST['d']=seed();ST['v']+=1;g,e=dev(lang);g2,e2=dev(lang)
        go(g,'prog');o=g.eval_on_selector_all('#progSel option','x=>x.map(y=>y.value)');ck(lang+' history is under the new name, old one gone',N in o and O not in o,o)
        g.select_option('#progSel',N);g.wait_for_timeout(300);x=g.inner_text('#paneProg');ck(lang+' both old workouts are in its history (50 and 55 kg)','50' in x and '55' in x)
        ck(lang+' own exercise untouched','My Odd Curl' in o)
        go(g,'train','tabPlan');x=g.inner_text('#planList');ck(lang+' saved plan shows the new name',N in x and O not in x)
        ck(lang+' i buttons only where there is a guide',g.eval_on_selector_all('#planList [data-act="pinfo"]','x=>x.length')==2)
        g.click('#planList [data-act="pinfo"]');g.wait_for_timeout(250);ck(lang+' i opens the animated card',g.evaluate(TI)==N and len(g.inner_html('#gaView'))>5000);g.keyboard.press('Escape')
        g.click('#planTrains');g.wait_for_timeout(300);ck(lang+' plan view: two whole-body maps, no animation, no errors',g.eval_on_selector_all('#gdBody .gmaps figure','x=>x.length')==2 and not g.query_selector('#gaView'));g.click('#gdBody [data-pd="1"]');g.wait_for_timeout(200);ck(lang+' plan view day chips still work',('Sets on this day' if lang=='en' else 'Sæt på denne dag') in g.inner_text('#gdBody'));g.keyboard.press('Escape')
        g.click('#pickPlan details.custom summary');g.fill('#ppCName',O.lower());g.select_option('#ppCGroup','Back');g.click('#ppCBtn');g.wait_for_timeout(900);ck(lang+' typing the old name picks the new one',g.input_value('#ppSel')=='Back|'+N and not any('Supported' in c['name'] for c in ST['d']['prefs']['custom']),g.input_value('#ppSel'))
        go(g,'day');g.fill('#tdSteps','7000');g.dispatch_event('#tdSteps','input');g.evaluate('document.activeElement.blur()');go(g2,'day');ok=0
        for _ in range(25):
            g2.wait_for_timeout(300)
            if g2.input_value('#tdSteps')=='7000':ok=1;break
        ck(lang+' an edit reaches the other device',ok);go(g,'guide')
        IM="[...document.querySelectorAll('#gdBody .gmaps svg > image')].map(i=>i.getAttribute('href').slice(4,-5))"
        for ex,w in(('Hammer Curl',['arm-front']),('Triceps Pushdown',['arm-back']),('Front Raise',['arm-side','arm-front']),('Back Squat',['front','back'])):
            g.click('.gbtn[data-gx="%s"]'%ex);g.wait_for_timeout(120);ck(lang+' body map for '+ex,g.evaluate(IM)==w,g.evaluate(IM));g.keyboard.press('Escape')
        g.click('.gbtn[data-gx="Barbell Bench Press"]');g.click('#gdBody .glink');g.wait_for_timeout(300);ck(lang+' variation link opens the next card with its own animation',g.evaluate(TI)=='Incline Barbell Bench Press' and g.get_attribute('#gaView','aria-label').startswith('Incline'))
        g.mouse.click(4,4);g.wait_for_timeout(150);ck(lang+' tap outside closes',not g.evaluate("document.getElementById('gDlg').open"));ck(lang+' no errors on either device',not e and not e2,(e,e2));g.context.close();g2.context.close()
    # the web app build
    c=b.new_context(viewport={'width':412,'height':1000},service_workers='allow');c.route('**/fb.js',lambda r:r.fulfill(status=200,content_type='text/javascript',body=FB));g=c.new_page();e=[];g.on('pageerror',lambda x:e.append(str(x)));g.on('console',lambda m:m.type=='error' and 'accounts.google' not in m.text and e.append(m.text))
    g.goto(URL);g.wait_for_selector('#mfGate',state='visible');g.click('#mfSignIn');g.wait_for_selector('#home',state='visible');g.wait_for_timeout(1000);ck('web app: signs in and opens',g.is_hidden('#mfGate'));ck('web app: a new account gets the welcome question',g.evaluate("document.getElementById('lvDlg').open"));g.click('#lvClose');g.wait_for_timeout(300)
    go(g,'day');g.fill('#tdSteps','6100');g.dispatch_event('#tdSteps','input');g.evaluate('document.activeElement.blur()');g.wait_for_timeout(1800);ck('web app: saves','6100' in g.evaluate("localStorage.getItem('fs')||''"))
    go(g,'guide');g.click('.gbtn[data-gx="%s"]'%N);g.wait_for_timeout(500);a=g.inner_html('#gaView');g.wait_for_timeout(900);ck('web app: the animation runs under the security rules',len(a)>5000 and g.inner_html('#gaView')!=a);g.keyboard.press('Escape')
    ck('web app: one new cache, ten drawings kept',True if g.evaluate("caches.keys().then(async k=>k.includes('%s')&&(await (await caches.open('%s')).keys()).filter(r=>r.url.includes('/art/')).length===10)"%(SW,SW)) else False)
    ck('web app: no console or CSP errors',not e,e);g.reload();g.wait_for_timeout(1000);c.set_offline(True);g.reload();g.wait_for_timeout(1500)
    ck('web app: opens offline',g.evaluate("!!navigator.serviceWorker.controller&&!!document.querySelector('[data-go=\"guide\"]')&&!!window.GA"));b.close()
print('%d/%d passed'%(n,t));sys.exit(n!=t)
