from rt import *
import sys
x,y,secs=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3])
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';const O=OSLO;O.st.hold=false;O.pl.car=null;O.pl.busy=1e9;O.pl.x={x};O.pl.y={y};O.st.free={{x:{x},y:{y}}};O.st.zoom=2.4;O.city.clear()}}");
    for i in range(6):load(pg)
    r=pg.evaluate("""secs=>{const O=OSLO,c=O.city,o={};const seen={};for(let i=0;i<secs*20;i++){O.tick(.05);for(const s of c.svc){const k=s.id;if(!seen[k])seen[k]=c.t.toFixed(1)}
     for(let i=0;i<c.svc.length;i++)for(let j=i+1;j<c.svc.length;j++){const A=c.svc[i],B=c.svc[j];for(const m of A.mods)for(const n of B.mods){if(!!m.tun!==!!n.tun||m.tun||Math.abs(m.x-n.x)>20||Math.abs(m.y-n.y)>20||Math.abs(m.z-n.z)>2.5)continue;const h=touch2({...m,ty:A.ty},{...n,ty:B.ty});if(h&&h.d>.17){const k=A.l.m+A.l.r+'>'+A.l.to+' '+A.id+' | '+B.l.m+B.l.r+'>'+B.l.to+' '+B.id;const q=o[k]||(o[k]={n:0,t0:c.t.toFixed(1),born:[seen[A.id],seen[B.id]],d:h.d.toFixed(2),da:(wrap(m.a-n.a)*57|0),st:[A.w.stop,B.w.stop,A.v.toFixed(1),B.v.toFixed(1)],gap:[A.gap,B.gap,A.stop,B.stop].map(v=>v>1e8?'-':v.toFixed(1)).join(' '),mi:[A.mods.indexOf(m),B.mods.indexOf(n)],at:[m.x|0,m.y|0],nx:A.l.st[A.w.i].n});q.n+=.05}}}}return o}""",secs)
    for k,v in r.items():print(k,{**v,'n':round(v['n'],1)})
    print(L[:3]);b.close()
