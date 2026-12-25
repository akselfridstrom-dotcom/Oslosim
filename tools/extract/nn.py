from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';const O=OSLO;O.st.hold=false;O.pl.car=null;O.pl.x=40;O.pl.y=150;O.st.free={x:40,y:150};O.st.zoom=2.4;O.city.clear()}");
    for i in range(6):load(pg)
    print(pg.evaluate("""()=>{const O=OSLO,c=O.city;for(let i=0;i<4000;i++){O.tick(.05);for(const t of c.traffic)for(const k of['x','y','v','s','acc','a','v0','gap','stop','gv','ex','ey','ea','om'])if(Number.isNaN(t[k]))return{i,k,all:Object.fromEntries(Object.entries(t).filter(([a,b])=>typeof b!=='object')),n:t.n,sm:[...t.sm.slice(0,30)],T:[t.T.x.slice(0,20),t.T.y.slice(0,20),t.T.c.slice(0,20),t.T.end],lead:t.lead&&{ty:t.lead.ty,x:t.lead.x,v:t.lead.v,vx:t.lead.vx}}}return [c.traffic.length,c.traffic.map(t=>t.v)]}"""));print(L[:3]);b.close()
