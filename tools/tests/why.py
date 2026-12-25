import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
P=[('Henrik Ibsens gate',-1208,520),('Bygdoy alle',-1851,641),('Operagata',26,-105),('Majorstuen',-2005,2201),('Kirkeveien',-1513,2435)]
if len(sys.argv)>1:P=[P[int(i)] for i in sys.argv[1]]
with sync_playwright() as p:
    b,pg,L=start(p)
    for n,x,y in P:
        pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false;const O=OSLO;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.busy=1e9;O.st.free={{x:{x},y:{y}}};O.st.zoom=2.2;O.city.clear();O.city.traffic=[];O.city.warm=false}}")
        for i in range(4):load(pg)
        r=pg.evaluate("""()=>{const O=OSLO,out={},nm=o=>!o?null:o===O.pl?'PLAYER':o.l?o.l.M.n+o.l.r+'#'+o.id%1000:o.T?CAR[o.ty].n+'#'+o.id:o.st!==undefined?'person':'parked/idle '+(CAR[o.ty]||{}).n;let tot=0,st=0;for(let i=0;i<7200;i++){O.tick(.05);if(i%20)continue;for(const c of O.city.agents){const X=c.T?c.x:c.mods&&c.mods[0].x,Y=c.T?c.y:c.mods&&c.mods[0].y;if(X===undefined||Math.hypot(X-O.pl.x,Y-O.pl.y)>220)continue;tot++;if(c.wait>30){st++;const id=nm(c);
          const L=c.lead,B=c.by;const free=!(L&&L.wait>5&&c.gap<4);if(free){const k=id;if(!out[k])out[k]=[Math.round(X),Math.round(Y),+c.wait.toFixed(0),c.why||'',c.hold?'hold by '+nm(B)+(B&&B.wait?' w'+B.wait.toFixed(0):''):'','lead '+nm(L)+(L&&L.wait?' w'+L.wait.toFixed(0):'')+' gap'+(c.gap<1e8?c.gap.toFixed(1):'-'),'stop'+(c.stop<1e8?c.stop.toFixed(1):'-'),c.box?'box':''].join(' ')}}}}return[tot,st,Object.entries(out).slice(0,14)]}""")
        print(n,r[0],'stuck',round(r[1]/r[0],3));[print('   ',*q) for q in r[2]]
    b.close()
