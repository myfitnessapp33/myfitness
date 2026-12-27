"""Bottom bar, menu, favourites (27 Dec 2026).  python3 nav_test.py /path/index.html"""
import sys
from mfkit import *
html=sys.argv[1];res=[]
def ck(n,ok,d=''):res.append(bool(ok));print(('PASS ' if ok else 'FAIL ')+n+('' if ok else '  -> %s'%(d,)))
bar=lambda p:p.eval_on_selector_all('#navBar [data-nav]','e=>e.filter(x=>x.offsetParent!==null||x.getClientRects().length).map(x=>x.dataset.nav)')
cards=lambda p:p.eval_on_selector_all('#home .pill','e=>e.filter(x=>x.getClientRects().length).map(x=>x.dataset.go)')
menu=lambda p:p.eval_on_selector_all('#mnBody [data-nav]','e=>e.map(x=>x.dataset.nav)')
cur=lambda p:p.eval_on_selector_all('#navBar [aria-current]','e=>e.map(x=>x.dataset.nav)')
def sett(p):p.dispatch_event('[data-go="data"]','click');p.wait_for_timeout(200)
def st(p,k,v):p.click('[data-sets="%s"][data-v="%s"]'%(k,v));p.wait_for_timeout(150)
opened=lambda p:p.evaluate("document.querySelector('#mnDlg').open")
with sync_playwright() as pw:
    b=launch(pw)
    for lang in('en','da'):
        en=lang=='en';S=Store(seed_docs());c,p,e=open_device(b,html,S,lang=lang);p.on('pageerror',lambda x:print('STACK',x.stack[:500]));c2,q,e2=open_device(b,html,S,lang=lang)
        ck(lang+': bar starts with Home, three favourites, Menu',bar(p)==['home','train','food','day','menu'],bar(p))
        ck(lang+': no cards beside the Today card',cards(p)==[] and p.is_visible('#todayCard'),cards(p));ck(lang+': Home is marked',cur(p)==['home'])
        p.click('#navBar [data-nav=train]');ck(lang+': one tap to Training',p.is_visible('#paneLog') and cur(p)==['train'])
        p.click('#navBar [data-nav=food]');ck(lang+': one tap from Training to Food',p.is_visible('#paneLib') and not p.is_visible('#paneLog') and cur(p)==['food'])
        p.click('#navBar [data-nav=menu]');ck(lang+': the menu holds the rest',opened(p) and menu(p)==['run','week','prog','guide','data'],menu(p))
        p.wait_for_timeout(300);bx=p.locator('#mnDlg').bounding_box();ck(lang+': it comes from below',abs(bx['y']+bx['height']-915)<2 and bx['width']>400,bx)
        p.mouse.click(200,60);p.wait_for_timeout(100);ck(lang+': a tap beside it closes it',not opened(p) and p.is_visible('#paneLib'))
        p.click('#navBar [data-nav=menu]');p.keyboard.press('Escape');p.wait_for_timeout(100);ck(lang+': Escape closes it',not opened(p))
        p.click('#navBar [data-nav=menu]');p.click('#mnBody [data-nav=run]');p.wait_for_timeout(100);ck(lang+': Running opens, Menu is marked',p.is_visible('#paneRun') and cur(p)==['menu'] and not opened(p),cur(p))
        p.click('#navBar [data-nav=home]');ck(lang+': back home',p.is_visible('#todayCard') and cur(p)==['home'])
        sett(p);st(p,'run','fav');m=p.inner_text('#setSecMsg');ck(lang+': a fourth favourite is refused, with a reason next to it',('three favourites' in m or 'tre favoritter' in m) and bar(p)==['home','train','food','day','menu'] and p.evaluate("document.querySelector('#setSecMsg').previousElementSibling.querySelector('[data-sets]').dataset.sets")=='run',m)
        st(p,'day','menu');ck(lang+': the reason goes away',p.inner_text('#setSecMsg')=='' );st(p,'run','fav');ck(lang+': swapped',bar(p)==['home','train','run','food','menu'],bar(p))
        st(p,'food','off');ck(lang+': Off takes it out of the bar',bar(p)==['home','train','run','menu']);p.click('#navBar [data-nav=menu]');ck(lang+': and out of the menu','food' not in menu(p) and 'day' in menu(p),menu(p));p.keyboard.press('Escape')
        ck(lang+': Training has no Off',p.locator('[data-sets="train"]').count()==2)
        p.click('#setBar');p.wait_for_timeout(1500);ck(lang+': saved',S.docs['prefs'].get('bar') is False and S.docs['prefs']['fav']==['train','run'] and S.docs['prefs']['off']==['food'] and S.docs['prefs']['stepGoal']==10000,S.docs['prefs'])
        ck(lang+': bar off: gone, icon there',bar(p)==[] and p.is_visible('#mnSec'));q.wait_for_timeout(1200);ck(lang+': the other device follows',bar(q)==[] and q.is_visible('#mnTop') and cards(q)==['train','run'],(bar(q),cards(q)))
        p.click('#mnSec');p.wait_for_timeout(300);bx=p.locator('#mnDlg').bounding_box();ck(lang+': the menu comes from the side, with everything',menu(p)==['home','train','run','day','week','prog','guide','data'] and bx['x']==0 and bx['height']==915 and bx['width']<340,(menu(p),bx))
        p.click('#mnBody [data-nav=home]');ck(lang+': home with cards',cards(p)==['train','run'] and p.is_visible('#mnTop'));p.click('[data-go=train]');ck(lang+': a card opens',p.is_visible('#paneLog'))
        p.reload();p.wait_for_selector('#home');ck(lang+': no flash of the bar after a reload',bar(p)==[]);p.wait_for_timeout(1500);ck(lang+': still so after loading',bar(p)==[] and cards(p)==['train','run'])
        sett(p);p.click('#setBar');st(p,'food','menu');p.click('#navBar [data-nav=menu]');ck(lang+': switch back, choices kept',bar(p)==['home','train','run','menu'] and 'food' in menu(p));p.keyboard.press('Escape')
        # keyboard: the viewport gets lower while a field has the focus
        p.click('#navBar [data-nav=train]');p.focus('#logDate' if p.query_selector('#logDate') else 'input:visible');p.set_viewport_size({'width':412,'height':560});p.wait_for_timeout(200);ck(lang+': the bar hides behind the keyboard',not p.is_visible('#navBar'))
        p.evaluate("document.activeElement.blur()");p.set_viewport_size({'width':412,'height':915});p.wait_for_timeout(300);ck(lang+': and comes back',p.is_visible('#navBar'))
        # nothing hides behind the bar at the end of a page
        for s in('train','food','day','run','week','prog','guide','data'):
            p.dispatch_event('[data-go="%s"]'%s,'click');p.wait_for_timeout(150);p.evaluate("scrollTo(0,1e6)");p.wait_for_timeout(60)
            y=p.evaluate("()=>{const t=document.querySelector('#navBar').getBoundingClientRect().top;return Math.max(...[...document.querySelectorAll('.wrap .panel,.wrap button')].filter(x=>!x.closest('#navBar,dialog')&&x.checkVisibility({contentVisibilityAuto:true})&&!x.closest('details:not([open])')).map(x=>x.getBoundingClientRect()).filter(r=>r.height).map(r=>r.bottom))-t}");ck(f'{lang}: {s} ends above the bar',y<=0,y)
        ck(lang+': no errors',not e+e2,e+e2)
        for w in(320,360,412,900):
            p.set_viewport_size({'width':w,'height':800});p.wait_for_timeout(150);o=overflow(p);cutt=p.eval_on_selector_all('#navBar span','e=>e.filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.textContent)');ck(f'{lang}: fits {w}',o<=0 and not cutt,(o,cutt))
        c.close();c2.close()
    # before the data has loaded: the bar at once, never the old cards
    for lang in('en','da'):
        c,p,e=open_device(b,html,Store(seed_docs()),lang=lang,wait=False,pre="window.__MF_HANG=1;");
        first=p.evaluate("()=>[[...document.querySelectorAll('#navBar [data-nav]')].filter(x=>x.getClientRects().length).length,[...document.querySelectorAll('#home .pill')].filter(x=>x.getClientRects().length).length]");ck(lang+': bar from the first moment, no old cards',first==[5,0],first)
        p.wait_for_timeout(1500);p.click('#navBar [data-nav=menu]');ck(lang+': back closes the menu',p.evaluate("__mfBack()") and not opened(p));p.click('#navBar [data-nav=food]');ck(lang+': back goes home, then leaves',p.evaluate("[__mfBack(),document.body.dataset.view,__mfBack()]")==[True,'home',False],e);c.close()
    d=seed_docs();d['prefs'].update(off=['food','week'],fav=['x','day','train','run','guide'],bar='no');c,p,e=open_device(b,html,Store(d));ck('odd saved values: at most three, known ones',bar(p)==['home','train','run','day','menu'],bar(p))
    d=seed_docs();d['prefs'].update(off=['food','week','day','run','prog','guide']);[d.pop(k) for k in list(d) if k.startswith(('food_','day_','s_','runs','foodplan'))];c,p,e=open_device(b,html,Store(d));ck('home is never empty',cards(p)==['train'] or p.is_visible('#todayCard'),cards(p))
    p.click('#navBar [data-nav=menu]');ck('only Settings left in the menu',menu(p)==['data']);b.close()
print('%d/%d passed'%(sum(res),len(res)));sys.exit(not all(res))
