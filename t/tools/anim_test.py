"""Exercise animation checks: python3 anim_test.py index.html [shots_dir]   (art/ and bg.webp next to index.html)
Self-contained: a small in-page stand-in for window.claude, empty account."""
import sys,os,json
from playwright.sync_api import sync_playwright
html=os.path.abspath(sys.argv[1]);shots=sys.argv[2] if len(sys.argv)>2 else None
if shots: os.makedirs(shots,exist_ok=True)
MOCK="""(()=>{const D={prefs:{custom:[],hidden:[],_t:1}};const snap=(id)=>({id,exists:id in D,data:()=>D[id]});const all=()=>({docs:Object.keys(D).sort().map(snap)});
const lim={get:async()=>all(),onSnapshot:(cb)=>{setTimeout(()=>cb(all()),50);return()=>{}}};
const db={collection:()=>({limit:()=>lim,where:()=>({limit:()=>lim}),doc:id=>({get:async()=>snap(id),set:async o=>{D[id]=Object.freeze(JSON.parse(JSON.stringify(o)))},delete:async()=>{delete D[id]},onSnapshot:cb=>{setTimeout(()=>cb(snap(id)),50);return()=>{}}})})};
window.claude={use:k=>Promise.resolve(k==='user'?{id:async()=>'u_t'}:k==='db'?db:null)}})();"""
ok=tot=0
def ck(n,c,i=''):
    global ok,tot;tot+=1;ok+=bool(c);print(('PASS ' if c else 'FAIL ')+n+('' if c else '  '+str(i)[:600]))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--disable-background-networking'])
    def dev(lang,**kw):
        c=b.new_context(viewport={'width':412,'height':915},**kw);c.add_init_script("try{localStorage.setItem('liftlog-lang-v1','%s')}catch(e){}"%lang+MOCK)
        g=c.new_page();e=[];g.on('pageerror',lambda x:e.append(str(x)));g.on('console',lambda m:m.type=='error' and 'ERR_' not in m.text and e.append(m.text))
        g.goto('file://'+html);g.wait_for_selector('#home',state='visible');g.wait_for_timeout(700);return g,e
    INFO="""()=>{const d=document.getElementById('gDlg'),q=s=>d.querySelector(s),v=q('#gaView');return{open:d.open,title:q('#gdTitle').textContent,svg:v?v.innerHTML:'',vb:v&&v.getAttribute('viewBox'),views:d.querySelectorAll('[data-gav]').length,cap:v?q('#gaCap').textContent:'',over:d.scrollWidth-d.clientWidth,maps:d.querySelectorAll('.gmaps figure').length,cues:d.querySelectorAll('.gcues li').length,grip:q('.gagrip')?q('.gagrip').innerText:'',raw:q('#gdBody').textContent}}"""
    caps={}
    for lang in('en','da'):
        g,e=dev(lang);g.dispatch_event('[data-go="guide"]','click');g.wait_for_timeout(300)
        names=g.eval_on_selector_all('.gbtn','e=>[...new Set(e.map(b=>b.dataset.gx))]');bad=[];two=0
        ck(lang+': 107 exercises in the guide, all animated',len(names)==107 and g.evaluate('n=>n.every(x=>GA.has(x))&&Object.keys(GA.EX).length===n.length',names),len(names))
        for n in names:
            g.click('.gbtn[data-gx="%s"]'%n);g.wait_for_timeout(60);i=g.evaluate(INFO);two+=i['views']==2
            if not(i['open'] and i['title']==n and len(i['svg'])>5000 and 'NaN' not in i['svg'] and 'undefined' not in i['svg'] and i['cap'] and i['over']<=0 and i['maps'] and i['cues']==3 and i['views'] in(0,2)):bad.append((n,len(i['svg']),i['cap'],i['over'],i['maps'],i['cues'],i['views']))
            for k in range(i['views']):
                g.click('[data-gav="%d"]'%k);j=g.evaluate(INFO)
                if 'NaN' in j['svg'] or len(j['svg'])<5000:bad.append((n,k))
            caps.setdefault(n,{})[lang]=i['cap']+i['grip'];g.keyboard.press('Escape')
        ck(lang+': every card: animation, caption, maps, 3 cues, no overflow, max two angles',not bad,bad);ck(lang+': 53 with two angles',two==53,two)
        g.click('.gbtn[data-gx="Lat Pulldown"]');g.wait_for_timeout(100);a=g.evaluate(INFO)['svg'];g.wait_for_timeout(1300);ck(lang+': it moves',g.evaluate(INFO)['svg']!=a)
        g.click('[data-gab="stop"]');a=g.evaluate(INFO)['svg'];g.wait_for_timeout(500);ck(lang+': pause holds still',g.evaluate(INFO)['svg']==a)
        g.click('[data-gab="bad"]');i=g.evaluate(INFO);ck(lang+': common mistake view',i['cap'].startswith('Mistake' if lang=='en' else 'Fejl'),i['cap'])
        g.click('[data-gab="bad"]');g.click('[data-gab="stop"]');g.wait_for_timeout(300);ck(lang+': play again',g.evaluate(INFO)['svg']!=a)
        ck(lang+': mistake text names the elbows',('elbows flare' if lang=='en' else 'albuerne stritte') in i['raw'])
        if shots:g.locator('#gDlg').screenshot(path=shots+'/'+lang+'-lat.png')
        g.keyboard.press('Escape');g.wait_for_timeout(100);r=g.evaluate("()=>new Promise(r=>{let n=0;const f=GA.frame;GA.frame=function(){n++;return f.apply(this,arguments)};setTimeout(()=>{GA.frame=f;r(n)},500)})");ck(lang+': stops drawing when the card is closed',r==0,r)
        over=[]
        for s in('train','run','food','day','week','guide','data'):
            g.dispatch_event('#navBar [data-nav="home"]','click');g.wait_for_timeout(120)
            g.dispatch_event('[data-go="%s"]'%s,'click');g.wait_for_timeout(200)
            for t in g.query_selector_all('.tab'):
                if t.is_visible():
                    t.click();g.wait_for_timeout(120);o=g.evaluate('document.documentElement.scrollWidth-innerWidth')
                    if o>0:over.append((s,t.inner_text(),o))
        ck(lang+': every other tab opens without overflow',not over,over);ck(lang+': no page errors',not e,e[:4])
    same=[n for n,c in caps.items() if c['en']==c['da']];ck('captions differ between English and Danish',not same,same)
    g,e=dev('en',color_scheme='dark');g.dispatch_event('[data-go="guide"]','click');g.click('.gbtn[data-gx="Back Squat"]');g.wait_for_timeout(1500)
    if shots:g.locator('#gDlg').screenshot(path=shots+'/dark-squat.png');g.keyboard.press('Escape');g.click('.gbtn[data-gx="Hammer Curl"]');g.wait_for_timeout(1200);g.locator('#gDlg').screenshot(path=shots+'/dark-hammer.png');g.keyboard.press('Escape')
    g,e=dev('en',reduced_motion='reduce');g.dispatch_event('[data-go="guide"]','click');g.click('.gbtn[data-gx="Back Squat"]');a=g.evaluate(INFO)['svg'];g.wait_for_timeout(1500);ck('reduced motion: starts paused',g.evaluate(INFO)['svg']==a)
    ms=g.evaluate("()=>{const t=performance.now();for(let i=0;i<200;i++)GA.frame('Back Squat',i%2,i/200,{quads:3});return(performance.now()-t)/200}");print('ms per frame (text only): %.2f'%ms)
    b.close()
print('%d/%d passed'%(ok,tot));sys.exit(ok!=tot)
