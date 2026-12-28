"""Static checks on the app's index.html (no browser)."""
import sys, re, subprocess, difflib, json, os, tempfile

test = open(sys.argv[1], encoding="utf-8").read()
bad = 0

if len(sys.argv) > 2:
    live = open(sys.argv[2], encoding="utf-8").read()
    strip = lambda s: re.sub(r"<title>.*?</title>", "<title></title>", s, count=1)
    if strip(live) == strip(test):
        print("live = test (apart from <title>)")
    else:
        bad += 1
        d = list(difflib.unified_diff(strip(live).splitlines(), strip(test).splitlines(), "live", "test", n=0, lineterm=""))
        print("LIVE AND TEST DIFFER (%d diff lines):" % len(d)); print("\n".join(d[:60]))

scripts = re.findall(r"<script>(.*?)</script>", test, re.S)
js = max(scripts, key=len) if scripts else ""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
    f.write(js); jsf = f.name
r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(process.argv[1],'utf8'));console.log('ok')", jsf],
                   capture_output=True, text=True)
os.unlink(jsf)
if r.stdout.strip() == "ok":
    print("JS syntax OK")
else:
    bad += 1; print("JS SYNTAX ERROR:", r.stderr.strip()[:500])

names = re.findall(r"\bfunction\s+([A-Za-z_$][\w$]*)\s*\(", js)
dups = sorted({n for n in names if names.count(n) > 1})
if dups:
    bad += 1; print("DUPLICATE FUNCTIONS:", ", ".join(dups))
unused = [n for n in sorted(set(names)) if len(re.findall(r"\b%s\b" % re.escape(n), js)) < 2]
print("%d functions, %d duplicate, %d never referenced%s" % (len(set(names)), len(dups), len(unused),
      (": " + ", ".join(unused)) if unused else ""))

ids = set(re.findall(r'\bid="([^"]+)"', test))
used = set(re.findall(r'\$\("#([\w-]+)"\)', js)) | set(re.findall(r'getElementById\("([\w-]+)"\)', js))
missing = sorted(i for i in used if i not in ids)
built = [i for i in missing if re.search(r"id=\\?['\"]%s" % re.escape(i), js) or ("'" + i) in js]
really = [i for i in missing if i not in built]
print("ids used in JS without an element: %s" % (", ".join(really) if really else "none")
      + ("  (made in JS, fine: %s)" % ", ".join(built) if built else ""))

m = re.search(r"var TXT=(\{.*?\}),ATT=", js, re.S) or re.search(r"var TXT=(\{.*?\});", js, re.S)
if m:
    try:
        txt = json.loads(m.group(1))
        import html as _h
        rest = _h.unescape(test.replace(m.group(1), ""))   # the page writes some characters as HTML codes (&#128247;)
        stale = [k for k in txt if k not in rest]
        print("TXT keys: %d, not found elsewhere in the file: %d%s" % (len(txt), len(stale), (" -> " + " | ".join(stale[:20])) if stale else ""))
    except Exception as e:
        print("(TXT map not plain JSON, skipped: %s)" % e)

# ATT keys (attribute translations) whose English text no longer appears
m = re.search(r"ATT=(\{.*?\});", js, re.S)
if m:
    try:
        att = json.loads(m.group(1)); rest = test.replace(m.group(1), "")
        stale = [k for k in att if k not in rest]
        print("ATT keys: %d, unused: %d%s" % (len(att), len(stale), (" -> " + " | ".join(stale[:20])) if stale else ""))
    except Exception as e:
        print("(ATT map not plain JSON, skipped: %s)" % e)

# CSS classes no HTML/JS uses (colour codes like #e0a800 are ignored)
cm = re.search(r"<style>(.*?)</style>", test, re.S)
if cm:
    css = cm.group(1); other = test.replace(css, "")
    cls = set(re.findall(r"\.([a-zA-Z][\w-]*)", re.sub(r"url\([^)]*\)|\d+\.\d+", "", css)))
    dead = sorted(c for c in cls if not re.search(r"[\s\"'.#(]" + re.escape(c) + r"(?![\w-])", other))
    print("CSS classes not used: %s" % (", ".join(dead) if dead else "none"))

print("OK" if not bad else "%d problem(s)" % bad)
sys.exit(1 if bad else 0)
