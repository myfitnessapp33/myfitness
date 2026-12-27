"""Make one for me (the program generator): python3 gen_test.py index.html [shots_dir] [--full]
Rules on every combination of answers (--full: all 32 equipment sets, 217,600 programs, about 9 min; otherwise 8 sets, 3 min), then the page in EN and DA.
Needs programs_test.py in the same folder (its stand-in for window.claude)."""
import sys,os,re,json,threading,functools,http.server
from playwright.sync_api import sync_playwright
A=[x for x in sys.argv[1:] if x!='--full'];FULL='--full' in sys.argv
H=os.path.dirname(os.path.abspath(__file__));html=os.path.abspath(A[0]);shots=A[1] if len(A)>1 else None
if shots: os.makedirs(shots,exist_ok=True)
MOCK=re.search(r'MOCK="""(.*?)"""',open(H+'/programs_test.py',encoding='utf-8').read(),re.S)[1]
SRC=open(html,encoding='utf-8').read();m='  var pgDlg=$("#pgDlg")';assert SRC.count(m)==1
DBG=SRC.replace(m,'  window.gnMake=gnMake;window.gnG=[GNP,GNBIG,GUIDE,LIB,HOMEX,GYMOFF,gnCredit];\n'+m)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_GET(self):
        if self.path=='/dbg.html':
            b=DBG.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
        else:super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=os.path.dirname(html)));threading.Thread(target=srv.serve_forever,daemon=True).start()
BASE='http://127.0.0.1:%d/'%srv.server_port;URL=BASE+os.path.basename(html)
ok=tot=0
def ck(n,c,i=''):
    global ok,tot;tot+=1;ok+=bool(c);print(('PASS ' if c else 'FAIL ')+n+('' if c else '  '+str(i)[:600]))
