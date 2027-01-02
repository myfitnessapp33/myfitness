"""Takes the 25 dishes out of the standard foods. python3 patch_dishes.py in.html out.html"""
import sys, json, re
h = open(sys.argv[1], encoding="utf-8").read()
KEEP = {"Pommes frites", "Kyllingenuggets", "Grillkylling uden dressing", "Shawarmakød"}
i = h.index('  var STDF=') + 11; j = h.index('];', i) + 1
rows = json.loads(h[i:j]); out = [r for r in rows if r[8] != 10 or r[0] in KEEP]
assert len(rows) == 390 and len(out) == 365, (len(rows), len(out))
enc = lambda a: json.dumps(a, ensure_ascii=False, separators=(",", ":"))
assert enc(rows) == h[i:j], "not written the same way"
h = h[:i] + enc(out) + h[j:]
open(sys.argv[2], "w", encoding="utf-8").write(h)
if len(sys.argv) > 3:
    gone = {r[0] for r in rows} - {r[0] for r in out}; L = open(sys.argv[3], encoding="utf-8").read().split("\n")
    N = [l for l in L if not (l.count("|") > 2 and l.split("|")[1] in gone)]; print("picks", len(L) - len(N)); open(sys.argv[3], "w", encoding="utf-8").write("\n".join(N))
print("ok", sorted({r[0] for r in rows} - {r[0] for r in out}))
