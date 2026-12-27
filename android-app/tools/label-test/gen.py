import sys,json,io,numpy as np,cv2
sys.path.insert(0,"/home/claude/full/kit/tools")
from mfkit import launch, sync_playwright
rng=np.random.default_rng(7)
def r(n,*v,ind=0): return '<tr%s><td>%s</td>%s</tr>'%(' class=ind' if ind else '',n,''.join('<td>%s</td>'%x for x in v))
L=[
("standard","Næringsindhold pr. 100 g",None,[r("Energi","1550 kJ / 370 kcal"),r("Fedt","12 g"),r("heraf mættede fedtsyrer","2,1 g",ind=1),r("Kulhydrat","50 g"),r("heraf sukkerarter","5,0 g",ind=1),r("Kostfibre","6,0 g"),r("Protein","10 g"),r("Salt","1,2 g")],(370,10,50,12),""),
("twocol","Næringsindhold",["pr. 100 g","pr. portion (30 g)"],[r("Energi","1700 kJ / 405 kcal","510 kJ / 122 kcal"),r("Fedt","17 g","5,1 g"),r("heraf mættede fedtsyrer","6,8 g","2,0 g",ind=1),r("Kulhydrat","52 g","15,6 g"),r("heraf sukkerarter","24 g","7,2 g",ind=1),r("Protein","8,5 g","2,6 g"),r("Salt","0,45 g","0,14 g")],(405,8.5,52,17),""),
("uk","Nutrition Information",["Per 100g","Per bar (40g)"],[r("Energy","2100kJ<br>502kcal","840kJ<br>201kcal"),r("Fat","28g","11g"),r("of which saturates","10g","4.0g",ind=1),r("Carbohydrate","55g","22g"),r("of which sugars","30g","12g",ind=1),r("Fibre","3.1g","1.2g"),r("Protein","6.5g","2.6g"),r("Salt","0.30g","0.12g")],(502,6.5,55,28),""),
("skyr","Næringsindhold pr. 100 g",None,[r("Energi","263 kJ / 63 kcal"),r("Fedt","0,2 g"),r("- heraf mættede fedtsyrer","0,1 g"),r("Kulhydrat","4,0 g"),r("- heraf sukkerarter","4,0 g"),r("Protein","11 g"),r("Salt","0,1 g")],(63,11,4,0.2),"blue"),
("biscuit","Näringsvärde / Næringsindhold / Ravintosisältö",["100 g","1 stk (12,5 g)"],[r("Energi / Energia","2048 kJ<br>489 kcal","256 kJ<br>61 kcal"),r("Fett / Fedt / Rasva","22 g","2,8 g"),r("- varav mättat / heraf mættede fedtsyrer / josta tyydyttynyttä","11 g","1,4 g",ind=1),r("Kolhydrat / Kulhydrat / Hiilihydraatit","65 g","8,1 g"),r("- varav sockerarter / heraf sukkerarter / josta sokereita","31 g","3,9 g",ind=1),r("Protein / Proteiini","6,3 g","0,8 g"),r("Salt / Suola","0,75 g","0,09 g")],(489,6.3,65,22),"red"),
("kjkcal","Gennemsnitligt indhold pr. 100 g",None,[r("Energi kJ/kcal","1550/370"),r("Fedt","3,5 g"),r("- heraf mættede fedtsyrer","0,6 g"),r("Kulhydrat","68 g"),r("- heraf sukkerarter","2,0 g"),r("Kostfibre","7,0 g"),r("Protein","12 g"),r("Salt","0,02 g")],(370,12,68,3.5),""),
]
COL={"":("#fbfaf6","#111"),"blue":("#1d4f9e","#fff"),"red":("#b3202a","#fff")}
def html(l):
    n,t,c,rows,_,k=l;bg,fg=COL[k]
    h="<tr><th></th>%s</tr>"%"".join("<th>%s</th>"%x for x in c) if c else ""
    return """<!doctype html><meta charset=utf-8><style>body{margin:0;background:#8d8574}.w{padding:46px;display:inline-block}.l{background:%s;color:%s;padding:18px 20px;font:15px Arial,'Liberation Sans'}h3{margin:0 0 6px;font-size:17px}table{border-collapse:collapse;min-width:330px}td,th{border-top:1px solid %s;padding:3px 8px;text-align:left}td+td,th+th{text-align:right}.ind td:first-child{padding-left:20px}</style><div class=w><div class=l><h3>%s</h3><table>%s%s</table></div></div>"""%(bg,fg,fg,t,h,"".join(rows))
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
    if v=="tilt":return noise(rot(f,11),4)
    if v=="curved":return noise(warp(f,lambda x,y,w,h:(w/2+np.arcsin(np.clip((x-w/2)/(w*.56),-1,1))*w*.44,y+((x-w/2)/w)**2*h*.22)),4)
    if v=="wrinkle":
        g=warp(f,lambda x,y,w,h:(x+6*np.sin(y/h*17+x/w*5),y+9*np.sin(x/w*13+y/h*6)+5*np.sin(x/w*31)))
        y,x=np.mgrid[0:h,0:w];m=np.clip(np.sin(x/w*21+y/h*9),0,1)**14*.55+np.clip(np.sin(x/w*8-y/h*15),0,1)**20*.5
        return noise(add(g,m,1),5)
    if v=="shine":return noise(add(rot(f,2),blob(h,w,.62,.45,.16,.5,.5),.8),4)       # bright, text still faintly there
    if v=="burnt":return noise(np.clip(add(f,blob(h,w,.8,.5,.22,.16,.2),1)*1.25+10,0,255),3)  # numbers wiped out
    if v=="dim":
        s=np.linspace(.75,.2,w)[None,:,None];return noise(f*s,9)
    if v=="small":
        k=cv2.resize(f,(int(w*.36),int(h*.36)),interpolation=cv2.INTER_AREA);return noise(cv2.copyMakeBorder(k,150,150,150,150,cv2.BORDER_CONSTANT,value=(90,100,110)),4)
V=["clean","photo","tilt","curved","wrinkle","shine","burnt","dim","small"];T={}
with sync_playwright() as pw:
    b=launch(pw);p=b.new_context(viewport={"width":1000,"height":900},device_scale_factor=3).new_page()
    for l in L:
        p.set_content(html(l));im=cv2.imdecode(np.frombuffer(p.locator(".w").screenshot(),np.uint8),1)
        for v in V:
            n=l[0]+"-"+v;cv2.imwrite("img/%s.jpg"%n,var(im,v).astype(np.uint8),[1,82]);T[n]=l[4]
    b.close()
json.dump(T,open("img/truth.json","w"))
