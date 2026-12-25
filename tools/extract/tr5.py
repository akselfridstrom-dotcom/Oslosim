from rt2 import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO_RACE.S.full=false;OSLO_RACE.brief(4)}");load(pg);pg.evaluate("()=>OSLO_RACE.count()");pg.evaluate("([m,f])=>{for(let i=0;i<110;i++)OSLO.tick(.033);arm(m,f)}",['bike',False])
    for k in range(int(sys.argv[1])):
        load(pg);pg.evaluate("()=>go2(60)")
    print(pg.evaluate("()=>{const o=[];for(let i=0;i<12;i++){go2(15);const pl=OSLO.pl;o.push([pl.x.toFixed(1),pl.y.toFixed(1),pl.z.toFixed(1),pl.on&&pl.on.e.k+'/'+(+pl.on.z).toFixed(1),OSLO.world.mat(pl.x,pl.y),A.off.toFixed(1),A.pw,A.s2].join(' '))}return o.concat([JSON.stringify([A.t,A.rt&&A.rt.p.slice(0,12).map(p=>p.map(v=>+v.toFixed(0)))])])}"));snap(pg,'z1.png');b.close()
