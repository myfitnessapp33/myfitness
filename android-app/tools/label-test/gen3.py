import sys,json,io,numpy as np,cv2
sys.path.insert(0,"/home/claude/full/kit/tools")
from mfkit import launch, sync_playwright
rng=np.random.default_rng(2026)
def r(n,*v,ind=0): return '<tr%s><td>%s</td>%s</tr>'%(' class=ind' if ind else '',n,''.join('<td>%s</td>'%x for x in v))
L=[
("rye","Næringsindhold pr. 100 g",None,[r("Energi","898 kJ / 214 kcal"),r("Fedt","3,8 g"),r("Heraf mættede fedtsyrer","0,6 g"),r("Kulhydrat","33 g"),r("Heraf sukkerarter","2,7 g"),r("Kostfibre","9,2 g"),r("Protein","7,4 g"),r("Salt","1,1 g")],(214,7.4,33,3.8),""),
("cheese","Næringsdeklaration / Näringsdeklaration",["100 g"],[r("Energi","1461 kJ<br>352 kcal"),r("Fedt / Fett","27 g"),r("heraf mættede fedtsyrer / varav mättat fett","17 g",ind=1),r("Kulhydrat / Kolhydrat","0 g"),r("heraf sukkerarter / varav sockerarter","0 g",ind=1),r("Protein","27 g"),r("Salt","1,6 g")],(352,27,0,27),"blue"),
("cookie","Nutrition declaration",["per 100 g","per biscuit (17 g)"],[r("Energy","2010 kJ / 480 kcal","342 kJ / 82 kcal"),r("Fat","21 g","3,6 g"),r("of which saturates","9,8 g","1,7 g",ind=1),r("Carbohydrate","66 g","11 g"),r("of which sugars","29 g","4,9 g",ind=1),r("Fibre","2,4 g","0,4 g"),r("Protein","5,9 g","1,0 g"),r("Salt","0,62 g","0,11 g")],(480,5.9,66,21),"red"),
("nuts","NÆRINGSINDHOLD",["Pr. portion 30 g","Pr. 100 g"],[r("ENERGI","769 kJ/186 kcal","2563 kJ/619 kcal"),r("FEDT","16 g","53 g"),r("HERAF MÆTTEDE FEDTSYRER","1,8 g","6,1 g",ind=1),r("KULHYDRAT","2,9 g","9,8 g"),r("HERAF SUKKERARTER","1,3 g","4,4 g",ind=1),r("PROTEIN","6,3 g","21 g"),r("SALT","0,01 g","0,03 g")],(619,21,9.8,53),"dark"),
("fish","Gennemsnitlig næringsværdi pr. 100 g",None,[r("Energi (kJ/kcal)","733/175"),r("Fedt (g)","8,6"),r("heraf mættede fedtsyrer (g)","1,5",ind=1),r("Kulhydrat (g)","4,2"),r("heraf sukkerarter (g)","3,9",ind=1),r("Protein (g)","20"),r("Salt (g)","0,9")],(175,20,4.2,8.6),""),
("yog","Næringsindhold pr. 100 g / Nutritional value per 100 g",None,[r("Energi / Energy","356 kJ / 85 kcal"),r("Fedt / Fat","3,1 g"),r("heraf mættede fedtsyrer / of which saturates","2,0 g",ind=1),r("Kulhydrat / Carbohydrate","10,4 g"),r("heraf sukkerarter / of which sugars","9,6 g",ind=1),r("Protein","3,8 g"),r("Salt","0,13 g")],(85,3.8,10.4,3.1),"blue"),
]
COL={"":("#fbfaf6","#111"),"blue":("#1d4f9e","#fff"),"red":("#b3202a","#fff"),"dark":("#3a2218","#e9c98a")}
def html(l):
    n,t,c,rows,_,k=l;bg,fg=COL[k]
    h="<tr><th></th>%s</tr>"%"".join("<th>%s</th>"%x for x in c) if c else ""
    return """<!doctype html><meta charset=utf-8><style>body{margin:0;background:#8d8574}.w{padding:46px;display:inline-block}.l{background:%s;color:%s;padding:18px 20px;font:15px 'DejaVu Sans',sans-serif}h3{margin:0 0 6px;font-size:17px}table{border-collapse:collapse;min-width:330px}td,th{border-top:1px solid %s;padding:3px 8px;text-align:left}td+td,th+th{text-align:right}.ind td:first-child{padding-left:20px}</style><div class=w><div class=l><h3>%s</h3><table>%s%s</table></div></div>"""%(bg,fg,fg,t,h,"".join(rows))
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
    if v=="tilt":return noise(rot(f,9),4)
    if v=="turned":return noise(np.rot90(rot(f,4)).copy(),4)
    if v=="curved":return noise(warp(f,lambda x,y,w,h:(w/2+np.arcsin(np.clip((x-w/2)/(w*.56),-1,1))*w*.44,y+((x-w/2)/w)**2*h*.24)),4)
    if v=="wrinkle":
        g=warp(f,lambda x,y,w,h:(x+6*np.sin(y/h*14+x/w*5),y+9*np.sin(x/w*16+y/h*6)+5*np.sin(x/w*31)))
        y,x=np.mgrid[0:h,0:w];m=np.clip(np.sin(x/w*21+y/h*9),0,1)**14*.55+np.clip(np.sin(x/w*8-y/h*15),0,1)**20*.5
        return noise(add(g,m,1),5)
    if v=="shine":return noise(add(rot(f,2),blob(h,w,.75,.5,.18,.5,.3),.8),4)       # bright, text still faintly there
    if v=="burnt":return noise(np.clip(add(f,blob(h,w,.85,.42,.2,.13,.1),1)*1.25+10,0,255),3)  # numbers wiped out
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
            n=l[0]+"-"+v;cv2.imwrite("img3/%s.jpg"%n,var(im,v).astype(np.uint8),[1,82]);T[n]=l[4]
    b.close()
json.dump(T,open("img3/truth.json","w"))
