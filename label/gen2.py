import sys,json,io,numpy as np,cv2
sys.path.insert(0,"/home/claude/full/kit/tools")
from mfkit import launch, sync_playwright
rng=np.random.default_rng(99)
def r(n,*v,ind=0): return '<tr%s><td>%s</td>%s</tr>'%(' class=ind' if ind else '',n,''.join('<td>%s</td>'%x for x in v))
L=[
("oats","NÆRINGSINDHOLD PR. 100 G",None,[r("Energi","1577 kJ (375 kcal)"),r("Fedt","6,9 g"),r("heraf mættede fedtsyrer","1,3 g",ind=1),r("Kulhydrat","59 g"),r("heraf sukkerarter","0,9 g",ind=1),r("Kostfibre","11 g"),r("Protein","13 g"),r("Salt","<0,01 g")],(375,13,59,6.9),""),
("bar","Nutrition / Næringsindhold",["Pr. bar (55 g)","Pr. 100 g"],[r("Energi","858 kJ / 205 kcal","1560 kJ / 373 kcal"),r("Fedt","7,7 g","14 g"),r("- heraf mættede fedtsyrer","4,2 g","7,6 g",ind=1),r("Kulhydrat","18 g","33 g"),r("- heraf sukkerarter","1,9 g","3,5 g",ind=1),r("Protein","20 g","36 g"),r("Salt","0,3 g","0,55 g")],(373,36,33,14),"blue"),
("chips","Næringsindhold",["100 g","25 g","%RI*"],[r("Energi","2196 kJ<br>526 kcal","549 kJ<br>132 kcal","7 %"),r("Fedt","31 g","7,8 g","11 %"),r("heraf mættede fedtsyrer","2,6 g","0,7 g","4 %",ind=1),r("Kulhydrat","54 g","14 g","5 %"),r("heraf sukkerarter","2,8 g","0,7 g","1 %",ind=1),r("Kostfibre","4,4 g","1,1 g",""),r("Protein","5,7 g","1,4 g","3 %"),r("Salt","1,3 g","0,3 g","5 %")],(526,5.7,54,31),"red"),
("choc","Nährwerte / Næringsindhold / Næringsinnhold",["je / pr. 100 g"],[r("Brennwert / Energi","2252 kJ<br>539 kcal"),r("Fett / Fedt","31 g"),r("davon gesättigte Fettsäuren /<br>heraf mættede fedtsyrer","19 g",ind=1),r("Kohlenhydrate /<br>Kulhydrat / Karbohydrat","57 g"),r("davon Zucker / heraf sukkerarter","56 g",ind=1),r("Eiweiß / Protein","7,3 g"),r("Salz / Salt","0,24 g")],(539,7.3,57,31),"dark"),
("ham","Næringsindhold pr. 100 g:",None,[r("Energi:","439 kJ/104 kcal"),r("Fedt:","2,5 g"),r("Heraf mættede fedtsyrer:","0,9 g"),r("Kulhydrat:","1,1 g"),r("Heraf sukkerarter:","0,8 g"),r("Protein:","19,3 g"),r("Salt:","2,1 g")],(104,19.3,1.1,2.5),""),
("milk","Næringsindhold pr. 100 ml",None,[r("Energi","199 kJ / 47 kcal"),r("Fedt","1,5 g"),r("heraf mættede fedtsyrer","1,0 g",ind=1),r("Kulhydrat","4,7 g"),r("heraf sukkerarter","4,7 g",ind=1),r("Protein","3,5 g"),r("Salt","0,10 g")],(47,3.5,4.7,1.5),""),
]
COL={"":("#fbfaf6","#111"),"blue":("#1d4f9e","#fff"),"red":("#b3202a","#fff"),"dark":("#3a2218","#e9c98a")}
def html(l):
    n,t,c,rows,_,k=l;bg,fg=COL[k]
    h="<tr><th></th>%s</tr>"%"".join("<th>%s</th>"%x for x in c) if c else ""
    return """<!doctype html><meta charset=utf-8><style>body{margin:0;background:#8d8574}.w{padding:46px;display:inline-block}.l{background:%s;color:%s;padding:18px 20px;font:14px 'Liberation Sans Narrow','DejaVu Sans Condensed',sans-serif}h3{margin:0 0 6px;font-size:17px}table{border-collapse:collapse;min-width:330px}td,th{border-top:1px solid %s;padding:3px 8px;text-align:left}td+td,th+th{text-align:right}.ind td:first-child{padding-left:20px}</style><div class=w><div class=l><h3>%s</h3><table>%s%s</table></div></div>"""%(bg,fg,fg,t,h,"".join(rows))
