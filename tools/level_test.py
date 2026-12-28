"""The welcome box and Show in the menu: python3 level_test.py index.html [shots_dir]   (needs programs_test.py in the same folder)"""
import sys,os,re,json,threading,functools,http.server
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__));html=os.path.abspath(sys.argv[1]);shots=sys.argv[2] if len(sys.argv)>2 else None
if shots: os.makedirs(shots,exist_ok=True)
MOCK=re.search(r'MOCK="""(.*?)"""',open(H+'/programs_test.py',encoding='utf-8').read(),re.S)[1]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(html)));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:%d/%s'%(srv.server_port,os.path.basename(html))
ok=tot=0
def ck(n,c,i=''):
    global ok,tot;tot+=1;ok+=bool(c);print(('PASS ' if c else 'FAIL ')+n+('' if c else '  '+str(i)[:500]))
SEED={"prefs":{"custom":[],"hidden":["Core|Crunch"],"stepGoal":9000,"_t":1}}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--disable-background-networking'])
    def page(lang,sd=None,pre='',**kw):
        c=b.new_context(viewport={'width':kw.pop('w',412),'height':kw.pop('h',915)},**kw)
        c.add_init_script(pre+"try{if(!localStorage.getItem('liftlog-lang-v1'))localStorage.setItem('liftlog-lang-v1','%s');%s}catch(e){}"%(lang,"if(!localStorage.getItem('mockdb'))localStorage.setItem('mockdb',%s)"%json.dumps(json.dumps(sd)) if sd else '')+MOCK)
        g=c.new_page();g.errs=[];g.on('pageerror',lambda x:g.errs.append(str(x)));load(g);return g
    def load(g):g.goto(URL);g.wait_for_selector('#home',state='visible');g.wait_for_timeout(1000)
    asked=lambda g:g.evaluate("()=>document.getElementById('lvDlg').open")
    def pills(g):return g.evaluate("()=>['train','run','food','day','week','prog','guide','data'].filter(k=>{const b=document.querySelector('[data-sets=\"'+k+'\"][data-v=\"off\"]');return !b||b.getAttribute('aria-pressed')==='false'})")
    prefs=lambda g:g.evaluate('()=>__D.prefs')
    ALL=['train','run','food','day','week','prog','guide','data'];STD=['train','run','day','week','prog','guide','data'];SIM=['train','prog','guide','data']
    KEYS=['run','food','day','week','prog','guide']
    sw=lambda g,a:g.eval_on_selector_all('[%s]'%a,'e=>e.map(x=>[x.getAttribute("%s"),x.checked])'%a)
    for lang in('en','da'):
        i=0 if lang=='en' else 1
        g=page(lang);ck(lang+': a new user is asked, nothing saved yet',asked(g) and prefs(g) is None)
        t=g.inner_text('#lvDlg').lower();ck(lang+': the question in the right language, with flags',('what do you want to use' if not i else 'hvad vil du bruge') in t and ('welcome' if not i else 'velkommen') in t and g.locator('#lvBody .flag').count()==2 and g.evaluate("()=>{const d=document.getElementById('lvDlg');return d.scrollWidth<=d.clientWidth}"),t)
        ck(lang+': the health note is there',('ask your doctor' if not i else 'spørg din læge') in t,t)
        ck(lang+': all six switches, all on',sw(g,'data-lv')==[[k,True] for k in KEYS],sw(g,'data-lv'))
        if shots:g.screenshot(path=f'{shots}/{lang}-ask.png')
        g.click('[data-lv="food"]');g.click('[data-lv="guide"]');ck(lang+': nothing saved while choosing',prefs(g) is None)
        g.click('#lvGo');g.wait_for_timeout(1500);W=[k for k in ALL if k not in('food','guide')];ck(lang+': the choice is used and saved',pills(g)==W and prefs(g)['off']==['food','guide'] and not asked(g),(pills(g),prefs(g)))
        load(g);ck(lang+': not asked again, same menu',not asked(g) and pills(g)==W)
        g.dispatch_event('[data-go="data"]','click');g.wait_for_timeout(200);t=g.inner_text('#paneData').lower()
        ck(lang+': old question and options are gone',not any(x in t for x in(['how much do you want','standard','everything\n\n'] if not i else ['hvor meget vil du se','enkel\n','standard'])) and g.locator('#setLevel,[data-setl]').count()==0)
        ck(lang+': the headline',('Menu and favourites' if not i else 'Menu og favoritter') in g.eval_on_selector_all('#paneData h2','e=>e.map(x=>x.textContent)'))
        for k in KEYS:
            q=lambda v:'[data-sets="%s"][data-v="%s"]'%(k,v);was=g.get_attribute(q('off'),'aria-pressed')=='true';v='menu' if was else 'off';g.click(q(v));g.wait_for_timeout(100);ck(f'{lang}: switch {k}',g.get_attribute(q(v),'aria-pressed')=='true' and g.evaluate("document.activeElement.dataset.sets")==k)
            if was:g.click(q('off'))
        g.wait_for_timeout(1500);load(g);ck(lang+': all off = Training and Settings',pills(g)==['train','data'],pills(g))
        if shots:g.dispatch_event('[data-go="data"]','click');g.screenshot(path=f'{shots}/{lang}-settings.png',full_page=True);g.dispatch_event('#navBar [data-nav="home"]','click')
        g.dispatch_event('[data-go="train"]','click');g.click('#tabPlan');g.click('#tabSaved');ck(lang+': no errors',not g.errs,g.errs)
        # existing users, also one who had chosen Simple
        g=page(lang,SEED);ck(lang+': an existing user is not asked and sees everything',not asked(g) and pills(g)==ALL)
        g.dispatch_event('[data-go="data"]','click');g.click('[data-sets="prog"][data-v="off"]');g.wait_for_timeout(1500);q=prefs(g);ck(lang+': the other settings are kept',q['hidden']==['Core|Crunch'] and q['stepGoal']==9000 and q['off']==['prog'],q)
        g.dispatch_event('#navBar [data-nav="home"]','click');g.dispatch_event('[data-go="train"]','click');g.click('#tabPlan');g.click('#pgOpen1');g.click('[data-pgw="gym"]');t=g.eval_on_selector_all('.pgtag','e=>e.map(x=>x.textContent)');ck(lang+': programs say who they suit',t==([['New to training','Some experience','Any level'],['Ny inden for træning','Lidt erfaring','Alle niveauer']][i]),t)
        g=page(lang,{"prefs":{**SEED["prefs"],"off":["run","food","day","week"]}});ck(lang+': who had Simple keeps the same menu',not asked(g) and pills(g)==SIM,pills(g))
    g=page('en');g.click('#lvBody .flag[data-lang="da"]');g.wait_for_timeout(2000);ck('switching language in the question asks again in Danish',asked(g) and 'Hvad vil du' in g.inner_text('#lvDlg') and prefs(g) is None)
    g.click('#lvGo');g.wait_for_timeout(1500);ck('and the account gets Danish',prefs(g)['lang']=='da' and pills(g)==ALL,prefs(g))
    for how in('x','escape'):
        g=page('en');g.click('[data-lv="run"]');g.click('#lvClose') if how=='x' else g.keyboard.press('Escape');g.wait_for_timeout(1500);load(g);ck(f'closing it ({how}) keeps the switches as shown and does not ask again',not asked(g) and pills(g)==[k for k in ALL if k!='run'] and prefs(g) is not None)
    g=page('en',pre='window.__none=1;');c=b.new_context();c.add_init_script("window.claude=undefined");h=c.new_page();h.goto(URL);h.wait_for_timeout(9000);ck('no account (offline page): not asked',not asked(h))
    g=page('da',w=320,h=600);ck('fits 320 px',g.evaluate("()=>{const d=document.getElementById('lvDlg');return d.scrollWidth<=d.clientWidth&&d.getBoundingClientRect().right<=320}"));g.click('#lvGo');g.dispatch_event('[data-go="data"]','click');ck('Settings fit 320 px',g.evaluate('document.documentElement.scrollWidth')<=320)
    g=page('en',color_scheme='dark')
    if shots:g.screenshot(path=shots+'/dark-ask.png')
    b.close()
print('%d/%d passed'%(ok,tot));sys.exit(ok!=tot)
