"""Settings (where I train, equipment, hidden sections, language): python3 settings_test.py index.html [shots_dir]
Needs programs_test.py in the same folder (its stand-in for window.claude). Two pages share one account and get each other's changes live."""
import sys,os,re,json,datetime,threading,functools,http.server
def on(g,k):return k=="data" or k=="train" or g.evaluate("k=>document.querySelector('[data-sets=\"'+k+'\"][data-v=\"off\"]').getAttribute('aria-pressed')==='false'",k)
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__));html=os.path.abspath(sys.argv[1]);shots=sys.argv[2] if len(sys.argv)>2 else None
if shots: os.makedirs(shots,exist_ok=True)
MOCK=re.search(r'MOCK="""(.*?)"""',open(H+'/programs_test.py',encoding='utf-8').read(),re.S)[1]
a="onSnapshot:(cb)=>{setTimeout(()=>cb(all()),50);return()=>{}}}";assert MOCK.count(a)==1
MOCK=MOCK.replace(a,"onSnapshot:(cb)=>{setTimeout(()=>cb(all()),50);addEventListener('storage',e=>{if(e.key!==K||!e.newValue)return;const n=JSON.parse(e.newValue);Object.keys(D).forEach(k=>delete D[k]);Object.assign(D,n);cb(all())});return()=>{}}}")
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(html)));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/%s'%(srv.server_port,os.path.basename(html))
ok=tot=0
def ck(n,c,i=''):
    global ok,tot;tot+=1;ok+=bool(c);print(('PASS ' if c else 'FAIL ')+n+('' if c else '  '+str(i)[:600]))
