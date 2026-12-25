import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);x,y=-1851,641
    pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false;const O=OSLO;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.busy=1e9;O.st.free={{x:{x},y:{y}}};O.st.zoom=2.2;O.city.clear();O.city.traffic=[];O.city.warm=false}}")
    for i in range(4):load(pg)
    print(pg.evaluate("""()=>{const O=OSLO,C=O.city,out=[];let t0=0;for(let i=0;i<6000&&out.length<14;i++){O.tick(.05);if(i%40)continue;const c=C.agents.find(c=>c.l&&c.ty===5&&(c.wait>20||c===O.dbg));if(!c)continue;O.dbg=c;const o=c.lead;out.push([(i*.05).toFixed(1),'tram',c.x.toFixed(1),c.y.toFixed(1),'v'+c.v.toFixed(1),'w'+c.wait.toFixed(0),'gap'+(c.gap<1e8?c.gap.toFixed(1):'-'),'stop'+(c.stop<1e8?c.stop.toFixed(1):'-'),'|',o&&o.T?['car',o.id,o.x.toFixed(1),o.y.toFixed(1),(o.a*57.3).toFixed(0),'s'+o.s.toFixed(1),'rev'+(o.rev||0).toFixed(1),'went'+(o.went||0).toFixed(1),'w'+o.wait.toFixed(0),'gap'+(o.gap<1e8?o.gap.toFixed(1):'-'),'stop'+(o.stop<1e8?o.stop.toFixed(1):'-'),o.why,'let',o.let===c,'tries',o.tries||0].join(' '):o&&o.ty].join(' '))}return out.join('\\n')}"""))
    b.close()
