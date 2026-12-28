import json
I={f['id']:f for f in json.load(open('all.json'))}
DRY={'Tørrede bælgplanter','Korn og gryn','Mel og klid','Pastaprodukter'}
seen=set();names=set();out=[];rows=[]
# DTU has no raw chicken breast without skin: this one line is from USDA FoodData Central 171077 (SR Legacy)
out.append(["Kyllingebryst uden skind, rå","Chicken breast without skin, raw","kylling bryst brystfilet kyllingefilet inderfilet fillet",120,22.5,0,2.6,.72,0])
SEG=[]
# fast food and alcohol: starch and small sugars weren't all measured either, so carbohydrate by difference there too
DIF={'Fastfood og takeaway'};DIFID={1905,1907,1909,1910,213,903}
for l in open('picks.txt',encoding='utf-8'):
    if l[0]=='@':SEG.append(l[1:].rstrip('\n').split('|'));continue
    i,da,en,x,y=l.rstrip('\n').split('|');i=int(i);f=I[i]
    assert i not in seen,(i,da);seen.add(i)
    for n in(da,en):assert n not in names or da==en,n
    names|={da,en}
    p,c,k=f['p'],f['c'],f['kcal']
    # dry goods: analysed sugar + starch comes out too low (chickpeas 26 g), so use carbohydrate by difference, close to what packs say
    how='l'
    if f['g'] in DRY and 'kogt' not in f['da'] and i!=59 and abs(f['k0']-k)>10:p,c,k,how=f['p0'],f['c0'],f['k0'],'d'
    elif SEG[-1][0] in DIF or i in DIFID:p,c,k,how=f['p0'],f['c0'],f['k0'],'d'
    out.append([da,en,x,round(k),round(p,1),round(c,1),round(f['f'],1),float(y),len(SEG)-1])
    rows.append((i,f['g'],f['da'],da,en,round(k),round(p,1),round(c,1),round(f['f'],1),how))
for o in out:
    for j in(4,5,6,7):
        if o[j]==int(o[j]):o[j]=int(o[j])
json.dump({'seg':SEG,'foods':out},open('foods.json','w'),ensure_ascii=False)
print(len(out))
for r in rows:print(*r[2:],sep=' | ')

import re
for o in out:
    for n in(re.sub(r", råt?$","",o[0])+(", tilberedt (ca.)" if o[7] else ""),re.sub(", raw$","",o[1])+(", cooked (approx.)" if o[7] else "")):assert len(n)<=51,n
