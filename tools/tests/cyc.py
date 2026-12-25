import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
P=[('Bygdoy alle',-1851,641),('Operagata',26,-105),('Henrik Ibsens gate',-1208,520),('Kirkeveien',-1513,2435),('Majorstuen',-2005,2201),('Stortingsgata',-116,-56),('Suhms gate',-3219,2600)]
if len(sys.argv)>1:P=[P[int(i)] for i in sys.argv[1]]
SEC=int(sys.argv[2]) if len(sys.argv)>2 else 300
with sync_playwright() as p:
    b,pg,L=start(p)
    for n,x,y in P:
        pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false;const O=OSLO;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.busy=1e9;O.st.free={{x:{x},y:{y}}};O.st.zoom=2.2;O.dbg=null;O.city.clear();O.city.traffic=[];O.city.warm=false}}")
        for i in range(4):load(pg)
        r=pg.evaluate("""(SEC)=>{const O=OSLO,C=O.city,seen={},nm=o=>!o?'null':o===O.pl?'PLAYER':o.l?o.l.M.n+o.l.r+'#'+o.id%1000:o.T?CAR[o.ty].n+'#'+o.id:o.st!==undefined?'person':'idle '+(CAR[o.ty]||{}).n;let tot=0,st=0,mx=0;
          const root=c=>{const P=[];let q=c;while(q&&P.length<30){const k=P.findIndex(a=>a[0]===q);if(k>=0)return{cyc:P.slice(k)};let nx=null,ty='';if(q.wait===undefined||!q.sm)return{end:q,p:P};if(q.why==='red'){return{end:'red',p:P}}if(q.stop<=q.gap&&q.stop<2){if(q.hold&&!q.why.startsWith('box')){nx=q.by;ty='yield'}else if(q.why.startsWith('box')){nx=q.lead||q.by;ty=q.why.slice(0,30)}else if(q.why==='zebra')return{end:'zebra',p:P};else{nx=q.lead||q.by;ty='stop'+(q.w&&q.w.stop?' atstop':'')}}else if(q.gap<4){nx=q.lead;ty='gap'+q.gap.toFixed(1)}else return{end:'free '+(q.l?'late v'+q.v:'')+' gap'+q.gap.toFixed(1).slice(0,5)+' stop'+q.stop.toFixed(1).slice(0,5),p:P};P.push([q,ty]);q=nx}return{end:'long',p:P}};
          for(let i=0;i<SEC*20;i++){O.tick(.05);if(i%20)continue;for(const c of C.agents){const X=c.x,Y=c.y;if(X===undefined||Math.hypot(X-O.pl.x,Y-O.pl.y)>220)continue;tot++;if(c.wait>mx)mx=c.wait;if(c.wait>45)st++;if(c.wait>30){const r=root(c);const k=r.cyc?'CYCLE '+r.cyc.map(a=>nm(a[0])).sort().join(' '):'END '+(typeof r.end==='string'?r.end.replace(/[\\d.]+/g,'')+nm(r.p.length?r.p[r.p.length-1][0]:c):nm(r.end));
            if(!seen[k])seen[k]=[0,r.cyc?r.cyc.map(a=>nm(a[0])+' ('+Math.round(a[0].x)+','+Math.round(a[0].y)+') w'+a[0].wait.toFixed(0)+' '+a[1]).join(' -> '):(r.p.slice(-3).map(a=>nm(a[0])+' ('+Math.round(a[0].x)+','+Math.round(a[0].y)+') w'+a[0].wait.toFixed(0)+' '+a[1]).join(' -> ')+' => '+(typeof r.end==='string'?r.end:nm(r.end)+(r.end?' ('+Math.round(r.end.x)+','+Math.round(r.end.y)+')'+(r.end.v||0).toFixed(1)+(r.end.st!==undefined?' st'+r.end.st+' want'+r.end.want+' on'+r.end.on+' jam'+(r.end.jam||0).toFixed(1)+' v'+Math.hypot(r.end.vx,r.end.vy).toFixed(1):''):'')))];seen[k][0]++}}}return[tot,st,mx,Object.values(seen).sort((a,b)=>b[0]-a[0]).slice(0,12)]}""",SEC)
        print('##',n,'samples',r[0],'>45s',round(r[1]/r[0],3),'longest',round(r[2]));[print('   ',q[0],q[1][:420]) for q in r[3]];sys.stdout.flush()
    b.close()
