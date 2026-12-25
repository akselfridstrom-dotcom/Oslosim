import sys;sys.path.insert(0,'/home/claude/city')
from rt2 import *
with sync_playwright() as p:
    b,pg,L=start(p);i,m=int(sys.argv[2]),sys.argv[1]
    pg.evaluate(f"()=>{{OSLO_RACE.S.full=false;OSLO_RACE.brief({i})}}");load(pg);pg.evaluate("()=>OSLO_RACE.count()");pg.evaluate("([m,f])=>{for(let i=0;i<110;i++)OSLO.tick(.033);arm(m,f)}",[m,False]);last=None;n=0
    for k in range(170):
        load(pg);r=pg.evaluate("()=>go2(150)")
        if r['mode']!='run':break
        q=(r['x'],r['y'])
        if last and abs(q[0]-last[0])+abs(q[1]-last[1])<12:
            n+=1;print(r['clock'],q,r['v'],r['uns'],pg.evaluate("()=>{const p=OSLO.pl;return [p.z.toFixed(2),!!p.on,p.on&&p.on.e.i,p.a.toFixed(2),OSLO.world.slope(p.x,p.y,p.a).toFixed(2),OSLO.world.mat(p.x,p.y)]}"))
            if n in(4,20):snap(pg,f'st{n}.png')
        last=q
    print(r);b.close()
