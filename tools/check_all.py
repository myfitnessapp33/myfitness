"""Run every test in the kit on one build, two at a time, and print a short summary (about 9 minutes).

    python3 check_all.py /full/path/test.html [--pwa /full/path/pwa_folder]

art/ and bg.webp must lie next to the html. --pwa also runs pwa_test and launch_test on a copy of the web app without .git.
Start it in the background and look at /tmp/check_all.txt: one shell call may last 10 minutes at most.
A run fails on a non-zero exit or any FAIL/OVERFLOW/ERROR line. Full output: /tmp/k_<name>.txt
"""
import sys,os,re,time,subprocess
from concurrent.futures import ThreadPoolExecutor
sys.argv=[sys.argv[0]]+[os.path.abspath(a) if os.path.exists(a) else a for a in sys.argv[1:]]   # also from relative paths
os.chdir(os.path.dirname(os.path.abspath(__file__)))
html=sys.argv[1];pwa=sys.argv[sys.argv.index('--pwa')+1] if '--pwa' in sys.argv else None
runs=[('static',['static_check.py',html]),('smoke',['smoke.py',html]),('sync_en',['sync_test.py',html]),('sync_da',['sync_test.py',html,'--lang','da'])]
runs+=[(n,[n+'_test.py',html]) for n in('oneoff','week','guide','rename','builtin','weekrun','limit','programs','timed','settings','level','anim','gen','nav','std','card')]
if pwa:runs+=[('pwa',['pwa_test.py',pwa]),('launch',['launch_test.py',html,pwa])]
log=open('/tmp/check_all.txt','w')
def say(t):print(t,flush=True);log.write(t+'\n');log.flush()
def run(r):
    n,a=r;t=time.time()
    try:
        p=subprocess.run([sys.executable]+a,capture_output=True,text=True,timeout=900);out,code=p.stdout+p.stderr,p.returncode
    except subprocess.TimeoutExpired:out,code='ERROR timeout',1
    open('/tmp/k_%s.txt'%n,'w').write(out);L=out.splitlines()
    bad=[l for l in L if l.startswith(('FAIL','OVERFLOW','ERROR','JS SYNTAX','DUPLICATE'))];s=[l for l in L if re.search(r'\d+/\d+ passed|^OK|^\d+ problem',l)][-1:]
    ok=code==0 and not bad;say('%-9s %s (%ds) %s'%(n,'PASS' if ok else 'FAIL',time.time()-t,' '.join(s)))
    for l in bad[:8]:say('    '+l[:300])
    return ok
with ThreadPoolExecutor(2) as ex:res=list(ex.map(run,runs))
say('ALL PASSED (%d runs)'%len(res) if all(res) else '%d run(s) FAILED'%res.count(False));sys.exit(not all(res))
