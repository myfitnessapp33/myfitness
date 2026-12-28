echo "android $(adb shell getprop ro.build.version.release)"; app
js "(()=>{window.__o={};window.__done=0;(async()=>{const T=Object.keys(await(await fetch('img/truth.json')).json()).filter((n,i)=>$([ $V = 35 ] && echo 'i%2' || echo '!(i%2)'));for(const n of T){const b=await(await fetch('img/'+n+'.jpg')).blob();try{window.__o[n]={raws:[await window.__mfNative.readText(b)]}}catch(e){window.__o[n]={err:String(e)}}}window.__done='all'})();return 1})()"
for i in $(seq 120); do sleep 4; o=$(js "window.__done"); case "$o" in *all*) break;; esac; done; echo "$o"
js "JSON.stringify(window.__o)" > results/ocr-$V.json; wc -c results/ocr-$V.json
