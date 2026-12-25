import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
# run at a place, then describe everything around a stuck vehicle and photograph it
x,y,sec,wait=[float(v) for v in sys.argv[1:5]]
with sync_playwright() as p:
    b,pg,L=start(p)
    pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false;const O=OSLO;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.busy=1e9;O.st.free={{x:{x},y:{y}}};O.st.zoom=1.6;O.city.clear();O.city.traffic=[];O.city.warm=false}}")
    for i in range(4):load(pg)
    print(pg.evaluate("""([sec,W])=>{const O=OSLO,C=O.city,p=O.pl;let S=null,t=0;for(;t<sec*20&&!S;t++){O.tick(.05);if(t%20===0)S=C.agents.find(c=>c.wait>W&&c.why!=='red'&&Math.hypot(c.x-p.x,c.y-p.y)<60)}if(!S)return'nothing stuck';
      const nm=o=>!o?'-':o===p?'ME':o.l?o.l.M.n+o.l.r:o.st!==undefined?'ped':(CAR[o.ty]||{}).n+(o.id||''),F=q=>nm(q)+' '+q.x.toFixed(1)+','+q.y.toFixed(1)+' a'+((q.a||0)*57.3).toFixed(0)+(q.wait!==undefined?' w'+q.wait.toFixed(0)+' gap'+q.gap.toFixed(1).slice(0,5)+' stop'+q.stop.toFixed(1).slice(0,5)+' '+q.why+(q.hold?' by '+nm(q.by):'')+' lead '+nm(q.lead)+' tries'+(q.tries||0)+' rev'+(q.rev||0).toFixed(1)+' dyn'+(q.dyn||0)+' sh'+(q.sh||0).toFixed(1):'')+(q.st!==undefined?' st'+q.st+' v'+Math.hypot(q.vx,q.vy).toFixed(2)+' want'+q.want+' on'+q.on+' jam'+(q.jam||0).toFixed(1)+' s'+q.s.toFixed(1)+'/'+q.p.L.toFixed(1)+' o'+q.o.toFixed(1)+' sg'+(q.sg||'-'):'');
      window.SX=S.x;window.SY=S.y;const o=['t'+t/20,'STUCK '+F(S)];for(const c of C.agents)if(c!==S&&Math.hypot(c.x-S.x,c.y-S.y)<24)o.push(F(c));for(const c of C.idle)if(c.ty<8&&Math.hypot(c.x-S.x,c.y-S.y)<18)o.push('idle '+F(c));for(const c of C.peds)if(Math.hypot(c.x-S.x,c.y-S.y)<8)o.push(F(c));
      // two seconds later
      for(let i=0;i<40;i++)O.tick(.05);o.push('--- 2 s later');for(const c of C.peds)if(Math.hypot(c.x-S.x,c.y-S.y)<8)o.push(F(c));O.st.free={x:S.x,y:S.y};O.st.zoom=.7;for(let i=0;i<20;i++)O.tick(.02);return o.join('\\n')}""",[sec,wait]))
    snap(pg,'spot.png');b.close()
