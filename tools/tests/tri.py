import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    for x,y,z,t in((-480,350,1,0),(-480,350,1,1),(100,100,1.6,1),(-480,350,4,1),(-1100,700,1,1)):
        pg.evaluate(f"()=>{{const O=OSLO;O.pl.x={x};O.pl.y={y};O.st.free={{x:{x},y:{y}}};O.st.zoom={z};O.st.tilt={'true' if t else 'false'}}}")
        for i in range(3):load(pg)
        print(x,y,z,t,pg.evaluate("()=>{for(let i=0;i<60;i++)OSLO.tick(.05);OSLO.frame();return [Gfx.stats.tri/1e6,Gfx.stats.draw,OSLO.cam.h]}"))
    print(L);b.close()
