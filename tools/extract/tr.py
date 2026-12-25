from rt import *
import sys
x,y,ida,idb,t0,t1=[float(v) for v in sys.argv[1:7]]
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';const O=OSLO;O.st.hold=false;O.pl.car=null;O.pl.busy=1e9;O.pl.x={x};O.pl.y={y};O.st.free={{x:{x},y:{y}}};O.st.zoom=2.4;O.city.clear()}}");
    for i in range(6):load(pg)
    for r in pg.evaluate("""([a,b,t0,t1])=>{const O=OSLO,c=O.city,o=[];while(c.t<t1){O.tick(.05);if(c.t<t0||Math.round(c.t*20)%10)continue;const f=id=>{const q=c.svc.find(s=>s.id===id);return q?[q.l.m+q.l.r,'v',q.v.toFixed(1),'s',q.s.toFixed(1),'x',q.x.toFixed(1),q.y.toFixed(1),'a',(q.a*57|0),'gap',q.gap>1e8?'-':q.gap.toFixed(1),'stop',q.stop>1e8?'-':q.stop.toFixed(1),q.why,'lead',q.lead&&q.lead.id,'late',O.bus.late(q.l,q.k).toFixed(1),'wv',q.w.v.toFixed(1),q.w.stop,'n',q.n].join(' '):'-'};const A=c.svc.find(s=>s.id===a),B=c.svc.find(s=>s.id===b);let h='';if(A&&B)A.mods.forEach((m,i)=>B.mods.forEach((n,j)=>{const q=touch2({...m,ty:A.ty},{...n,ty:B.ty});if(q)h+=' HIT'+i+j+' '+q.d.toFixed(2)}));o.push(c.t.toFixed(1)+' | '+f(a)+' | '+f(b)+h)}return o}""",[ida,idb,t0,t1]):print(r)
    b.close()
