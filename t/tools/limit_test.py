"""More than 1000 saved items: every workout and the week plan load, newest included; nothing is deleted.
    python3 limit_test.py index.html [--base]   (--base: only show what the build does, for comparing with an old one)"""
import sys;from mfkit import *
H=sys.argv[1];res=[]
def ck(n,ok,d=""):res.append(bool(ok));print(("PASS " if ok else "FAIL ")+n+("" if ok else " - %s"%(d,)))
T=datetime.date.today()
def many(n):
    d=seed_docs()
    for i in range(3,n+3):
        dt=iso(T-datetime.timedelta(i));d["s_"+dt]={"date":dt,"done":True,"exercises":[{"uid":"u%d"%i,"name":"Bench Press","group":"Chest","sets":1,"rep":"8-12","weights":[60],"reps":[8]}],"_t":1}
    return d
def has(p,dt):
    open_tab(p,"log");p.fill("#dateInput",dt);p.dispatch_event("#dateInput","change");p.wait_for_timeout(250)
    return p.inner_text("#sumEx")!="0"
D=lambda i:iso(T-datetime.timedelta(i))
with sync_playwright() as pw:
    br=launch(pw)
    for n in(900,990,991,992,993,1500,2600):
        for silent in(False,True):
            if silent and n not in(990,2600):continue
            st=Store(many(n));before=set(st.docs)
            c,p,e=open_device(br,H,st,pre="window.__nofeed=true;\n" if silent else "");p.wait_for_timeout(8000 if silent else 1500)
            tag="%d workouts%s: "%(n+1,", direct request" if silent else "")
            ck(tag+"newest, middle and oldest are there",has(p,D(2)) and has(p,D(n//2)) and has(p,D(n+2)))
            open_tab(p,"week");wk=" ".join(p.evaluate("[...document.querySelectorAll('#weekBody .wksum')].map(s=>s.textContent)"))
            ck(tag+"week plan is there","Push" in wk or "Pull" in wk,wk[:80])
            ck(tag+"nothing deleted, no errors",before<=set(st.docs) and not [x for x in st.log if x[0]=="del"] and not e,(st.log[:5],e))
            if n==1500:
                # changes on another device: a new workout, an extra old one (moves the part boundary), a removal
                nw=dict(st.docs["s_"+D(5)],date=D(0));st.put("s_"+D(0),nw)
                old=D(n+40);st.put("s_"+old,dict(nw,date=old));p.wait_for_timeout(2500)
                bdy=sorted(k for k in st.docs)[999][2:]
                ck(tag+"new workout and an added old one arrive live",has(p,D(0)) and has(p,old))
                ck(tag+"workouts around the boundary stay",has(p,bdy) and has(p,iso(datetime.date.fromisoformat(bdy)+datetime.timedelta(1))),bdy)
                st._del("s_"+D(700));p.wait_for_timeout(1500);ck(tag+"a removed one goes",not has(p,D(700)))
            c.close()
    br.close()
print("%d/%d passed"%(sum(res),len(res)));sys.exit(0 if all(res) else 1)
