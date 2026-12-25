import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p,1100,720)
    pg.evaluate("()=>{OSLO_RACE.S.full=true;OSLO_RACE.brief(0)}");load(pg);pg.evaluate("()=>OSLO_RACE.count()");pg.evaluate("()=>{for(let i=0;i<150;i++)OSLO.tick(.033)}")
    # leg 1 starts at the Opera: put the player in a car over the fjord, still pressing the accelerator
    print(pg.evaluate("""()=>{const O=OSLO,p=O.pl,S=OSLO_RACE.S;p.x=120;p.y=-420;p.a=-1.6;p.car={ty:0,c:[.1,.2,.6],br:0};p.vx=0;p.vy=-12;K('KeyW',1);const o=[S.mode];let t=0;for(;t<8&&!(S.mode==='hurt'&&S.hurtT<=0);t+=.033)O.tick(.033);o.push(t.toFixed(1),S.mode,p.wet&&p.wet.d.toFixed(1),Math.hypot(p.vx,p.vy).toFixed(2));tap('KeyE');o.push(!!p.car,p.x.toFixed(0),p.y.toFixed(0));K('KeyW',0);return o}"""))
    snap(pg,'sr.png');print(pg.evaluate("()=>document.getElementById('card').innerText.replace(/\\s+/g,' ')"))
    pg.evaluate("()=>[...document.querySelectorAll('#card button')].find(b=>/Restart/.test(b.textContent)).click()")
    print('after restart',pg.evaluate("()=>{const O=OSLO,p=O.pl;for(let i=0;i<130;i++)O.tick(.033);const g=OSLO_RACE.LEG[0].s;return[OSLO_RACE.S.mode,p.wet,p.hurt,!!p.car,Math.hypot(p.x-g[0],p.y-g[1]).toFixed(1),O.world.waves.length]}"))
    # free roaming: back on the nearest street
    pg.evaluate("()=>{OSLO_RACE.toMenu();OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false;const p=OSLO.pl;p.reset();p.x=120;p.y=-420;p.car={ty:8,c:[.1,.2,.6],br:0}}")
    print('free',pg.evaluate("()=>{const O=OSLO,p=O.pl;for(let i=0;i<120;i++)O.tick(.033);const s=[p.wet&&1,p.hurt];for(let i=0;i<40;i++)O.tick(.033);return[s,p.wet,p.hurt,O.world.mat(p.x,p.y),p.on&&p.on.e.k]}"))
    # a parked car is pushed off the quay, and a wade through Spikersuppa
    print('loose car',pg.evaluate("()=>{const O=OSLO,C=O.city;C.idle.push({ty:1,c:[1,1,1],x:120,y:-420,z:0,a:0,v:0,vx:4,vy:0,om:.5,dyn:1,roll:0,pitch:0,br:0});const n=C.idle.length;const o=[];for(let i=0;i<170;i++){O.tick(.033);if(i%50===9)o.push([C.sunk.length,C.sunk[0]&&C.sunk[0].d.toFixed(1)])}return o}"))
    pg.evaluate("()=>{const O=OSLO;O.pl.reset();O.pl.x=-716;O.pl.y=428;O.pl.busy=0}");load(pg)
    print('Spikersuppa',pg.evaluate("()=>{const O=OSLO,p=O.pl;const o=[O.world.mat(p.x,p.y),O.world.pool(p.x,p.y)];K('KeyD',1);for(let i=0;i<60;i++)O.tick(.033);K('KeyD',0);return[...o,Math.hypot(p.vx,p.vy).toFixed(1),p.hurt,O.world.waves.length]}"))
    print(L[:3]);b.close()
