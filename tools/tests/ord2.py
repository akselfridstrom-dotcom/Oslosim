from ord import *
with sync_playwright() as p:
    for i,(w,h,ph) in enumerate(SZ):
        b,pg,L=go(p,w,h,bool(ph));ready(pg);begin(pg);pg.wait_for_timeout(700);t0=pg.evaluate("()=>OSLO_RACE.Co.G.t");snap(pg,f'/tmp/s_o{i}a.png')
        pg.click('#jobs button.job >> nth=0');pg.click('#jobs button.job >> nth=1');a=pg.evaluate("()=>[OSLO_RACE.Co.G.jobs.length,OSLO_RACE.Co.G.open]")
        # set off: the list folds away
        pg.keyboard.down('KeyW');pg.evaluate("()=>{for(let i=0;i<40;i++)OSLO.tick(.033)}");c=pg.evaluate("()=>[OSLO_RACE.Co.G.open,jobs.style.display,jstrip.style.display]")
        pg.click('#jstrip');pg.evaluate("()=>{for(let i=0;i<40;i++)OSLO.tick(.033)}");d=pg.evaluate("()=>OSLO_RACE.Co.G.open");pg.click('.jhead button');e=pg.evaluate("()=>OSLO_RACE.Co.G.open");pg.keyboard.up('KeyW')
        pg.evaluate("()=>{const G=OSLO_RACE.Co.G,j=G.jobs[0];OSLO.pl.x=j.p.x;OSLO.pl.y=j.p.y;for(let i=0;i<60;i++)OSLO.tick(.033);const o=G.offers[0];if(o)OSLO_RACE.Co.take(o);G.open=false;for(let i=0;i<60;i++)OSLO.tick(.033)}");load(pg);pg.wait_for_timeout(900);snap(pg,f'/tmp/s_o{i}b.png')
        q=pg.evaluate("()=>{const r=jstrip.getBoundingClientRect(),x=innerWidth/2,y=innerHeight/2;return{strip:[r.left,r.top,r.right,r.bottom].map(Math.round),overPlayer:r.left<x+30&&r.right>x-30&&r.top<y+30&&r.bottom>y-30,hits:['mini','tools','rh','speed','stick','credit','street'].filter(i=>{const e=document.getElementById(i);if(!e)return 0;const s=e.getBoundingClientRect();return s.width&&s.left<r.right&&s.right>r.left&&s.top<r.bottom&&s.bottom>r.top})}}")
        print(w,h,'clock at start',t0,'took',a,'moving',c,'reopened while riding',d,'hide',e,q,L);b.close()
from PIL import Image
o=Image.new('RGB',(2000,2000));x=y=0;m=0
for i,(w,h,_) in enumerate(SZ):
  for k in 'ab':
    im=Image.open(f'/tmp/s_o{i}{k}.png').convert('RGB');s=.6;im=im.resize((int(w*s),int(h*s)))
    if x+im.width>2000:x=0;y+=m+8;m=0
    o.paste(im,(x,y));x+=im.width+8;m=max(m,im.height)
o.crop((0,0,2000,y+m)).save('/tmp/pp.jpg')
