"""Android icons: the web app's barbell (icon.py) on another background, so the two apps can be told apart.
python3 android_icon.py <res folder> <background> <bar colour>"""
import cairocffi as cairo, math, sys, os
from PIL import Image
def rr(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2)
    c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def hexc(h): h=h.lstrip("#"); return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def draw(size,sc,bg,bar):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,size,size);c=cairo.Context(s);k=size/512
    c.set_source_rgb(*hexc(bg));c.paint();c.translate(size/2,size/2);c.scale(k*sc,k*sc)
    c.set_source_rgb(*hexc(bar));rr(c,-200,-11,400,22,11);c.fill()
    for sx in(-1,1):rr(c,sx*118-9,-30,18,60,6);c.fill()
    for sx in(-1,1):
        x=sx*130
        for col,w,h in(("#d6342f",46,210),("#e0a800",40,160),("#1f9d57",32,112)):
            c.set_source_rgb(*hexc(col));rr(c,x if sx>0 else x-w,-h/2,w,h,10);c.fill();x+=sx*(w+6)
    s.write_to_png('/tmp/_i.png');return Image.open('/tmp/_i.png').convert('RGB')
if __name__=='__main__':
    res,bg,bar=sys.argv[1:4]
    for d,n in(('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)):
        p=f'{res}/mipmap-{d}/'
        draw(n*9//4,.575,bg,bar).save(p+'ic_launcher_foreground.png')
        for f in('ic_launcher','ic_launcher_round'):draw(n,.70,bg,bar).save(p+f+'.png')
    open(f'{res}/values/ic_launcher_background.xml','w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">%s</color>\n</resources>\n'%bg.upper())