RULES="""(FULL)=>{const [P,BIG,G,L,HX,GO,cr]=gnG,F=['chest','back','shoulders','arms','legs','glutes','core'],fo=[[]];for(let i=0;i<7;i++){fo.push([F[i]]);for(let j=i+1;j<7;j++){fo.push([F[i],F[j]]);for(let k=j+1;k<7;k++)fo.push([F[i],F[j],F[k]])}}
const MAP={chest:['chest'],back:['back'],shoulders:['shoulders'],arms:['biceps','triceps'],legs:['quads','hams','calves'],glutes:['glutes'],core:['core']};
const MAPG={chest:1,back:1,shoulders:1,biceps:1,triceps:1,quads:1,hams:1,glutes:1,calves:1,core:1},gears=[];for(let m=0;m<32;m++)if(FULL||[0,1,2,3,7,8,16,31].includes(m))gears.push(['d','e','b','p','r'].filter((c,i)=>m>>i&1));const R=['6-8','8-10','10-12','12-15'],H=['10-20','20-30','30-45','45-60','60-90'],T=['Plank','Side Plank','Weighted Plank'];
const names=new Set([].concat(...Object.values(L)));const bad={},ex={};let n=0,min=1e9,lift=0,liftN=0,maxmin={};const no=(k,a,i)=>{bad[k]=(bad[k]||0)+1;if(!ex[k])ex[k]=JSON.stringify([a.place,a.lv,a.days,a.min,a.foc,a.gear,a.seed,i]).slice(0,400)};
const base={};
for(const place of['gym','home'])for(const gear of place==='gym'?[[]]:gears)for(const lv of[0,1,2])for(const days of[2,3,4,5])if(days<5||lv===2)for(const mn of(lv?[30,45,60,90]:[30,45,60]))for(const foc of fo)for(const seed of(FULL&&place==='gym'?[0,1,2,3]:[0,1])){
 const a={place,gear,lv,days,min:mn,foc,seed},p=gnMake(a);n++;const D=p.d||p.hd;if(D.length!==days)no('days',a);if(JSON.stringify(gnMake(a))!==JSON.stringify(p))no('not repeatable',a);
 const week={};D.forEach((d,i)=>{const e=d[1];if(e.length<2)no('under 2 exercises',a,e);if(e.length<3)no('under 3 exercises',a,e.map(x=>x[0]));if(e.length>(days===5?7:8))no('too many',a);const all=[];let big=0;
  e.forEach(x=>{all.push(x[0]);if(x[3])all.push(x[3]);for(const [q,rep] of [[x[0],x[2]],[x[3],x[4]||x[2]]]){if(!q)continue;if(!names.has(q)||!G[q])no('unknown',a,q);if(!(T.includes(q)?H:R).includes(rep))no('rep',a,[q,rep]);
    if(place==='home'&&(!(q in HX)||![...HX[q]].every(c=>gear.includes(c))))no('equipment',a,q);if(place==='gym'&&GO.includes(q))no('home exercise at gym',a,q);if(lv===0&&(BIG.includes(q)||/Pull-up|Chin-up|Pike|Hanging|Skull/.test(q)))no('too hard for new',a,q);if(lv<2&&q==='Deadlift')no('deadlift below experienced',a)}
   if(x[1]<1||x[1]>5)no('sets',a,x);if(BIG.includes(x[0]))big++;});
  if(new Set(all).size!==all.length)no('twice in a day',a,all);if(big>3)no('big',a);const N=e.map(x=>x[0]);if(N.includes('Deadlift')&&N.some(q=>['Back Squat','Front Squat','Romanian Deadlift','Barbell Row','Dumbbell Romanian Deadlift'].includes(q)))no('deadlift with heavy',a,N);if(N.includes('Barbell Row')&&N.some(q=>/Romanian/.test(q)))no('row+rdl',a,N);
  if(p.mins[i]>mn+3)no('too long',a,[p.mins[i],N]);e.forEach(x=>{const c=cr(x[0]);for(const g in c)week[g]=(week[g]||0)+x[1]*c[g]})});
 for(const g in p.week)if(Math.abs((week[g]||0)-p.week[g])>.01)no('week count',a,[g,week[g],p.week[g]]);
 for(const g in week)if(week[g]>[16,20,20][lv])no('over the weekly limit',a,[g,week[g]]);
 const on=(d,g)=>d[1].reduce((q,x)=>q+(cr(x[0])[g]||0)*x[1],0);D.forEach(d=>{for(const g in MAPG)if(on(d,g)>11)no('over 11 sets for one muscle in a day',a,[g,on(d,g)])});
 if(!foc.length&&place==='gym')for(const g of['chest','back','quads','hams','glutes']){if(week[g]<4)no('gym, balanced: under 4 sets a week: '+g,a,week[g]);if(D.filter(d=>on(d,g)>=1).length<2)no('gym, balanced: one day only: '+g,a);if(lv&&mn>=60&&days*mn>=180&&g!=='hams'&&week[g]<9)no('gym, balanced: under 9 sets with enough time: '+g,a,week[g])}
 if(place==='gym'&&mn>=45&&!D.some(d=>d[1].some(x=>cr(x[0]).hams===1)))no('gym: no direct hamstring work',a);
 const can=place==='gym'||gear.some(c=>'de'.includes(c)||lv&&'pr'.includes(c)),can2=place==='gym'||gear.some(c=>'de'.includes(c)||lv&&c==='p');
 for(const g of['chest','quads','hams','glutes',...(can?['back']:[])])if(!(week[g]>0))no('muscle left out: '+g,a);
 for(const g of['chest',...(can2?['back']:[])]){const dd=D.filter(d=>d[1].some(x=>cr(x[0])[g]>=(.5))).length;if(dd<2)no(g+' under 2 days',a)}
 const k=[place,gear,lv,days,mn,seed].join();if(!foc.length)base[k]=week;else foc.forEach(f=>{const S=w=>MAP[f].reduce((q,g)=>q+(w[g]||0),0),x=S(week),b=S(base[k]);lift+=x-b;liftN++;if(x<=b+.01&&!MAP[f].every(g=>p.none.includes(g)))no('ticked but no more than balanced: '+foc.length+' ticked, '+(days*mn<=90?'short week':'longer week')+(p.tight?', page says so':', NOT TOLD'),a,[f,x,b])});if(p.tight)no('(info) note shown '+foc.length,a);;
}return{n,bad,ex,avgExtra:lift/liftN}}"""
SEED={"prefs":{"custom":[],"hidden":["Chest|Dumbbell Bench Press"],"_t":1}}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome',args=['--disable-background-networking'])
    def page(lang,sd=SEED,url=URL,**kw):
        c=b.new_context(viewport={'width':kw.pop('w',412),'height':915},**kw)
        c.add_init_script("try{localStorage.setItem('liftlog-lang-v1','%s');if(!localStorage.getItem('mockdb'))localStorage.setItem('mockdb',%s)}catch(e){}"%(lang,json.dumps(json.dumps(sd)))+MOCK)
        g=c.new_page();g.set_default_timeout(600000 if url!=URL else 15000);g.errs=[];g.on('pageerror',lambda x:g.errs.append(str(x)));g.goto(url);g.wait_for_selector('#home',state='visible');g.wait_for_timeout(900);return g
    g=page('en',{"prefs":{"custom":[],"hidden":[],"_t":1}},BASE+'dbg.html');r=g.evaluate(RULES,FULL);bad={k:(v,r['ex'][k]) for k,v in r['bad'].items() if not k.startswith('(info)') and 'page says so' not in k}
    print('  ',r['n'],'programs; ticked muscles get +%.1f sets a week on average'%r['avgExtra']);ck('the rules hold for every combination of answers',not bad and r['n']>25000,bad);ck('a tick gives clearly more on average',r['avgExtra']>3)
    exp=g.evaluate("""()=>{const f=(lv,min)=>{const o=[];gnMake({place:'gym',gear:[],lv,days:3,min,foc:[],seed:0}).d.forEach(d=>d[1].forEach(x=>o.push(x[0])));return o};return [f(0,60).some(n=>n.includes('Barbell')),f(1,60).includes('Back Squat'),f(1,60).includes('Deadlift'),f(2,60).includes('Deadlift'),f(2,30).includes('Deadlift')]}""");ck('experience: no barbell for new, squat for some, deadlift only for experienced',exp[:4]==[False,True,False,True],exp)
    ov="()=>{const d=document.getElementById('pgDlg');return d.scrollWidth-d.clientWidth}"
    ex=lambda g:g.eval_on_selector_all('.pgex .pgrow .glink','e=>e.map(x=>x.textContent)')
    def full(g,f):
        if not shots:return
        h=g.evaluate("()=>document.getElementById('pgBody').scrollHeight+90");g.set_viewport_size({'width':412,'height':h+40});g.wait_for_timeout(100);g.locator('#pgDlg').screenshot(path=f'{shots}/{f}.png');g.set_viewport_size({'width':412,'height':915})
    for lang in('en','da'):
        i=0 if lang=='en' else 1;g=page(lang);g.dispatch_event('[data-go="train"]','click');g.click('#tabPlan');g.click('#pgOpen1');g.click('[data-pgw="gym"]');ck(lang+': the card is first in the list',g.eval_on_selector_all('.pgcard','e=>e[0].dataset.gn')=='open')
        if shots:g.screenshot(path=f'{shots}/{lang}-list.png')
        g.click('[data-gn="open"]');t=g.inner_text('#pgBody');ck(lang+': five questions, place already answered, button waits',all(f'{n}. ' in t for n in range(1,6)) and g.get_attribute('[data-pgw="gym"]','aria-pressed')=='true' and g.is_disabled('[data-gn="go"]') and g.eval_on_selector_all('[data-gn="days"]','e=>e.map(x=>x.dataset.v).join()')=='2,3,4,5' and g.eval_on_selector_all('[data-gn="min"]','e=>e.map(x=>x.dataset.v).join()')=='30,45,60,90',t)
        g.click('[data-gn="lv"][data-v="2"]');g.click('[data-gn="days"][data-v="3"]');g.click('[data-gn="min"][data-v="60"]');ck(lang+': ready without ticking a muscle',g.is_enabled('[data-gn="go"]'))
        for f in('chest','back','glutes'):g.click('[data-gn="foc"][data-v="%s"]'%f)
        ck(lang+': three ticks at most',g.is_disabled('[data-gn="foc"][data-v="arms"]') and g.is_enabled('[data-gn="foc"][data-v="back"]'));g.click('[data-gn="foc"][data-v="glutes"]');ck(lang+': one off, the rest open again',g.is_enabled('[data-gn="foc"][data-v="arms"]'))
        ck(lang+': form fits',g.evaluate(ov)<=0);full(g,lang+'-form')
        g.click('[data-gn="go"]');t=g.inner_text('#pgBody');a=ex(g);nm=(['My program: Chest, Back','Mit program: Bryst, Ryg'])[i]
        ck(lang+': program with name, weekly sets, no health note (it is in the welcome box), deadlift for experienced',g.inner_text('#pgTitle').lower()==nm.lower() and 'Deadlift' in a and g.locator('.gnweek .on').count()==2 and ('doctor' if not i else 'læge') not in t and 'undefined' not in t and 'NaN' not in t and g.evaluate(ov)<=0,(g.inner_text('#pgTitle'),a,t[:200]))
        ck(lang+': never an exercise the user removed from the list','Dumbbell Bench Press' not in ' '.join(ex(g)+g.eval_on_selector_all('.pgswap','e=>e.map(x=>x.textContent)')) and ('exercise list: Dumbbell Bench Press.' if not i else 'øvelsesliste: Dumbbell Bench Press.') in t,t[:600]);full(g,lang+'-program')
        g.click('[data-gn="another"]');c=ex(g);ck(lang+': another one is different',a!=c and len(c)>10);g.click('[data-pgback]');ck(lang+': back to the answers, still filled in',g.get_attribute('[data-gn="lv"][data-v="2"]','aria-pressed')=='true' and g.is_enabled('[data-gn="go"]'));g.click('[data-gn="go"]');ck(lang+': the same answers give the same program',ex(g)==a)
        k=g.locator('[data-pgs]').first;o=k.inner_text().split('⇄ ')[1];k.click();ck(lang+': swap works',o in ex(g),(o,ex(g)));sw=ex(g);g.click('#pgStart');g.wait_for_timeout(2500);pl=g.evaluate('()=>__D.plans.items');ck(lang+': saved as an ordinary plan with the swap',len(pl)==1 and pl[0]['name']==nm and [e['name'] for d in pl[0]['days'] for e in d['exercises']]==sw and all(e['rep'] and e['group'] for d in pl[0]['days'] for e in d['exercises']),pl)
        g.click('#pgTrain');g.wait_for_timeout(300);ck(lang+': Train now opens it for logging',g.locator('#list article.ex').count()==len(pl[0]['days'][0]['exercises']))
        g.click('#tabPlan');g.click('#pgOpen1');g.click('[data-pgw="home"]');g.click('[data-gn="open"]')
        for q in('d','e'):g.click('[data-gn="gear"][data-v="%s"]'%q)
        g.click('[data-gn="go"]');t=g.inner_text('#pgBody');ck(lang+': home without equipment: only bodyweight, says the back is missing',('No equipment' if not i else 'Intet udstyr') in t and ('resistance band' if not i else 'træningselastik') in t and not any(q in ' '.join(ex(g)) for q in('Dumbbell','Barbell','Band','Cable')),ex(g));g.click('[data-pgback]');g.click('[data-gn="gear"][data-v="e"]');g.click('[data-gn="gear"][data-v="r"]');g.click('[data-gn="go"]');t=g.inner_text('#pgBody');ck(lang+': a barbell at home is labelled',('barbell and rack' if not i else 'vægtstang og stativ') in t and 'Band Pulldown' in t,t[:400]);full(g,lang+'-home')
        g.wait_for_timeout(700);ck(lang+': the equipment in Settings is unchanged',g.evaluate("()=>[...document.querySelectorAll('[data-setg]')].filter(x=>x.getAttribute('aria-pressed')==='true').map(x=>x.dataset.setg)")==['d','e']);g.click('[data-pgback]');g.click('[data-pgback]');ck(lang+': and back to all programs',g.locator('.pgcard').count()==4);ck(lang+': no errors',not g.errs,g.errs)
    for lang in('en','da'):
        i=lang=='da';g=page(lang);g.dispatch_event('[data-go="train"]','click');g.click('#tabPlan');g.click('#pgOpen1');g.click('[data-pgw="gym"]');g.click('[data-gn="open"]');ck(lang+': says rests are included',('rests between sets are included' if not i else 'pauser mellem sættene er regnet med') in g.inner_text('#pgBody'))
        d5=lambda:g.is_enabled('[data-gn="days"][data-v="5"]');o=[d5()]
        for v in'012':g.click('[data-gn="lv"][data-v="%s"]'%v);o.append(d5())
        ck(lang+': 5 days only for experienced',o==[False,False,False,True],o);g.click('[data-gn="min"][data-v="90"]');g.click('[data-gn="days"][data-v="5"]');a=g.is_enabled('[data-gn="go"]');g.click('[data-gn="lv"][data-v="1"]');ck(lang+': going down a level clears 5 days',a and g.is_disabled('[data-gn="go"]') and g.locator('[data-gn="days"][aria-pressed="true"]').count()==0);full(g,lang+'-form5');g.click('[data-gn="lv"][data-v="2"]');g.click('[data-gn="days"][data-v="5"]');g.click('[data-gn="go"]');t=g.inner_text('#pgBody');sp=('less time than you chose','kortere tid, end du valgte')[i]
        ck(lang+': 5 days x 90 min: says it is shorter and that 5 days is a lot',sp in t and ('Five days is a lot','Fem dage er meget')[i] in t and ('Friday and Saturday','fredag og lørdag')[i] in t,t[:900]);full(g,lang+'-5x120')
        g.click('#pgStart');g.wait_for_timeout(2500);n=[d['name'] for d in g.evaluate('()=>__D.plans.items')[0]['days']];ck(lang+': five named days saved',n==(['Push','Pull','Legs','Upper','Lower'],['Push','Pull','Ben','Overkrop','Underkrop'])[i],n);ck(lang+': 5 days, no errors',not g.errs,g.errs)
    for lang in('en','da'):
        i=lang=='da';g=page(lang);g.dispatch_event('[data-go="train"]','click');g.click('#tabPlan');g.click('#pgOpen1');g.click('[data-pgw="gym"]');g.click('[data-gn="open"]')
        for k,v in(('lv',2),('days',2),('min',30)):g.click(f'[data-gn="{k}"][data-v="{v}"]')
        g.click('[data-gn="go"]');t=g.inner_text('#pgBody');ck(lang+': short program: safety bars, pairing, what there was no room for, what the numbers mean',all(z in t for z in(('safety bars','Pair two exercises','No room for direct work on','4 a week is enough'),('sikkerhedsstængerne','Lav to øvelser','Ikke plads til direkte træning af','4 om ugen er nok'))[i]) and g.evaluate(ov)<=0,t);full(g,lang+'-2x30');ck(lang+': heavy barbell lifts at 6–8, nothing under 6',g.evaluate("()=>/6–8/.test(document.querySelector('#pgBody .pgrow').innerText)&&!/4–6/.test(document.querySelector('#pgBody').innerText)"))
    for w in(320,1280):
        g=page('da',w=w);g.dispatch_event('[data-go="train"]','click');g.click('#tabPlan');g.click('#pgOpen1');g.click('[data-pgw="home"]');g.click('[data-gn="open"]');o=g.evaluate(ov);g.click('[data-gn="lv"][data-v="0"]');g.click('[data-gn="days"][data-v="4"]');g.click('[data-gn="min"][data-v="30"]');g.click('[data-gn="go"]');ck(f'fits at {w} px',max(o,g.evaluate(ov))<=0)
    g=page('en',color_scheme='dark');g.dispatch_event('[data-go="train"]','click');g.click('#tabPlan');g.click('#pgOpen1');g.click('[data-pgw="gym"]');g.click('[data-gn="open"]');g.click('[data-gn="lv"][data-v="1"]');full(g,'dark-form')
    b.close()
print('%d/%d passed'%(ok,tot));sys.exit(ok!=tot)
