from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);print(pg.evaluate("""()=>{const c=OSLO.city;const t=performance.now();c.signals();const t1=performance.now();c.flow();return[c.sig.length,c.sig.reduce((a,s)=>a+s.I.length,0),t1-t,performance.now()-t1,c.sig.filter(s=>Math.hypot(s.x-322,s.y+180)<90).map(s=>[s.x|0,s.y|0,s.I.map(v=>[v.x|0,v.y|0,v.ph,v.a*57|0])])]}"""));print(L[:3]);b.close()
