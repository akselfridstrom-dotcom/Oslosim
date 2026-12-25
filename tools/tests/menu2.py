from real import *
SZ=[(1280,800,0),(900,650,0),(390,844,1),(844,390,1)]
with sync_playwright() as p:
    for i,(w,h,ph) in enumerate(SZ):
        b,pg,L=go(p,w,h,bool(ph))
        if not i:pg.wait_for_timeout(600);pg.screenshot(path='/tmp/s_q9.png')
        ready(pg);pg.wait_for_timeout(600);snap(pg,f'/tmp/s_q{i}.png');o=[]
        M="()=>OSLO_RACE.S.mode"
        pg.click('#go');o.append(pg.evaluate("()=>[OSLO_RACE.S.mode,OSLO.pl.car,OSLO.st.hold]"));pg.evaluate("()=>OSLO_RACE.toMenu()")
        pg.click('#bRace');o.append(pg.evaluate("()=>[OSLO_RACE.S.mode,OSLO_RACE.S.leg,OSLO_RACE.S.full]"));pg.evaluate("()=>OSLO_RACE.toMenu()")
        pg.click('#bCour');o.append(pg.evaluate(M));pg.evaluate("()=>OSLO_RACE.toMenu()")
        # an unfinished race and other players bring up their extra buttons
        pg.evaluate("()=>{bResume.style.display=bLive.style.display='';bResume.textContent='Continue from leg 4'}");pg.evaluate("()=>{for(let i=0;i<30;i++)OSLO.tick(.03)}");pg.wait_for_timeout(700);pg.screenshot(path=f'/tmp/s_r{i}.png')
        print(w,h,o,L);b.close()
from PIL import Image
o=Image.new('RGB',(2000,1500));x=y=m=0
for k,i in [('q',0),('r',0),('q',9),('q',1),('r',1),('q',2),('r',2),('q',3)]:
    w,h,_=SZ[0 if i==9 else i];s=.6;im=Image.open(f'/tmp/s_{k}{i}.png').convert('RGB').resize((int(w*s),int(h*s)))
    if x+im.width>2000:x=0;y+=m+8;m=0
    o.paste(im,(x,y));x+=im.width+8;m=max(m,im.height)
o.crop((0,0,2000,y+m)).save('/tmp/pp.jpg')
