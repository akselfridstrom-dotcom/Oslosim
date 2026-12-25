from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';const O=OSLO;O.st.hold=false;O.pl.busy=1e9;O.pl.x=40;O.pl.y=150;O.st.free={x:40,y:150};O.st.zoom=2.4;O.city.clear()}")
    for i in range(5):load(pg)
    pg.evaluate("()=>{for(let i=0;i<400;i++)OSLO.tick(.0167)}")
    print(pg.evaluate("""()=>{const c=OSLO.city,T={},W=(o,n)=>{const f=o[n].bind(o);o[n]=(...a)=>{const t=performance.now();const r=f(...a);T[n]=(T[n]||0)+performance.now()-t;return r}};for(const n of['sample','plan','watch','drive','people','contacts','gather','step','roadAt','rail'])W(c,n);W(OSLO.bus,'step');const t0=performance.now();let mx=0;for(let i=0;i<600;i++){const t=performance.now();OSLO.tick(.0167);mx=Math.max(mx,performance.now()-t)}T.total=performance.now()-t0;T.max=mx;for(const k in T)T[k]=+(k==='max'?T[k]:T[k]/600).toFixed(3);return [T,c.agents.length,c.peds.length,c.bodies().length]}"""));b.close()
