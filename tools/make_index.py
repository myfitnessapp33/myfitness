"""Build the PWA's index.html from the artifact's index.html (the app code itself is not touched).
   python3 make_index.py artifact.html out.html"""
import sys, re
src = open(sys.argv[1], encoding="utf-8").read()
def once(s, old, new):
    assert s.count(old) == 1, (old[:60], s.count(old)); return s.replace(old, new)
s = re.sub(r'<title>.*?</title>', '<title>My Fitness</title>', src, count=1)
s = re.sub(r'<meta name="claude:search"[^>]*>\n', '', s, count=1)
s = once(s, '<link rel="preconnect" href="https://fonts.googleapis.com">\n', '')
s = once(s, '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n', '')
s = re.sub(r'<link href="https://fonts.googleapis.com/css2[^>]*>\n', '', s, count=1)
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' https://apis.google.com; style-src 'self' 'unsafe-inline'; "
       "font-src 'self'; img-src 'self' data: blob: https://*.googleusercontent.com; "
       "connect-src 'self' https://firestore.googleapis.com https://identitytoolkit.googleapis.com https://securetoken.googleapis.com https://www.googleapis.com https://apis.google.com; "
       "frame-src https://my-fitness-adb15.firebaseapp.com https://accounts.google.com https://apis.google.com; "
       "worker-src 'self'; manifest-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'")
head = ('<meta http-equiv="Content-Security-Policy" content="%s">\n'
        '<meta name="referrer" content="strict-origin-when-cross-origin">\n'
        '<link rel="manifest" href="manifest.webmanifest">\n'
        '<meta name="theme-color" content="#eceff2" media="(prefers-color-scheme: light)">\n'
        '<meta name="theme-color" content="#0e1217" media="(prefers-color-scheme: dark)">\n'
        '<link rel="icon" href="icons/icon-192.png" sizes="192x192">\n'
        '<link rel="apple-touch-icon" href="icons/icon-180.png">\n'
        '<link rel="stylesheet" href="fonts.css">\n') % CSP
s = once(s, '<meta name="viewport" content="width=device-width, initial-scale=1">\n',
         '<meta name="viewport" content="width=device-width, initial-scale=1">\n' + head)
s = once(s, '\n<script>\n', '\n<script src="fb.js"></script>\n<script src="label-ocr.js"></script>\n<script src="adapter.js"></script>\n<script src="pwa.js"></script>\n<script>\n')
# Scan label: the reader's own warnings (label-ocr.js, note) are shown after "Check the numbers"
s = once(s, 'Tr(", give it a name and tap Save food.",", giv den et navn, og tryk på Gem fødevare."))', 'Tr(", give it a name and tap Save food.",", giv den et navn, og tryk på Gem fødevare.")+(d.note?" "+d.note:""))')
open(sys.argv[2], "w", encoding="utf-8").write(s)
print("ok", len(s))
