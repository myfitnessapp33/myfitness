"""Exercises held for time (Plank, Side Plank, Weighted Plank): python3 timed_test.py index.html [shots_dir]
Needs programs_test.py in the same folder (its stand-in for window.claude). Data survives a reload."""
import sys,os,re,json,datetime
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__));html=os.path.abspath(sys.argv[1]);shots=sys.argv[2] if len(sys.argv)>2 else None
if shots: os.makedirs(shots,exist_ok=True)
MOCK=re.search(r'MOCK="""(.*?)"""',open(H+'/programs_test.py',encoding='utf-8').read(),re.S)[1]
import threading,functools,http.server
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(html)));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/%s'%(srv.server_port,os.path.basename(html))   # not file://, whose localStorage sometimes comes back empty after a reload
ok=tot=0
def ck(n,c,i=''):
    global ok,tot;tot+=1;ok+=bool(c);print(('PASS ' if c else 'FAIL ')+n+('' if c else '  '+str(i)[:600]))
D=lambda n:(datetime.date.today()-datetime.timedelta(days=n)).isoformat()
def E(u,n,s,rep,w,r):return{"uid":u,"name":n,"group":"Core" if 'Plank' in n else "Legs","sets":s,"rep":rep,"weights":w,"reps":r}
def S(n,*ex):return{"date":D(n),"done":True,"exercises":list(ex),"_t":1}
N=None
seed={"s_"+D(9):S(9,E('a1','Plank',2,'Failure',[N,N],[40,35]),E('a2','Weighted Plank',2,'45-60',[10,10],[50,40]),E('a5','Side Plank',1,'',[5],[N])),
 "s_"+D(6):S(6,E('b1','Plank',2,'10-12',[N,N],[60,45]),E('b2','Weighted Plank',2,'45-60',[10,10],[60,60]),E('b3','Leg Press',2,'10-12',[100,100],[12,12])),
 "plans":{"items":[{"id":"p1","name":"Core plan","days":[{"id":"d1","name":"Core","exercises":[{"uid":"e1","name":"Plank","group":"Core","sets":2,"rep":"30-45"},{"uid":"e2","name":"Weighted Plank","group":"Core","sets":2,"rep":"45-60"},{"uid":"e3","name":"Leg Press","group":"Legs","sets":2,"rep":"10-12"},{"uid":"e4","name":"Side Plank","group":"Core","sets":2,"rep":"8-10"}]}]}],"_t":1}}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--disable-background-networking'])
    for lang in('en','da'):
        en=lang=='en';c=b.new_context(viewport={'width':412,'height':1100})
        c.add_init_script("try{localStorage.setItem('liftlog-lang-v1','%s');if(!localStorage.getItem('mockdb'))localStorage.setItem('mockdb',%s)}catch(e){}"%(lang,json.dumps(json.dumps(seed)))+MOCK)
        g=c.new_page();e=[];g.on('pageerror',lambda x:e.append(str(x)))
        def go():
            g.goto(URL);g.wait_for_selector('#home',state='visible');g.wait_for_timeout(900);g.dispatch_event('[data-go="train"]','click');g.wait_for_timeout(200)
        go();g.click('#tabPlan');g.wait_for_timeout(300)
        o=lambda n:g.evaluate("n=>{const c=[...document.querySelectorAll('#planList .pc')].filter(x=>x.innerText.toLowerCase().includes(n.toLowerCase()))[0],s=c.querySelector('[data-act=prep]');return{v:s.value,o:[...s.options].map(x=>x.textContent),t:c.innerText}}",n)
        w=o('Weighted Plank');ck(lang+': Create Workout asks for a target time',w['v']=='45-60' and ('45-60 sec' if en else '45-60 sek.') in w['o'] and '8-10' not in w['o'] and ('Target time' if en else 'Tidsmål') in w['t'],w)
        ck(lang+': other exercises still ask for reps',o('Leg Press')['v']=='10-12' and ('Target reps' if en else 'Rep-mål') in o('Leg Press')['t'])
        ck(lang+': an old rep target on a plank is not shown as seconds',o('Side Plank')['v']=='',o('Side Plank'))
        if shots:g.screenshot(path=f'{shots}/{lang}-plan.png',full_page=True)
        g.click('#tabLog');g.wait_for_timeout(200);g.select_option('#planSel','0');g.click('#loadBtn');g.wait_for_timeout(500)
        art=lambda n:g.locator('#list article.ex').filter(has=g.locator('h3',has_text=re.compile('^'+n+'$',re.I)))
        P,W,L,Z=art('Plank'),art('Weighted Plank'),art('Leg Press'),art('Side Plank')
        ck(lang+': Plank has only time fields',P.locator('input').count()==2 and P.locator('[data-k=w]').count()==0,P.inner_text())
        ck(lang+': Side Plank too',Z.locator('input').count()==2 and Z.locator('[data-k=w]').count()==0)
        ck(lang+': Weighted Plank has weight and time',W.locator('[data-k=w]').count()==2 and W.locator('[data-k=r]').count()==2 and ('time (sec)' if en else 'tid (sek.)') in W.inner_text().lower())
        ck(lang+': Leg Press unchanged',L.locator('input').count()==4 and 'reps' in L.inner_text().lower() and '102.5' in L.inner_text().replace(',','.'),L.inner_text())
        ck(lang+': last time in seconds',('60 / 45 sec' if en else '60 / 45 sek.') in P.inner_text(),P.inner_text())
        ck(lang+': weight hint for Weighted Plank says seconds',('60 sec on every set' if en else '60 sek. i alle sæt') in W.inner_text() and '11.25' in W.inner_text().replace(',','.'),W.inner_text())
        P.locator('[data-k=r]').nth(0).fill('50');ck(lang+': shorter hold is no record',P.locator('.prbadge').count()==0)
        P.locator('[data-k=r]').nth(0).fill('75');ck(lang+': longest hold is a record',P.locator('.prbadge').count()==1)
        W.locator('[data-k=w]').nth(0).fill('7.5');W.locator('[data-k=r]').nth(0).fill('200');ck(lang+': lighter and longer is no record',W.locator('.prbadge').count()==0)
        W.locator('[data-k=w]').nth(0).fill('10');W.locator('[data-k=r]').nth(0).fill('65');ck(lang+': same weight, longer is a record',W.locator('.prbadge').count()==1)
        W.locator('[data-k=w]').nth(0).fill('12.5');W.locator('[data-k=r]').nth(0).fill('30');ck(lang+': heavier is a record',W.locator('.prbadge').count()==1)
        if shots:g.screenshot(path=f'{shots}/{lang}-log.png',full_page=True)
        ck(lang+': fits the phone',g.evaluate('document.documentElement.scrollWidth-innerWidth')<=0)
        g.evaluate('document.activeElement.blur()');g.wait_for_timeout(2500);go();g.click('#tabLog');g.wait_for_timeout(300)
        ck(lang+': still there after a reload',P.locator('[data-k=r]').nth(0).input_value()=='75' and W.locator('[data-k=w]').nth(0).input_value().replace(',','.')=='12.5')
        g.click('#grindBtn');g.wait_for_timeout(800);s=g.evaluate("d=>__D['s_'+d]",D(0)) or g.evaluate("()=>Object.entries(__D).filter(x=>x[0].startsWith('s_')).pop()[1]")
        ck(lang+': finishing keeps the logged sets',[(x['name'],x['weights'],x['reps']) for x in s['exercises']]==[('Plank',[None],[75]),('Weighted Plank',[12.5],[30])],s)
        g.dispatch_event('#navBar [data-nav="home"]','click');g.dispatch_event('[data-go="prog"]','click');g.wait_for_timeout(300);names=g.eval_on_selector_all('#progSel option','e=>e.map(x=>x.value)')
        ck(lang+': a plank with only an old weight is left out, no crash','Side Plank' not in names and 'Plank' in names,names)
        g.select_option('#progSel','Plank');t=g.inner_text('#progBody');ck(lang+': Progress shows the longest hold',('Longest hold' if en else 'Længste tid') in t and '75' in t and 'reps' not in t.lower(),t)
        if shots:g.screenshot(path=f'{shots}/{lang}-prog.png',full_page=True)
        g.select_option('#progSel','Weighted Plank');t=g.inner_text('#progBody');ck(lang+': Progress for Weighted Plank: kg x seconds',('kg x sec' if en else 'kg x sek') in t.lower() and '12.5 x 30' in t.replace(',','.'),t)
        g.select_option('#progSel','Leg Press');ck(lang+': Leg Press progress unchanged','kg x reps' in g.inner_text('#progBody').lower());ck(lang+': no page errors',not e,e[:3])
    b.close()
print('%d/%d passed'%(ok,tot));sys.exit(ok!=tot)
