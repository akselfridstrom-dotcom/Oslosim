# drive with the autopilot; when stopped >25 s, explain the queue
from rt2 import *
i=int(sys.argv[1])
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate(f"()=>{{OSLO_RACE.S.full=false;OSLO_RACE.brief({i})}}");load(pg);pg.evaluate("()=>OSLO_RACE.count()");pg.evaluate("([m,f])=>{for(let i=0;i<110;i++)OSLO.tick(.033);arm(m,f)}",[sys.argv[2],False]);last=None;n=0
    for k in range(170):
        load(pg);r=pg.evaluate("()=>go2(150)")
        if r['mode']!='run':print(r);break
        q=(r['x']//12,r['y']//12);n=n+1 if q==last else 0;last=q
        if n==7:
            print(r);print('\n'.join(pg.evaluate("""()=>{const O=OSLO,c=O.city,pl=O.pl,nm=o=>o===pl||o===pl._b?'ME':o.nerve?'ped st'+o.st+' on'+o.on+' want'+o.want+' v'+Math.hypot(o.vx,o.vy).toFixed(1):o.l?o.l.m+o.l.r+' '+o.id%1e5:(o.ty+'#'+o.id+(o.T?'':' idle'));return [...c.traffic,...c.svc].filter(t=>Math.hypot(t.x-pl.x,t.y-pl.y)<75&&t.v<.5).sort((a,b)=>Math.hypot(a.x-pl.x,a.y-pl.y)-Math.hypot(b.x-pl.x,b.y-pl.y)).slice(0,26).map(t=>nm(t)+' w'+(t.wait|0)+' ('+((t.x-pl.x)|0)+','+((t.y-pl.y)|0)+') a'+(t.a*57|0)+' lead '+(t.lead?nm(t.lead):'-')+' gap '+(t.gap>1e8?'-':t.gap.toFixed(1))+' stop '+(t.stop>1e8?'-':t.stop.toFixed(1))+' '+t.why+' box'+t.box+' by '+(t.by?nm(t.by):'')+(t.w&&t.w.stop?' ATSTOP':'')).concat(['me a'+(pl.a*57|0)])}""")));snap(pg,'cw.png');break
    b.close()
