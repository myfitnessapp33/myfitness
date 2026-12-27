import json,sys
for v in ("new","35"):
    try:
        s=open(f"/home/claude/emu/results/ocr-{v}.json").read().strip()[4:];o=json.loads(json.loads(s));json.dump(o,open(f"/home/claude/lab/{v}.json","w"));print(v,len(o),"ms avg",sum(d.get("ms",0) for d in o.values())//len(o),[d["err"] for d in o.values() if "err" in d][:3])
    except Exception as e:print(v,e)
