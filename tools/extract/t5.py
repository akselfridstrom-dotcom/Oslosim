from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("OSLO_RACE.brief(7)");load(pg);pg.keyboard.press('Digit3');pg.evaluate("()=>{for(let i=0;i<110;i++)OSLO.tick(.033)}")
    for i in range(43):
        load(pg);r=pg.evaluate("()=>{const r=go_(90);return [r.x,r.y,r.clock]}")
        if r[0]<475:break
    for i in range(24):
        print(pg.evaluate("""()=>{go_(8);const P=OSLO.pl,o=[];OSLO.city.scan(P.x,P.y,9,(e,i,t,d,x,y,z)=>o.push([e.i,e.k,e.f,+e.w.toFixed(1),+d.toFixed(1),+z.toFixed(1)]));return [Math.round(P.x),Math.round(P.y),+P.z.toFixed(1),P.on&&P.on.e.i,JSON.stringify(o)]}"""))
    b.close()
