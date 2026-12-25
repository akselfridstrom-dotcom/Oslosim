import sys;sys.path.insert(0,'/home/claude/city')
from rt import *

with sync_playwright() as p:
    b,pg,L=start(p)
    for x,y in [(-1513,2435),(26,-105),(-1513,2435),(-1851,641)]:
        pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false;const O=OSLO;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.busy=1e9;O.st.free={{x:{x},y:{y}}};O.st.zoom=2.2;O.city.clear();O.city.traffic=[];O.city.warm=false}}")
        for i in range(4):load(pg)
        print(pg.evaluate("""()=>{const O=OSLO,C=O.city,out=[];for(let i=0;i<6000&&out.length<8;i++){O.tick(.05);if(i%100)continue;for(const c of C.agents){if(!(c.wait>18)||Math.hypot(c.x-O.pl.x,c.y-O.pl.y)>200)continue;const o=c.lead;if(!o||c.gap>4||o.l||o.st!==undefined||!(o.gap>50)||hyp(o.vx||0,o.vy||0)>.3)continue;const J=q=>[CAR[q.ty].n,q.id,q.x.toFixed(1),q.y.toFixed(1),'v'+(q.v||0).toFixed(2),'v0 '+(q.v0||0).toFixed(1),'acc'+(q.acc||0).toFixed(1),'dyn'+q.dyn,'n'+q.n,'ex',(q.ex||0).toFixed(1),(q.ey||0).toFixed(1),'sh',(q.sh||0).toFixed(1),'tun'+q.tun,'rev'+q.rev,'went'+q.went,'w'+q.wait.toFixed(0),'quit'+q.quit,'last'+q.last,'s'+q.s.toFixed(1)+'/'+(q.T?q.T.end.toFixed(1):'noT'),'gap'+q.gap.toFixed(1).slice(0,5),'stop'+q.stop.toFixed(1).slice(0,5),q.why,'in',C.traffic.includes(q),C.idle.includes(q)].join(' ');out.push((i*.05).toFixed(0)+' '+J(c)+'\\n      '+J(o));break}}return out.join('\\n')}"""))
    b.close()
