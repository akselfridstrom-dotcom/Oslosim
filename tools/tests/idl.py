import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p)
    for x,y in[(-1513,2435),(-3219,2600),(-1851,641)]:
      for t in range(2):
        pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false;const O=OSLO;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.busy=1e9;O.st.free={{x:{x},y:{y}}};O.st.zoom=2.2;O.city.clear();O.city.traffic=[];O.city.warm=false}}")
        for i in range(4):load(pg)
        print(x,y,pg.evaluate("""()=>{const O=OSLO,C=O.city,out=[],seen=new Set();for(let i=0;i<4000&&out.length<6;i++){O.tick(.05);if(i%20)continue;for(const c of C.agents){const o=c.lead;if(!(c.wait>14)||!o||c.gap>4||!C.idle.includes(o)||seen.has(o))continue;seen.add(o);const n=C.near(o.x,o.y,9,e=>C.open(e)),q=n&&C.at(n.e,n.s);out.push([(i*.05).toFixed(0),CAR[c.ty].n,'w'+c.wait.toFixed(0),'gap'+c.gap.toFixed(1),'idle',CAR[o.ty].n,o.x.toFixed(1),o.y.toFixed(1),'a',(o.a*57.3).toFixed(0),'dyn'+o.dyn,'v',Math.hypot(o.vx,o.vy).toFixed(3),'om',(o.om||0).toFixed(3),'last'+o.last,'res',C.resume({...o},O.pl),n?['edge',n.e.k,n.e.n,'d'+n.d.toFixed(1),'h',(Math.atan2(q.dy,q.dx)*57.3).toFixed(0),'f'+n.e.f].join(' '):'none'].join(' '))}}return out.join('\\n   ')}"""))
    b.close()
