"""The Android build's web part (www/) with stand-ins for Firebase and the Android plugins.
   python3 tools/www_test.py path/to/test-kit   (needs the project's test kit)"""
import sys,os,json,threading,functools,http.server,socketserver
KIT=os.path.abspath(sys.argv[1]);sys.path.insert(0,KIT+"/tools")
from mfkit import *
ROOT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"www")
FAKE=open(KIT+"/mock/fakefb.js",encoding="utf-8").read()+"""
window.__fb.initializeAuth=window.__fb.getAuth;window.__fb.GoogleAuthProvider.credential=function(t){return {t:t}};
window.__fb.signInWithPopup=function(){throw new Error('popup used in the Android app')};window.__fb.getRedirectResult=function(){throw new Error('redirect used')};
window.__fb.signInWithCredential=function(a,c){window.__cred=c.t;var u={uid:'uA',email:'a@example.com'};a.currentUser=u;localStorage.setItem('fake-fb-user',JSON.stringify(u));setTimeout(function(){location.reload()},50);return Promise.resolve({user:u})};"""
NATIVE="""window.__calls=[];window.__mfNative={signIn:function(){window.__calls.push('signIn');return window.__cancel?Promise.reject(new Error('The user canceled the sign-in flow.')):Promise.resolve('tok1')},
signOut:function(){return Promise.resolve()},readText:function(){return Promise.resolve(window.__lines)},rest:{start:function(e,f){window.__calls.push(['start',e-Date.now(),f])},stop:function(){window.__calls.push('stop')}},saveFile:function(n,t){window.__saved=[n,t];return Promise.resolve(true)}};
navigator.vibrate=function(){window.__calls.push('vibrate');return true};"""
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
h=socketserver.ThreadingTCPServer(("127.0.0.1",0),functools.partial(Q,directory=ROOT));threading.Thread(target=h.serve_forever,daemon=True).start()
URL="http://127.0.0.1:%d/"%h.server_address[1];FS={};res=[]
def ck(n,ok,d=""):res.append(bool(ok));print(("PASS " if ok else "FAIL ")+n+("" if ok else " - %s"%(d,)))
with sync_playwright() as pw:
    br=launch(pw)
    # the real native.js loads without errors under the page's security rules
    c=br.new_context();p=c.new_page();e=[];p.on("pageerror",lambda x:e.append(str(x)));p.on("console",lambda m:m.type=="error" and "accounts.google" not in m.text and e.append(m.text))
    p.goto(URL);p.wait_for_timeout(2500);ck("the real bundles load, bridge is there",p.evaluate("!!(window.__mfNative&&window.__mfNative.rest.start&&window.__fb.signInWithCredential)") and p.is_visible("#mfSignIn"),e);ck("no errors with the real bundles",not e,e);c.close()
    for lang in("en","da"):
        FS.clear();c=br.new_context(viewport={"width":412,"height":915},service_workers="block");L=c.expose_binding
        L("__fs_get",lambda s,k:FS.get(k));L("__fs_set",lambda s,k,d:FS.__setitem__(k,d) or True);L("__fs_del",lambda s,k:FS.pop(k,None) is not None or True)
        L("__fs_list",lambda s,pre:{k:v for k,v in FS.items() if k.startswith(pre+"/")})
        c.add_init_script("try{localStorage.setItem('liftlog-lang-v1','%s')}catch(e){}"%lang)
        c.route("**/fb.js",lambda r:r.fulfill(content_type="text/javascript",body=FAKE));c.route("**/native.js",lambda r:r.fulfill(content_type="text/javascript",body=NATIVE))
        p=c.new_page();e=[];p.on("pageerror",lambda x:e.append(str(x)));p.on("console",lambda m:m.type=="error" and "accounts.google" not in m.text and e.append(m.text));p.goto(URL)
        p.wait_for_selector("#mfSignIn",state="visible");p.evaluate("window.__cancel=1");p.click("#mfSignIn");p.wait_for_timeout(400)
        ck(lang+" cancelled sign-in: back to the button, no error text",p.is_enabled("#mfSignIn") and p.is_hidden("#mfGateMsg"))
        p.evaluate("window.__cancel=0");p.click("#mfSignIn");p.wait_for_timeout(1000);wait_ready(p)
        if p.evaluate("document.getElementById('lvDlg').open"):p.click("#lvClose");p.wait_for_timeout(300)   # a new account gets the welcome question
        ck(lang+" signs in with Android's Google account picker",p.is_hidden("#mfGate"))
        open_tab(p,"log");note=p.inner_text("#restBox");ck(lang+" timer says it works with the screen off",("screen off" in note) or ("slukket" in note),note)
        p.select_option("#restLen","30");p.click("#restGo");p.wait_for_timeout(300);k=p.evaluate("__calls").copy();ck(lang+" Start plans the buzz for 30 s",k[-1][0]=="start" and 29000<k[-1][1]<=30000,k)
        p.click("#restMore");k=p.evaluate("__calls");ck(lang+" +30 s moves it",58000<k[-1][1]<=60000,k)
        p.click("#restStop");ck(lang+" Stop cancels it",p.evaluate("__calls").copy()[-1]=="stop")
        ck(lang+" fits the screen",overflow(p)==0)
        # warm-up sets don't start the rest timer, real sets do
        p.check("#restAuto");p.wait_for_timeout(50)
        p.locator("#pickLog .btn.primary, #plAdd").first.click();p.wait_for_timeout(400);n0=len(p.evaluate("__calls"))
        p.click("#list .wadd");p.fill('#list [data-wk="r"]',"8");p.locator('#list [data-wk="r"]').blur();p.wait_for_timeout(300);ck(lang+" a warm-up set doesn't start the rest timer",len(p.evaluate("__calls"))==n0,p.evaluate("__calls"))
        r=p.locator('#list [data-k="r"]').first;r.fill("8");r.blur();p.wait_for_timeout(300);ck(lang+" a real set does",len(p.evaluate("__calls"))==n0+1,p.evaluate("__calls"));p.click("#restStop");p.uncheck("#restAuto")
        open_tab(p,"today");p.fill("#tdSteps","7000");p.dispatch_event("#tdSteps","input");p.evaluate("document.activeElement.blur()");p.wait_for_timeout(1500);ck(lang+" saves to the account",any("day_" in x for x in FS))
        # Scan label: what Google's reader gave for two test photos (a crinkled packet, a number wiped out by light)
        LAB=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"label_lines.json"),encoding="utf-8"));IMG=os.path.join(ROOT,"icons",[f for f in os.listdir(ROOT+"/icons") if f.endswith(".png")][0])
        for which,want in (("ok",["489","6.3","65","22"]),("burnt",["370","10","","12"])):
            p.evaluate("x=>{window.__lines=x}",LAB[which]);p.evaluate("['libKcal','libP','libC','libF'].forEach(i=>document.getElementById(i).value='')");p.set_input_files("#scanFile",IMG);p.wait_for_timeout(500);p.wait_for_selector("#scanBtn:not([disabled])",state="attached",timeout=60000)   # the second reader takes a few seconds
            got=[p.input_value(i).replace(",",".") for i in("#libKcal","#libP","#libC","#libF")];txt=p.evaluate("document.getElementById('scanBox').parentElement.textContent")
            ck(lang+" Scan label "+which+": the numbers",got==want,got);ck(lang+" Scan label "+which+": shine warning only when something is missing",(("tilt the packet" in txt) or ("vip pakken" in txt))==(which=="burnt"),txt[-400:])
        open_tab(p,"data");p.evaluate("document.querySelector('[data-mfpriv]').click()");p.wait_for_timeout(200);pt=p.inner_text("#mfPrivacy");ck(lang+" version number in Settings",p.inner_text("#mfVer")=="My Fitness v. 0.1.77 (Android)",p.inner_text("#mfVer"));ck(lang+" privacy text names Google's reader",("text reader" in pt) or ("tekstlæser" in pt),pt[:200]);p.evaluate("document.getElementById('mfPrivacy').close()")
        p.click("#exportBtn");p.wait_for_timeout(700);sv=p.evaluate("window.__saved");ck(lang+" Export hands Android the backup file",sv and sv[0].endswith(".json") and json.loads(sv[1])["app"]=="My Fitness",sv and sv[0])
        ck(lang+" no errors",not e,e);c.close()
    # the timer ends while the app is open: one buzz (Android's), not two
    c=br.new_context(viewport={"width":412,"height":915},service_workers="block");c.route("**/fb.js",lambda r:r.fulfill(content_type="text/javascript",body="window.claude={use:function(k){return Promise.resolve(k==='rest'?window.__mfNative.rest:null)}}"));c.route("**/native.js",lambda r:r.fulfill(content_type="text/javascript",body=NATIVE))
    p=c.new_page();p.clock.install();p.goto(URL);p.clock.run_for(3000);p.dispatch_event('[data-go="train"]','click');p.clock.run_for(400);p.click("#tabLog");p.clock.run_for(400);p.select_option("#restLen","30");p.click("#restGo");p.clock.run_for(30200)
    ck("timer over with the app open: shown, page itself doesn't vibrate too","vibrate" not in p.evaluate("__calls") and "restbox over" in p.get_attribute("#restBox","class"),p.evaluate("__calls"))
    ck("Next set! fills the screen",p.evaluate("(()=>{const f=document.getElementById('restFull');if(!f)return 0;const r=f.getBoundingClientRect();return r.width===innerWidth&&r.height===innerHeight&&document.elementFromPoint(200,20)===f&&f.scrollWidth<=f.clientWidth})()"));p.screenshot(path="/tmp/restfull.png")
    p.mouse.click(200,300);ck("a tap in the first moment doesn't close it",p.locator("#restFull").count()==1);p.clock.run_for(1000);p.mouse.click(200,300);ck("a tap closes it, stops the buzz and the box is ready again",p.locator("#restFull").count()==0 and p.evaluate("__calls").copy()[-1]=="stop" and p.is_visible("#restGo"))
    p.locator("#restBox").screenshot(path="/tmp/restbox.png")
    p.uncheck("#restFullOn");p.click("#restGo");p.clock.run_for(31000);ck("turned off: only the box, and Android is told",p.locator("#restFull").count()==0 and "restbox over" in p.get_attribute("#restBox","class") and [x for x in p.evaluate("__calls") if x[0]=="start"][-1][2] is False,p.evaluate("__calls"))
    p.click("#restStop");p.reload();p.clock.run_for(3000);p.dispatch_event('[data-go="train"]','click');p.clock.run_for(400);p.click("#tabLog");p.clock.run_for(400);ck("the choice is remembered",not p.is_checked("#restFullOn"));c.close();br.close()
print("%d/%d passed"%(sum(res),len(res)));sys.exit(0 if all(res) else 1)
