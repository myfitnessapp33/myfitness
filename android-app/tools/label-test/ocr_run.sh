echo "android $(adb shell getprop ro.build.version.release)"; app
P=0; [ "$V" = 35 ] && P=1
js "(()=>{window.__o={};window.__done=0;const N=window.__mfNative,R=N.readText;let raws=[];N.readText=async b=>{const x=await R(b);raws.push(x);return x};(async()=>{const T=Object.keys(await(await fetch('img/truth.json')).json()).filter((n,i)=>i%2===$P);for(const n of T){const b=await(await fetch('img/'+n+'.jpg')).blob();raws=[];const t=Date.now();try{const d=await mfLabelOCR(b,false);d.ms=Date.now()-t;d.raws=raws;window.__o[n]=d}catch(e){window.__o[n]={err:String(e)}}window.__done++}window.__done='all'})();return 1})()"
for i in $(seq 250); do sleep 4; o=$(js "window.__done"); case "$o" in *all*) break;; esac; done; echo "$o"
js "JSON.stringify(window.__o)" > results/ocr-$V.json; wc -c results/ocr-$V.json; ls -la android-app/android/app/build/outputs/apk/debug/
echo "== errors"; adb logcat -d | grep -E "FATAL|E AndroidRuntime|Capacitor.*rror|label reader" | head
