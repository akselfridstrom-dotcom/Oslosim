import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
x,y=map(int,sys.argv[1:3])
with sync_playwright() as p:
    b,pg,L=start(p)
    pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false;const O=OSLO;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.busy=1e9;O.st.free={{x:{x},y:{y}}};O.st.zoom=2.2;O.city.clear();O.city.traffic=[];O.city.warm=false}}")
    for i in range(4):load(pg)
    print(pg.evaluate("""()=>{const O=OSLO,C=O.city,H=new Map(),out=[];for(let i=0;i<8000;i++){O.tick(.05);if(i%20)continue;for(const c of C.traffic){if(Math.hypot(c.x-O.pl.x,c.y-O.pl.y)>200)continue;let h=H.get(c.id);if(!h)H.set(c.id,h=[]);const w=c.why||(c.gap<4?'lead':c.hold?'hold':'-');const l=h[h.length-1];let sg=-1;if(w==='red'){for(const g of c.T.seg){const q=C.gate.get(g.e.i*2+(g.d<0?1:0));if(q){sg=q[0]+'/'+q[1];break}}}const k=w.split(' ')[0]+(sg!==-1?sg:'');if(l&&l[0]===k&&Math.hypot(l[3]-c.x,l[4]-c.y)<6)l[2]++;else h.push([k,Math.round(i*.05),1,c.x,c.y])}}
      const A=[...H].map(([id,h])=>[id,h,h.filter(q=>q[0]!=='lead'&&q[0]!=='-').reduce((a,q)=>a+q[2],0)]).sort((a,b)=>b[2]-a[2]).slice(0,6);return A.map(([id,h])=>id+': '+h.filter(q=>q[2]>2).slice(-14).map(q=>q[0]+'@'+q[1]+'+'+q[2]+'('+q[3].toFixed(0)+','+q[4].toFixed(0)+')').join(' ')).join('\\n')}"""))
    b.close()
