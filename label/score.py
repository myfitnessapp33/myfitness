import json,sys
T=json.load(open("/home/claude/lab/img/truth.json"));K=("kcal","protein","carbs","fat")
def score(R,name,show=1):
    cnt={};tot=[0,0,0]
    for n,t in T.items():
        d=R.get(n) or {};g=[d.get(k) for k in K] if d.get("found") else [None]*4
        bad=[k for k,a,b in zip(K,g,t) if a is not None and abs(a-b)>(b*.02 if k=="kcal" else .051)];mis=[k for k,a in zip(K,g) if a is None]
        c=2 if bad else 1 if mis else 0;tot[c]+=1;v=n.split("-")[1];cnt.setdefault(v,[0,0,0])[c]+=1
        if c and show and any(x is not None for x in g): print("  ",("part  ","WRONG ")[c-1],n,"got",g,"truth",t)
    print(name,"all right %d, something left empty %d, WRONG number %d of %d"%(*tot,len(T)));print("  ",cnt)
if __name__=="__main__": score(json.load(open(sys.argv[1])),sys.argv[1])
