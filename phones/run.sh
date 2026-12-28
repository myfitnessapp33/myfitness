A=io.github.myfitnessapp33.app
adb root; sleep 4; adb wait-for-device
adb install -r android-app/android/app/build/outputs/apk/debug/app-debug.apk
adb shell pm grant $A android.permission.POST_NOTIFICATIONS; adb shell appops set $A SCHEDULE_EXACT_ALARM allow
adb shell settings put global window_animation_scale 0; adb logcat -c
app(){ adb shell am start -W -n $A/.MainActivity > /dev/null; sleep 8; pid=$(adb shell pidof $A | tr -d '\r'); adb forward tcp:9333 localabstract:webview_devtools_remote_$pid > /dev/null; }
js(){ node emu/js.mjs "$1"; }
top(){ adb shell dumpsys activity activities | grep -m1 -E "topResumedActivity|ResumedActivity" ; }
noti(){ echo "notifications of the app: $(adb shell dumpsys notification --noredact | grep -c "NotificationRecord.*$A")"; }
shot(){ adb exec-out screencap -p > results/$V-$1.png; }
scr(){ adb shell dumpsys power | grep -m1 mWakefulness=; }
tap(){ adb shell uiautomator dump /sdcard/u.xml > /dev/null; b=$(adb shell cat /sdcard/u.xml | grep -o "text=\"$1\"[^>]*bounds=\"[^\"]*\"" | head -1 | grep -o '\[[0-9]*,[0-9]*\]\[[0-9]*,[0-9]*\]' | tr -c '0-9\n' ' '); set -- $b; echo "tap at $b"; [ -n "$1" ] && adb shell input tap $((($1+$3)/2)) $((($2+$4)/2)); }
L(){ adb shell dumpsys notification --noredact | grep -A60 "NotificationRecord.*$A.*id=2 " | grep -m6 -i -E "NotificationRecord|flags=|channel=" | cut -c1-260; }
pill(){ adb shell dumpsys notification --noredact | grep -c "NotificationRecord.*$A.*id=$1 "; }
act(){ adb shell uiautomator dump /sdcard/u.xml > /dev/null; adb shell cat /sdcard/u.xml | grep -o '\(text\|content-desc\|resource-id\)="[^"]\+"' | sort -u | head -40; }
tapid(){ adb shell uiautomator dump /sdcard/u.xml > /dev/null; b=$(adb shell cat /sdcard/u.xml | grep -o "resource-id=\"$1\"[^>]*bounds=\"[^\"]*\"" | head -1 | grep -o '\[[0-9]*,[0-9]*\]\[[0-9]*,[0-9]*\]' | tr -c '0-9\n' ' '); set -- $b; echo "tapid $b"; [ -n "$1" ] && adb shell input tap $((($1+$3)/2)) $((($2+$4)/2)); }
C=com.android.camera2; for q in CAMERA RECORD_AUDIO ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION READ_EXTERNAL_STORAGE WRITE_EXTERNAL_STORAGE; do adb shell pm grant $C android.permission.$q 2>/dev/null; done
echo "android $(adb shell getprop ro.build.version.release)"; app
D=/sdcard/Android/data/$A/files/Pictures; adb shell mkdir -p $D; adb shell "echo x > $D/JPEG_old_.jpg; touch -d '2026-01-01 00:00:00' $D/JPEG_old_.jpg; echo x > $D/JPEG_new_.jpg"; adb shell chmod 777 $D $D/*; adb shell am force-stop $A; app; echo "photos after restart:"; adb shell ls $D
js "(()=>{const i=document.getElementById('scanFile');window.__f=null;i.addEventListener('change',()=>{window.__f=i.files[0]&&[i.files[0].size,i.files[0].type]},true);return i.getAttribute('capture')})()"
js "document.getElementById('scanFile').click(),1"; sleep 8; top; shot c1_opens; act
for t in "NEXT" "Next" "OK"; do tap "$t"; done; sleep 2
adb shell input keyevent 27; sleep 8; shot c2_taken; act; tapid "$C:id/done_button"; sleep 5; top; js "window.__f"; shot c3_back; adb shell ls -la $D
echo "== cancel"; js "window.__f=null,document.getElementById('scanFile').click(),1"; sleep 5; top; adb shell input keyevent 4; sleep 3; top; js "window.__f"
echo "== timer still fine"; js "window.__mfNative.rest.start(Date.now()+9000,true),1"; sleep 2; echo "left: $(pill 2)"; adb shell input keyevent 223; sleep 11; top; echo "left: $(pill 2) next: $(pill 1)"
echo "== errors"; adb logcat -d | grep -E "FATAL|E AndroidRuntime|FileChooser|Capacitor.*rror" | head
