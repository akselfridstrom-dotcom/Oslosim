import sys;sys.path.insert(0,'/home/claude/city')
from rt2 import *
with sync_playwright() as p:
    b,pg,L=start(p);i,m=int(sys.argv[2]),sys.argv[1]
    pg.evaluate(f"()=>{{OSLO_RACE.S.full=false;OSLO_RACE.brief({i})}}");load(pg);pg.evaluate("()=>OSLO_RACE.count()");pg.evaluate("([m,f])=>{for(let i=0;i<110;i++)OSLO.tick(.033);arm(m,f)}",[m,False]);last=None;n=0
    for k in range(170):
        load(pg);r=pg.evaluate("()=>go2(150)")
        if r['mode']!='run':break
        q=(r['x'],r['y'])
        n=n+1 if last and abs(q[0]-last[0])+abs(q[1]-last[1])<9 else 0
        if n>=16:
            print(r,pg.evaluate("()=>{const p=OSLO.pl,w=OSLO.world,s=p.support();const W=[];w.walls(p.x,p.y,1.5,(a,b,c)=>W.push([+a.toFixed(2),+b.toFixed(2),+c.toFixed(2)]));return JSON.stringify({z:p.z,a:p.a,b:s.b&&[s.b.e.i,s.b.z,s.b.d,s.b.h],o:s.o&&[s.o.e.i,s.o.z,s.o.d,s.o.h,s.o.k],W,mat:w.mat(p.x,p.y),near:OSLO.city.bodies().filter(b=>!b.me&&Math.hypot(b.x-p.x,b.y-p.y)<6).map(b=>[b.ty,+(b.x-p.x).toFixed(1),+(b.y-p.y).toFixed(1),b.v])})}"));snap(pg,f'stk.png');break
        last=q
    print(r['clock']);b.close()
