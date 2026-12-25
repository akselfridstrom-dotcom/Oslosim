from rt2 import *
i=int(sys.argv[1]);n=int(sys.argv[2])
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate(f"()=>{{OSLO_RACE.S.full=false;OSLO_RACE.brief({i})}}");load(pg);pg.evaluate("()=>OSLO_RACE.count()");pg.evaluate("([m,f])=>{for(let i=0;i<110;i++)OSLO.tick(.033);arm(m,f)}",[sys.argv[3],False]);lu=0
    for k in range(n):
        load(pg);r=pg.evaluate("()=>go2(150)");
        if r['uns']!=lu or r['mode']!='run':
            lu=r['uns'];print(r, pg.evaluate("()=>{const pl=OSLO.pl,o=[];OSLO.world.parked(pl.x,pl.y,6,(t,i,c)=>o.push(['parked',+(c.x-pl.x).toFixed(1),+(c.y-pl.y).toFixed(1)]));for(const c of [...OSLO.city.idle,...OSLO.city.traffic])if(Math.hypot(c.x-pl.x,c.y-pl.y)<8)o.push([c.T?'traf':'idle',c.ty,+(c.x-pl.x).toFixed(1),+(c.y-pl.y).toFixed(1),+(c.a-pl.a).toFixed(2),c.v]);o.push(OSLO.city.svc.filter(o=>o.wait>3||o.mods.some(m=>Math.hypot(m.x-pl.x,m.y-pl.y)<14)).map(o=>o.l.m+o.l.r+' '+o.id+' w'+(o.wait|0)+' v'+o.v.toFixed(1)+' '+(o.x|0)+','+(o.y|0)+' lead '+(o.lead?(o.lead===pl._b?'ME':o.lead.st!==undefined&&o.lead.nerve?'ped':o.lead.l?o.lead.l.r+' '+o.lead.id:o.lead.ty+'#'+o.lead.id+(o.lead.T?' w'+(o.lead.wait|0):' idle')):'-')+' gap '+o.gap+' stop '+o.stop+' by '+(o.by&&(o.by.id))+' '+o.w.stop));return [pl.a.toFixed(2),pl.steer.toFixed(2),o]}"))
            if lu>int(sys.argv[4]):break
    snap(pg,'a2.png');b.close()
