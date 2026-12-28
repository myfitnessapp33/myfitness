import sys,threading,functools,http.server,socketserver,shutil,os,json,subprocess
sys.path.insert(0,'/home/claude/kit28/tools')
from mfkit import *
W='/home/claude/upg';subprocess.run(['cp','-r','/home/claude/vlive/.',W]) if os.makedirs(W,exist_ok=True) is None else 0
FAKE=open('/home/claude/kit28/mock/fakefb.js',encoding='utf-8').read();open(W+'/fb.js','w').write(FAKE)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def end_headers(s):s.send_header('Cache-Control','no-cache');super().end_headers()
h=socketserver.ThreadingTCPServer(("127.0.0.1",0),functools.partial(Q,directory=W));threading.Thread(target=h.serve_forever,daemon=True).start()
FS={};ok=lambda n,c,d='':print(('PASS ' if c else 'FAIL ')+n,'' if c else d)
with sync_playwright() as pw:
    b=launch(pw);c=b.new_context(viewport={'width':412,'height':915})
    c.expose_binding("__fs_get",lambda s,p:FS.get(p));c.expose_binding("__fs_set",lambda s,p,d:FS.__setitem__(p,d) or True);c.expose_binding("__fs_del",lambda s,p:FS.pop(p,None) is not None or True);c.expose_binding("__fs_list",lambda s,pre:{k:v for k,v in FS.items() if k.startswith(pre+"/") and "/" not in k[len(pre)+1:]})
    p=c.new_page();e=[];p.on('pageerror',lambda x:e.append(str(x)));p.goto('http://127.0.0.1:%d/'%h.server_address[1]);p.wait_for_selector('#mfSignIn',state='visible');p.click('#mfSignIn');p.wait_for_timeout(2500)
    ok('old version runs, welcome box',p.evaluate("document.getElementById('lvDlg').open"));p.click('[data-lv="run"]');p.click('#lvGo');p.wait_for_timeout(1500)
    p.click('[data-go="data"]');p.click('[data-sets="guide"]');p.wait_for_timeout(1500);p.click('#homeBtn')
    k=[x for x in FS if x.endswith('/prefs')][0];ok('old settings saved',json.loads(FS[k]['j'])['off']==['run','guide'],FS[k])
    p.wait_for_function if 0 else p.wait_for_timeout(3000);p.reload();p.wait_for_timeout(3000);ok('works from the stored copy',p.evaluate("!!navigator.serviceWorker.controller"))
    subprocess.run(['cp','-r','/home/claude/vnav/.',W]);open(W+'/fb.js','w').write(FAKE)
    p.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())");p.wait_for_selector('#mfUpdate',timeout=30000);ok('update bar appears',True)
    p.click('#mfUpdate button');p.wait_for_timeout(5000);bar=p.eval_on_selector_all('#navBar [data-nav]','e=>e.map(x=>x.dataset.nav)')
    ok('new version with the bar',bar==['home','train','food','day','menu'],bar);p.click('#navBar [data-nav=menu]');m=p.eval_on_selector_all('#mnBody [data-nav]','e=>e.map(x=>x.dataset.nav)');ok('what was off stays off',m==['week','prog','data'],m);p.click('#mnBody [data-nav=data]')
    ok('version number',p.text_content('#mfVer')=='My Fitness v. 2026-12-27-3 (web)',p.text_content('#mfVer'));ok('not asked again',not p.evaluate("document.getElementById('lvDlg').open"))
    p.evaluate("()=>{const d=document.createElement('div');d.id='mfUpdate';d.style.cssText='position:fixed;left:12px;right:12px;bottom:12px;height:50px';document.body.append(d)}");r=p.evaluate("[document.querySelector('#mfUpdate').getBoundingClientRect().bottom,document.querySelector('#navBar').getBoundingClientRect().top]");ok('the next update bar sits above the bar',r[0]<=r[1],r)
    c.set_offline(True);p.reload();p.wait_for_timeout(4000);ok('opens offline with the bar',p.evaluate("document.querySelectorAll('#navBar [data-nav]').length")==5);ok('no errors',not e,e);b.close()