def warp(im,f):
    h,w=im.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32);mx,my=f(x,y,w,h)
    return cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def rot(im,a):
    h,w=im.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),a,1);return cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def add(im,mask,s): return np.clip(im+(255-im)*(mask*s)[...,None],0,255)
def blob(h,w,cx,cy,sx,sy,a):
    y,x=np.mgrid[0:h,0:w];x=x/w-cx;y=y/h-cy;c,s=np.cos(a),np.sin(a);u=(x*c+y*s)/sx;v=(-x*s+y*c)/sy;return np.exp(-(u*u+v*v))
def noise(im,s): return np.clip(im+rng.normal(0,s,im.shape),0,255)
def var(im,v):
    h,w=im.shape[:2];f=im.astype(np.float32)
    if v=="clean":return f
    if v=="photo":return noise(cv2.GaussianBlur(rot(f,-3),(0,0),1.6),5)
    if v=="tilt":return noise(rot(f,-14),4)
    if v=="turned":return noise(np.rot90(rot(f,4)).copy(),4)
    if v=="curved":return noise(warp(f,lambda x,y,w,h:(w/2+np.arcsin(np.clip((x-w/2)/(w*.56),-1,1))*w*.44,y+((x-w/2)/w)**2*h*-.26)),4)
    if v=="wrinkle":
        g=warp(f,lambda x,y,w,h:(x+6*np.sin(y/h*11+x/w*5),y+9*np.sin(x/w*19+y/h*6)+5*np.sin(x/w*31)))
        y,x=np.mgrid[0:h,0:w];m=np.clip(np.sin(x/w*21+y/h*9),0,1)**14*.55+np.clip(np.sin(x/w*8-y/h*15),0,1)**20*.5
        return noise(add(g,m,1),5)
    if v=="shine":return noise(add(rot(f,2),blob(h,w,.7,.6,.2,.45,-.4),.8),4)       # bright, text still faintly there
    if v=="burnt":return noise(np.clip(add(f,blob(h,w,.72,.72,.2,.14,-.3),1)*1.25+10,0,255),3)  # numbers wiped out
    if v=="dim":
        s=np.linspace(.75,.2,w)[None,:,None];return noise(f*s,9)
    if v=="small":
        k=cv2.resize(f,(int(w*.36),int(h*.36)),interpolation=cv2.INTER_AREA);return noise(cv2.copyMakeBorder(k,150,150,150,150,cv2.BORDER_CONSTANT,value=(90,100,110)),4)
V=["photo","tilt","turned","curved","wrinkle","shine","burnt","dim","small"];T={}
with sync_playwright() as pw:
    b=launch(pw);p=b.new_context(viewport={"width":1000,"height":900},device_scale_factor=3).new_page()
    for l in L:
        p.set_content(html(l));im=cv2.imdecode(np.frombuffer(p.locator(".w").screenshot(),np.uint8),1)
        for v in V:
            n=l[0]+"-"+v;cv2.imwrite("img2/%s.jpg"%n,var(im,v).astype(np.uint8),[1,82]);T[n]=l[4]
    b.close()
json.dump(T,open("img2/truth.json","w"))
