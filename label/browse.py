import sys,json,threading,functools,http.server,socketserver,time
sys.path.insert(0,"/home/claude/full/kit/tools")
from mfkit import launch, sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.mjs':'text/javascript','.wasm':'application/wasm'}
    def log_message(s,*a):pass
h=socketserver.ThreadingTCPServer(("127.0.0.1",0),functools.partial(Q,directory="/home/claude/web-ocr"));threading.Thread(target=h.serve_forever,daemon=True).start()
open("t.html","w").write("<!doctype html>hi")
with sync_playwright() as p:
    b=launch(p);g=b.new_page();g.on("console",lambda m:print("  console",m.text[:300]));g.goto("http://127.0.0.1:%d/t.html"%h.server_address[1])
    g.evaluate("""()=>{const w=new Worker('reader/worker.js');let n=0;const w8={};w.onmessage=e=>w8[e.data.id](e.data);w.onerror=e=>console.log('worker error',e.message);window.rd=async u=>{const bmp=await createImageBitmap(await(await fetch(u)).blob());const id=++n,t=Date.now();return new Promise(r=>{w8[id]=d=>r({...d,ms:Date.now()-t});w.postMessage({id,bmp},[bmp])})}}""")
    for d in sys.argv[2:]:
        T=json.load(open(f"/home/claude/lab/{d}/truth.json"));o={};ms=[];er=set()
        for n in T:
            r=g.evaluate("u=>rd(u)",f"lab/{d}/{n}.jpg");ms.append(r["ms"]);er.add(r.get("error"));o[n]={"raws":[r.get("lines") or []]}
        print(d,"first",ms[0],"ms, median",sorted(ms)[len(ms)//2],"max",max(ms),er);json.dump(o,open(f"/home/claude/lab/{sys.argv[1]}-{d}.json","w"))
    b.close()
