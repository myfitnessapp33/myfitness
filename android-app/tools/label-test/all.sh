cd /home/claude/lab
for x in "merged img" "merged img2" "merged3 img3"; do set -- $x; node offscore.js $1.json re.json; python3 - $2 <<'P'
import json,score,sys
o=json.load(open('re.json'));f=sys.argv[1];score.T=json.load(open(f'{f}/truth.json'));score.score(o,f)
bad=lambda n,t:any(o[n].get(k) is None or abs(o[n][k]-b)>(.051 if k!='kcal' else b*.02) for k,b in zip(score.K,t))
print("  no warning though wrong:",[n for n,t in score.T.items() if not o[n].get('note') and bad(n,t)]," warning though right:",[n for n,t in score.T.items() if o[n].get('note') and not bad(n,t)])
P
done