T=datetime.date.today();mon=(T-datetime.timedelta(days=T.weekday())).isoformat();wd=T.weekday()
days=[{"w":None,"f":[]} for _ in range(7)]
def seed(run=False,food=True):
    d=[dict(x) for x in days];d[wd]={"w":{"r":1} if run else {"p":"p1","d":0,"n":"Mine"},"f":[{"t":"f","id":"f1"}] if food else []}
    return {"plans":{"items":[{"id":"p1","name":"Mine","days":[{"id":"d1","name":"A","exercises":[{"uid":"e1","name":"Lat Pulldown","group":"Back","sets":3,"rep":"8-10"}]}]}],"_t":1},
    "prefs":{"custom":[{"name":"My Cable Thing","group":"Back"}],"hidden":["Core|Crunch"],"stepGoal":9000,"_t":1},
    "foodlib":{"favs":[{"id":"f1","name":"Skyr","kcal":100,"p":10,"c":5,"f":1}],"meals":[],"_t":1},"weekplan":{"weeks":{mon:{"days":d}},"_t":1}}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--disable-background-networking'])
    def ctx(lang,sd,**kw):
        c=b.new_context(viewport={'width':kw.pop('w',412),'height':915},**kw)
        c.add_init_script("try{if(!localStorage.getItem('liftlog-lang-v1'))localStorage.setItem('liftlog-lang-v1','%s');if(!localStorage.getItem('mockdb'))localStorage.setItem('mockdb',%s)}catch(e){}"%(lang,json.dumps(json.dumps(sd)))+MOCK);return c
    def page(c):
        g=c.new_page();g.errs=[];g.on('pageerror',lambda x:g.errs.append(str(x)));load(g);return g
    def load(g):
        g.goto(URL);g.wait_for_selector('#home',state='visible');g.wait_for_timeout(900)
    def home(g):
        g.dispatch_event('#navBar [data-nav="home"]','click');g.wait_for_timeout(150)
    def go(g,s):home(g);g.dispatch_event('[data-go="%s"]'%s,'click');g.wait_for_timeout(200)
    opts=lambda g,q:g.eval_on_selector_all(q+' option','e=>e.map(x=>x.textContent)')
    prefs=lambda g:g.evaluate('()=>__D.prefs')
    foodlog=lambda g:g.evaluate("()=>Object.entries(__D).filter(x=>x[0].startsWith('food_')).flatMap(x=>x[1].items||[]).length")
    for lang in('en','da'):
        en=lang=='en';c=ctx(lang,seed());g=page(c);h=page(c)
        ck(lang+': menu says Settings, flags are gone from the top',g.text_content('[data-go="data"]').lower()==('settings' if en else 'indstillinger') and g.locator('header .flag').count()==0)
        ck(lang+': planned food was added once',foodlog(g)==1,foodlog(g))
        go(g,'train');g.click('#tabPlan');full=opts(g,'#ppSel');ck(lang+': both places: whole list, no note','Leg Press' in full and 'Band Pulldown' in full and not g.is_visible('#ppFit'))
        go(g,'data');t=g.inner_text('#paneData');ck(lang+': page has all four parts',all(x.lower() in t.lower() for x in(['Where I train','Menu and favourites','Language','Export my data'] if en else['Her træner jeg','Menu og favoritter','Sprog','Eksportér mine data'])),t[:900])
        if shots:g.screenshot(path=f'{shots}/{lang}-both.png',full_page=True)
        g.click('[data-setp="home"]');g.wait_for_timeout(1500);ck(lang+': home is saved with dumbbells and band',prefs(g)['place']=='home' and prefs(g)['gear']==['d','e'] and prefs(g)['custom'][0]['name']=='My Cable Thing' and prefs(g)['hidden']==['Core|Crunch'] and prefs(g)['stepGoal']==9000,prefs(g))
        if shots:g.screenshot(path=f'{shots}/{lang}-home.png',full_page=True)
        ck(lang+': the other device follows',h.evaluate("()=>document.querySelector('[data-setp=\"home\"]').getAttribute('aria-pressed')")=='true')
        go(h,'train');h.click('#tabPlan');o=opts(h,'#ppSel');ck(lang+': and its list only shows home exercises','Band Pulldown' in o and 'Plank' in o and 'Goblet Squat' in o and not set(o)&{'Leg Press','Lat Pulldown','Back Squat','Pull-up','Dumbbell Bench Press','Crunch'},o)
        ck(lang+': own exercise stays in the list','My Cable Thing' in o)
        ck(lang+': the plan keeps Lat Pulldown','Lat Pulldown' in h.inner_text('#planList'))
        if shots:h.locator('#pickPlan').screenshot(path=f'{shots}/{lang}-picker.png')
        h.click('#ppFit [data-fit]');o2=opts(h,'#ppSel');ck(lang+': Show all shows all',set(o2)==set(full));h.click('#ppFit [data-fit]');ck(lang+': and back',opts(h,'#ppSel')==o)
        h.click('#pickPlan details.custom summary');h.fill('#ppCName','leg press');h.click('#ppCBtn');h.wait_for_timeout(200);ck(lang+': typing the name of a filtered exercise finds it',h.input_value('#ppSel')=='Legs|Leg Press',h.input_value('#ppSel'))
        h.click('#pgOpen1');ck(lang+': programs open on home',h.get_attribute('[data-pgw="home"]','aria-pressed')=='true');h.click('[data-pgw="gym"]');h.click('#pgClose');h.wait_for_timeout(900);ck(lang+': looking at gym programs leaves the setting alone',prefs(h)['place']=='home');h.click('#pgOpen1');ck(lang+': and home is back next time',h.get_attribute('[data-pgw="home"]','aria-pressed')=='true');h.click('#pgClose')
        go(h,'guide');n=h.locator('.gbtn').count();t=h.inner_text('#gList').lower();ck(lang+': the guide follows',0<n<107 and 'leg press' not in t and h.is_visible('#gFit'),n)
        g.click('[data-setg="p"]');g.wait_for_timeout(1200);ck(lang+': adding a pull-up bar adds Pull-up',h.locator('.gbtn[data-gx="Pull-up"]').count()==1 and prefs(g)['gear']==['d','e','p'] or set(prefs(g)['gear'])=={'d','e','p'},prefs(g)['gear'])
        for x in('d','e','p'):g.click('[data-setg="%s"]'%x)
        go(g,'train');g.click('#tabPlan');g.click('#ppSel');o=opts(g,'#ppSel');ck(lang+': no equipment: only bodyweight and own','Push-up' in o and 'Goblet Squat' not in o and 'My Cable Thing' in o,o)
        go(g,'data');g.click('[data-setp="gym"]');g.wait_for_timeout(300);go(g,'train');g.click('#tabPlan');o=opts(g,'#ppSel');ck(lang+': gym leaves out three home exercises',set(full)-set(o)=={'Band Row','Band Pulldown','Dumbbell Floor Press'},set(full)-set(o))
        # hiding
        go(g,'data')
        for k in('run','food'):g.click('[data-sets="%s"][data-v="off"]'%k)
        g.wait_for_timeout(1500)
        if shots:g.screenshot(path=f'{shots}/{lang}-off.png',full_page=True)
        home(g);ck(lang+': hidden cards are gone, the rest stay',not on(g,"run") and not on(g,"food") and all(on(g,k) for k in('train','day','week','guide','data')))
        home(h);ck(lang+': on the other device too',not on(h,"food"))
        t=g.inner_text('#todayCard');ck(lang+': the Today card drops food, keeps the workout','Mine' in t and 'Skyr' not in t and 'kcal' not in t,t)
        if shots:g.screenshot(path=f'{shots}/{lang}-menu.png')
        go(g,'week');t=g.inner_text('#weekBody');ck(lang+': the week has no food and no run',('Food choices' if en else 'Madvalg').lower() not in t.lower() and g.locator('#weekBody option[value="run"]').count()==0 and 'food' not in g.inner_text('#wkIntro'),t[:300])
        go(g,'day');t=g.inner_text('#tdFood').lower();ck(lang+': Daily Tracker keeps water and steps, drops calories',('water' if en else 'vand') in t and ('calories' if en else 'kalorier') not in t and 'protein' not in t,t)
        load(g);ck(lang+': still hidden after a reload, food log untouched',not on(g,"food") and foodlog(g)==1)
        go(g,'data');g.click('[data-sets="food"][data-v="menu"]');g.click('[data-sets="run"][data-v="menu"]');g.wait_for_timeout(1500);home(g);ck(lang+': back on: everything returns, nothing added twice',on(g,"food") and 'Skyr' in g.inner_text('#todayCard') and foodlog(g)==1,foodlog(g))
        for s in('train','run','food','day','week','guide','data'):go(g,s)
        ck(lang+': settings fit the phone',g.evaluate('document.documentElement.scrollWidth-innerWidth')<=0)
        g.click('.flag[data-lang="%s"]'%('da' if en else 'en'));g.wait_for_timeout(2500);ck(lang+': the flag switches language from Settings',g.evaluate('document.documentElement.lang')==('da' if en else 'en') and prefs(g)['place']=='gym')
        ck(lang+': no page errors',not g.errs+h.errs,g.errs+h.errs)
    # hidden before the food was added; hidden week; a planned run
    sd=seed();sd['prefs']['off']=['food'];g=page(ctx('en',sd));ck('food hidden: the plan logs nothing',foodlog(g)==0);go(g,'data');g.click('[data-sets="food"][data-v="menu"]');g.wait_for_timeout(1500);ck('turned on: today\'s plan is logged',foodlog(g)==1,foodlog(g))
    sd=seed(run=True,food=False);sd['prefs']['off']=['run'];g=page(ctx('en',sd));t=g.inner_text('#todayCard');ck('planned run with Running hidden: no run button',g.locator('#tcRun').count()==0,t);go(g,'week');ck('the planned run itself is kept',g.locator('#weekBody option[value="run"][selected]').count()==1)
    sd=seed();sd['prefs']['off']=['week','food','run','day'];g=page(ctx('en',sd));ck('everything hidden: only Training, guide and Settings, no empty card',[x for x in g.eval_on_selector_all('#home .pill','e=>e.filter(x=>x.offsetParent).map(x=>x.dataset.go)')]==['train'] and not g.is_visible('#todayCard'));
    if shots:g.screenshot(path=shots+'/minimal.png')
    sd=seed();sd['prefs']['off']='x';sd['prefs']['place']='moon';sd['prefs']['gear']=['d','zz'];g=page(ctx('en',sd));ck('odd saved values are ignored',on(g,"food") and not g.errs)
    # backup
    g=page(ctx('en',seed()));go(g,'data');g.fill('#impText',json.dumps({"app":"My Fitness","sessions":{},"custom":[],"hidden":[],"stepGoal":8000,"plans":[]}));g.wait_for_timeout(400);g.click('[data-setp="home"]');
    if g.is_visible('#impGo'):g.click('#impGo');g.wait_for_timeout(1500)
    ck('an old backup without settings leaves them alone',prefs(g)['place']=='home' and prefs(g)['stepGoal']==8000,prefs(g))
    g.fill('#impText',json.dumps({"app":"My Fitness","sessions":{},"custom":[],"hidden":[],"stepGoal":8000,"plans":[],"place":"gym","gear":["d"],"off":["run"]}));g.wait_for_timeout(400);g.click('#impGo');g.wait_for_timeout(1500);home(g);ck('a new backup brings them',prefs(g)['place']=='gym' and prefs(g)['off']==['run'] and not on(g,"run"),prefs(g));ck('no page errors',not g.errs,g.errs)
    for w in(320,1280):
        g=page(ctx('da',seed(),w=w));go(g,'data');g.click('[data-setp="home"]');ck(f'fits at {w} px',g.evaluate('document.documentElement.scrollWidth-innerWidth')<=0)
    g=page(ctx('en',seed(),color_scheme='dark'));go(g,'data');g.click('[data-setp="home"]')
    if shots:g.screenshot(path=shots+'/dark.png',full_page=True)
    b.close()
print('%d/%d passed'%(ok,tot));sys.exit(ok!=tot)
