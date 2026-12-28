"""Ready-made program checks: python3 programs_test.py index.html [shots_dir]   (art/ and bg.webp next to index.html)
Self-contained: in-page stand-in for window.claude whose data survives a reload (localStorage)."""
import sys,os,re,json
from playwright.sync_api import sync_playwright
html=os.path.abspath(sys.argv[1]);shots=sys.argv[2] if len(sys.argv)>2 else None
if shots: os.makedirs(shots,exist_ok=True)
import threading,functools,http.server
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(html)));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/%s'%(srv.server_port,os.path.basename(html))   # not file://, whose localStorage sometimes comes back empty after a reload
src=open(html,encoding='utf-8').read()
MOCK="""(()=>{const K='mockdb',D=JSON.parse(localStorage.getItem(K)||'{}');window.__D=D;const keep=()=>localStorage.setItem(K,JSON.stringify(D));const snap=(id)=>({id,exists:id in D,data:()=>D[id]});const all=()=>({docs:Object.keys(D).sort().map(snap)});
const lim={get:async()=>all(),onSnapshot:(cb)=>{setTimeout(()=>cb(all()),50);return()=>{}}};
const db={collection:()=>({limit:()=>lim,where:()=>({limit:()=>lim}),doc:id=>({get:async()=>snap(id),set:async o=>{D[id]=JSON.parse(JSON.stringify(o));keep()},delete:async()=>{delete D[id];keep()},onSnapshot:cb=>{setTimeout(()=>cb(snap(id)),50);return()=>{}}})})};
window.claude={use:k=>Promise.resolve(k==='user'?{id:async()=>'u_t'}:k==='db'?db:null)}})();"""
ok=tot=0
def ck(n,c,i=''):
    global ok,tot;tot+=1;ok+=bool(c);print(('PASS ' if c else 'FAIL ')+n+('' if c else '  '+str(i)[:700]))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--disable-background-networking'])
    # --- the data itself
    pg=b.new_page();block=src[src.index('  var PGPAIR='):src.index('  /* where the user trains')];lib=src[src.index('var LIB={'):];lib=lib[:lib.index('};')+2]
    P,L,EQ=pg.evaluate("()=>{%s\n%s\nreturn[PROGS,LIB,PGEQ]}"%(lib,block));names={n for g in L.values() for n in g};bad=[]
    ck('four programs',[x['id'] for x in P]==['beginner','upperlower','parenthome','parentgym'])
    for x in P:
        for d in x.get('d',[])+x.get('hd',[]):
            seen=[]
            if len(d[0][0])>30 or len(d[0][1])>30:bad.append(d[0])
            for n,s,r,sw,*sr in d[1]:
                hold=lambda q:q in('Plank','Side Plank','Weighted Plank')
                okr=lambda q,v:v in(('10-20','20-30','30-45','45-60','60-90') if hold(q) else('4-6','6-8','8-10','10-12','12-15'))
                seen+=[n]+([sw] if sw else [])
                if n not in names or (sw and sw not in names) or not 1<=s<=6 or not okr(n,r) or(sw and not okr(sw,(sr or[r])[0])):bad.append((n,s,r,sw))
            if len(seen)!=len(set(seen)):bad.append((x['id'],d[0][0],sorted(q for q in seen if seen.count(q)>1)))
        print('  ',x['id'],[sum(e[1] for e in d[1]) for d in x.get('d',[])],'sets per day at the gym,',[sum(e[1] for e in d[1]) for d in x.get('hd',[])],'at home')
    ck('every exercise and swap is in the app, valid sets and reps, none twice in a day',not bad,bad);pg.close()
    need={q for x in P for d in x.get('hd',[]) for e in d[1] for q in(e[0],e[3]) if q};ck('every home exercise says what it needs',need<=set(EQ),need-set(EQ))
    gymonly=('Barbell','Cable','Machine','Press Machine','Leg Press','Leg Curl','Leg Extension','Lat Pulldown','Hip Thrust','Bench Press','Pushdown');ck('nothing at home needs a gym',not[q for q in need if any(z in q for z in gymonly)],need)
    def dev(lang,seed=None,**kw):
        seed=seed or {"prefs":{"custom":[],"hidden":[],"_t":1}}   # an empty account would get the welcome question
        c=b.new_context(viewport={'width':kw.pop('w',412),'height':915},**kw)
        c.add_init_script("try{localStorage.setItem('liftlog-lang-v1','%s');%s}catch(e){}"%(lang,"if(!localStorage.getItem('mockdb'))localStorage.setItem('mockdb',%s)"%json.dumps(json.dumps(seed)) if seed else '')+MOCK)
        g=c.new_page();e=[];g.on('pageerror',lambda x:e.append(str(x)));go(g);return g,e
    def go(g):
        g.goto(URL);g.wait_for_selector('#home',state='visible');g.wait_for_timeout(900)
    def train(g,tab):
        g.dispatch_event('[data-go="train"]','click');g.wait_for_timeout(200);g.click(tab);g.wait_for_timeout(200)
    plans=lambda g:g.evaluate("()=>(__D.plans||{items:[]}).items")
    OV="()=>{const d=document.getElementById('pgDlg');return d.scrollWidth-d.clientWidth}"
    for lang in('en','da'):
        i=0 if lang=='en' else 1;g,e=dev(lang);train(g,'#tabSaved')
        ck(lang+': button on both tabs',g.inner_text('#pgOpen2')==('Choose a program','Vælg et program')[i]);
        g.click('#tabPlan');g.click('#pgOpen1');ck(lang+': asks where you train first',g.locator('.pgcard[data-pg]').count()==0 and ('Where do you train?','Hvor træner du?')[i].lower() in g.inner_text('#pgBody').lower())
        if shots:g.screenshot(path=f'{shots}/{lang}-ask.png')
        g.click('[data-pgw="home"]');ck(lang+': home shows three programs',g.eval_on_selector_all('.pgcard[data-pg]','e=>e.map(x=>x.dataset.pg)')==['beginner','upperlower','parenthome'])
        for x in P:
            if 'hd' not in x:continue
            g.click('[data-pg="%s"]'%x['id']);t=g.inner_text('#pgBody');ck(f'{lang}: {x["id"]} at home: exercises, equipment, fits',all(n[0] in t for d in x['hd'] for n in d[1]) and x['heq'][i] in t and ('resistance band','træningselastik')[i] in g.locator('li',has_text='Band Pulldown').first.inner_text() and 'Lat Pulldown' not in t and 'undefined' not in t and g.evaluate(OV)<=0,t[:300])
            if shots:
                h=g.evaluate("()=>document.getElementById('pgDlg').scrollHeight");g.set_viewport_size({'width':412,'height':h+60});g.locator('#pgDlg').screenshot(path=f'{shots}/{lang}-home-{x["id"]}.png');g.set_viewport_size({'width':412,'height':915})
            g.click('[data-pgback]')
        g.click('[data-pg="beginner"]');g.click('[data-pgw="gym"]');ck(lang+': switching to the gym inside a program',g.locator('[data-pgx="Lat Pulldown"]').count()==1 and g.locator('[data-pgx="Band Pulldown"]').count()==0);g.click('[data-pgback]')
        ck(lang+': gym shows three programs',g.eval_on_selector_all('.pgcard[data-pg]','e=>e.map(x=>x.dataset.pg)')==['beginner','upperlower','parentgym']);ck(lang+': list fits',g.evaluate(OV)<=0)
        if shots:g.screenshot(path=f'{shots}/{lang}-list.png')
        other='da' if i==0 else 'en'
        for x in P:
            if 'd' not in x:continue
            g.click('[data-pg="%s"]'%x['id']);t=g.inner_text('#pgBody')
            ck(f'{lang}: {x["id"]} shows right language, all exercises, fits',x['txt'][i] in t and x['txt'][1-i] not in t and all(n[0] in t for d in x['d'] for n in d[1]) and g.evaluate(OV)<=0 and 'undefined' not in t and (('care' in x)==(x.get('care',['~','~'])[i] in t)),t[:300])
            if shots:
                h=g.evaluate("()=>document.getElementById('pgDlg').scrollHeight");g.set_viewport_size({'width':412,'height':h+60});g.locator('#pgDlg').screenshot(path=f'{shots}/{lang}-{x["id"]}.png');g.set_viewport_size({'width':412,'height':915})
            g.click('[data-pgback]')
        g.click('[data-pg="beginner"]');g.click('[data-pgx="Leg Press"] >> nth=0');g.wait_for_timeout(300)
        ck(lang+': the exercise card opens on top',g.inner_text('#gdTitle').lower()=='leg press' and len(g.inner_html('#gaView'))>5000);g.click('#gdClose')
        ck(lang+': back in the program after closing it',g.evaluate("()=>document.getElementById('pgDlg').open&&!document.getElementById('gDlg').open"))
        g.click('[data-pgs="1-1"]');ck(lang+': swap shows the other exercise',g.locator('[data-pgx="Dumbbell Pullover"]').count()==1 and 'Lat Pulldown' in g.inner_text('[data-pgs="1-1"]'))
        g.click('[data-pgs="0-0"]');g.click('[data-pgs="0-0"]');ck(lang+': swapping twice goes back',g.locator('[data-pgx="Leg Press"]').count()==2)
        g.click('#pgStart');g.click('#pgEdit');g.wait_for_timeout(2500);pl=plans(g);nm=P[0]['name'][i]
        ck(lang+': saved as one plan with 3 days',len(pl)==1 and pl[0]['name']==nm and [d['name'] for d in pl[0]['days']]==[d[0][i] for d in P[0]['d']],pl)
        ex=pl[0]['days'][1]['exercises'];ck(lang+': the swap is saved, filed under Back',ex[1]['name']=='Dumbbell Pullover' and ex[1]['group']=='Back' and ex[1]['sets']==3 and ex[1]['rep']=='10-12',ex[1])
        ck(lang+': dialog closed, plan open for editing, message shown',not g.evaluate("()=>document.getElementById('pgDlg').open") and g.input_value('#planName')==nm and nm in g.inner_text('#planMsg'),g.inner_text('#planMsg'))
        if shots:g.screenshot(path=f'{shots}/{lang}-started.png')
        g.click('#pgOpen1');g.click('[data-pg="beginner"]');ck(lang+': swaps start fresh',g.locator('[data-pgx="Dumbbell Pullover"]').count()==0);g.click('#pgStart');g.click('#pgEdit');g.wait_for_timeout(2500);pl=plans(g)
        ids=[y for q in pl for y in [q['id']]+[z for d in q['days'] for z in [d['id']]+[k['uid'] for k in d['exercises']]]]
        ck(lang+': a second copy gets its own name and ids',[q['name'] for q in pl]==[nm,nm+' (2)'] and len(ids)==len(set(ids)))
        g.fill('#planName','Mine');g.keyboard.press('Tab');g.wait_for_timeout(2500);ck(lang+': renaming one leaves the other',sorted(q['name'] for q in plans(g))==sorted([nm,'Mine']),[q['name'] for q in plans(g)])
        g.click('#pgOpen1');g.click('[data-pgw="home"]');g.click('[data-pg="beginner"]');g.click('[data-pgs="1-1"]');g.click('#pgStart');g.click('#pgEdit');g.wait_for_timeout(2500);q=plans(g)[-1];z=q['days'][1]['exercises'][1]
        ck(lang+': home version saved under its own name, swap with its own reps',q['name']==nm+(' (home)',' (hjemme)')[i] and (z['name'],z['rep'],z['group'])==('One-Arm Dumbbell Row','10-12','Back') and q['days'][0]['exercises'][4]['rep']=='20-30',q)
        go(g);train(g,'#tabPlan');g.click('#pgOpen1');ck(lang+': remembers where you train',g.locator('.pgcard[data-pg]').count()==3 and g.get_attribute('[data-pgw="home"]','aria-pressed')=='true');g.click('#pgClose');g.click('#tabSaved');t=g.inner_text('#savedList');ck(lang+': still there after a reload','mine' in t.lower() and nm.lower() in t.lower(),t[:300]);ck(lang+': no page errors',not e,e[:3])
        # train from it
        g.click('#tabLog');g.wait_for_timeout(300);sel=g.evaluate("()=>[...document.querySelectorAll('#paneLog select')].map(s=>[s.id,[...s.options].map(o=>o.value+'|'+o.textContent)])");
        if lang=='en':print('   Workout tab selects:',json.dumps(sel,ensure_ascii=False)[:600])
        over=g.evaluate('document.documentElement.scrollWidth-innerWidth');ck(lang+': page fits',over<=0,over)
    for w in(320,1280):
        g,e=dev('da',w=w);train(g,'#tabPlan');g.click('#pgOpen1');g.click('[data-pgw="home"]');o=g.evaluate(OV)
        for x in P:
            if 'hd' not in x:continue
            g.click('[data-pg="%s"]'%x['id']);o=max(o,g.evaluate(OV));g.click('[data-pgback]')
        ck(f'fits at {w} px',o<=0 and g.evaluate('document.documentElement.scrollWidth-innerWidth')<=0,o)
    # from a program or a plan straight to logging
    sess=lambda g:[v for k,v in sorted(g.evaluate("()=>Object.entries(__D)")) if k.startswith('s_')]
    for lang in('en','da'):
        i=0 if lang=='en' else 1;g,e=dev(lang);train(g,'#tabPlan');ck(lang+': no plan yet: Train this day is not usable',not g.is_visible('#trainDay') or g.is_disabled('#trainDay'))
        g.click('#pgOpen1');g.click('[data-pgw="home"]');g.click('[data-pg="beginner"]');g.click('#pgStart');g.wait_for_timeout(300);t=g.inner_text('#pgBody');ck(lang+': after starting: train now or edit',('Train now: Full Body A','Træn nu: Helkrop A')[i] in t and ('Edit the plan','Redigér planen')[i] in t and g.evaluate(OV)<=0,t)
        if shots:g.screenshot(path=f'{shots}/{lang}-saved.png')
        g.click('#pgTrain');g.wait_for_timeout(300);ck(lang+': Train now opens the Workout tab with fields',g.get_attribute('#tabLog','aria-selected')=='true' and g.locator('#list article.ex').count()==5 and g.locator('#list [data-k=r]').count()==13 and not g.evaluate("()=>document.getElementById('pgDlg').open") and P[0]['hd'][0][0][i] in g.inner_text('#loadMsg'),g.inner_text('#loadMsg'))
        if shots:g.screenshot(path=f'{shots}/{lang}-train.png')
        g.locator('#list [data-k=r]').nth(0).fill('11');g.click('#tabPlan');g.wait_for_timeout(200)
        if shots:g.locator('#daysPanel').screenshot(path=f'{shots}/{lang}-days.png')
        g.click('#trainDay');g.wait_for_timeout(200);ck(lang+': the same day again keeps what was logged',g.locator('#list [data-k=r]').nth(0).input_value()=='11')
        g.click('#tabPlan');g.click('#daysPanel button:has-text("%s")'%P[0]['hd'][1][0][i]);g.click('#trainDay');ck(lang+': another day asks first and changes nothing',g.get_attribute('#tabPlan','aria-selected')=='true' and g.is_visible('#trainMsg'))
        g.wait_for_timeout(2200);ck(lang+': the logged set is still saved',sess(g)[-1]['exercises'][0]['reps'][0]==11,sess(g)[-1:])
        g.click('#trainDay');g.wait_for_timeout(2500);ck(lang+': the second tap replaces it',sess(g)[-1]['exercises'][0]['name']=='Reverse Lunge' and g.input_value('#planSel')=='1' and g.get_attribute('#tabLog','aria-selected')=='true',sess(g)[-1:])
        g.locator('#list [data-k=r]').nth(0).fill('9');g.click('#tabPlan');g.click('#pgOpen1');g.click('[data-pg="beginner"]');g.click('#pgStart');g.click('#pgTrain');ck(lang+': Train now asks too',g.evaluate("()=>document.getElementById('pgDlg').open") and len(g.inner_text('#pgMsg'))>20);g.click('#pgTrain');g.wait_for_timeout(300);ck(lang+': and then opens the new plan',g.input_value('#srcSel')==plans(g)[-1]['id'] if len(plans(g))>1 else g.locator('#list article.ex').count()==5)
        g.click('#prevDay');g.click('#tabPlan');g.click('#trainDay');g.wait_for_timeout(200);ck(lang+': always opens today',g.input_value('#dateInput')==g.evaluate("()=>{const d=new Date(),p=n=>(n<10?'0':'')+n;return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())}"));ck(lang+': no errors when training',not e,e)
    full={"plans":{"items":[{"id":"p%d"%k,"name":"Plan %d"%k,"days":[{"id":"d%d"%k,"name":"A","exercises":[]}]} for k in range(30)],"_t":1}}
    g,e=dev('en',full);train(g,'#tabPlan');g.click('#pgOpen1');g.click('[data-pgw="gym"]');g.click('[data-pg="parentgym"]');g.click('#pgStart');g.wait_for_timeout(1500);ck('30 plans already: says so and saves nothing','30' in g.inner_text('#pgMsg') and len(plans(g))==30,g.inner_text('#pgMsg'))
    own={"plans":{"items":[{"id":"p1","name":"My own","days":[{"id":"d1","name":"A","exercises":[{"uid":"e1","name":"Back Squat","group":"Legs","sets":3,"rep":"6-8"}]}]}],"_t":1}}
    g,e=dev('en',own);train(g,'#tabPlan');g.click('#pgOpen1');g.click('[data-pgw="gym"]');g.click('[data-pg="upperlower"]');g.click('#pgStart');g.click('#pgEdit');g.wait_for_timeout(2500);pl=plans(g);ck('an existing plan is untouched',pl[0]==own['plans']['items'][0] and len(pl)==2,pl[0])
    g,e=dev('en',color_scheme='dark');train(g,'#tabPlan');g.click('#pgOpen1');g.click('[data-pgw="home"]')
    if shots:g.screenshot(path=shots+'/dark-list.png');g.click('[data-pg="parenthome"]');g.screenshot(path=shots+'/dark-detail.png')
    b.close()
print('%d/%d passed'%(ok,tot));sys.exit(ok!=tot)
