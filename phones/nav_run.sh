G=com.android.internal.systemui.navbar
M="(()=>{const b=document.querySelector('#navBar').getBoundingClientRect(),q=document.querySelector('#navBar button').getBoundingClientRect(),s=getComputedStyle(document.documentElement);return JSON.stringify({inner:[innerWidth,innerHeight],bar:[b.top,b.bottom],buttons:[q.top,q.bottom],pad:getComputedStyle(document.querySelector('#navBar')).paddingBottom,insetVar:s.getPropertyValue('--safe-area-inset-bottom'),title:document.querySelector('h1').getBoundingClientRect().top,typing:document.body.className})})()"
U="(()=>{const g=document.querySelector('#mfGate');if(g)g.remove();document.body.style.overflow='';return 1})()"
echo "android $(adb shell getprop ro.build.version.release)"
for m in threebutton gestural; do adb shell cmd overlay enable-exclusive --category $G.$m; sleep 4; adb shell am force-stop $A; app; js "$U"; sleep 1
echo "== $m"; js "$M"; shot nav_${m}_1home
js "document.querySelector('#navBar [data-nav=menu]').click(),1"; sleep 2; shot nav_${m}_2menu; echo "menu open: $(js "document.querySelector('#mnDlg').open")"
adb shell input keyevent 4; sleep 2; top; echo "after back, menu open: $(js "document.querySelector('#mnDlg').open")"
js "document.querySelector('#navBar [data-nav=food]').click(),1"; sleep 1; js "(()=>{const i=document.querySelector('#libName')||document.querySelector('#ofName');i.scrollIntoView({block:'center'});const r=i.getBoundingClientRect(),d=devicePixelRatio;return Math.round((r.left+60)*d)+' '+Math.round((r.top+r.height/2)*d)})()" > /tmp/xy; cat /tmp/xy
XY=$(grep -o '[0-9]\+ [0-9]\+' /tmp/xy | tail -1); adb shell input tap $XY; sleep 4; echo "keyboard: $(adb shell dumpsys input_method | grep -m1 -o 'mInputShown=[a-z]*')"; js "$M"; shot nav_${m}_3keyboard
adb shell input keyevent 4; sleep 2; js "$M"; shot nav_${m}_4food; done
js "(()=>{document.querySelector('#navBar [data-nav=train]').click();return 1})()"; sleep 1; js "document.querySelector('#restBox')?JSON.stringify(document.querySelector('#restBox').getBoundingClientRect()):'no rest box'"; shot nav_5train
adb shell input keyevent 4; sleep 2; echo "back on a page:"; top
echo "== errors"; adb logcat -d | grep -E "FATAL|E AndroidRuntime|Capacitor.*rror" | head
