import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p)
    print(pg.evaluate("""()=>{const C=OSLO.city,E=C.R.E;let n=0,dead=0,l7=0,near=[];for(const e of E){for(const d of[1,-1]){if(d<0&&e.f&1)continue;if(!C.open(e)||e.k>6||!C.go[e.i*2+(d<0?1:0)])continue;n++;const N=C.next(e,d,0,6,0);if(!N)dead++;const M=C.open(e,7)&&!C.next(e,d,0,6,7);if(M)l7++;if(!N||M){const q=C.at(e,d>0?e.L:0);const v=d>0?e.b:e.a;for(const[a,x,y]of[['Operagata',26,-105],['Bygdoy',-1851,641],['Ibsen',-1208,520],['Kirke',-1513,2435],['Maj',-2005,2201]])if(Math.hypot(q.x-x,q.y-y)<220)near.push([a,!N?'dead':'lorry',q.x.toFixed(0),q.y.toFixed(0),'k'+e.k,'w'+e.w.toFixed(1),e.n,'| '+C.adj[v].filter(f=>f!==e).map(f=>'k'+f.k+' w'+f.w.toFixed(1)+' f'+f.f+(C.open(f)?' open':'')+(C.go[f.i*2]?' g':'')+(C.go[f.i*2+1]?' h':'')+' '+((f.a===v)?'out':'in')).join('; ')].join(' '))}}}return n+' dead '+dead+' lorry '+l7+'\\n'+near.join('\\n')}"""))
    b.close()
