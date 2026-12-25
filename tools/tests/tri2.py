import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    for x,y,z,t in((540,-1270,1,1),(540,-1270,5,1),(-300,900,16,1),(-3500,6000,16,1),(-3500,6000,3,1)):
        pg.evaluate(f"()=>{{const O=OSLO;O.pl.x={x};O.pl.y={y};O.st.free={{x:{x},y:{y}}};O.st.zoom={z};O.st.tilt={'true' if t else 'false'}}}")
        for i in range(3):load(pg)
        t0=time.time()
        while pg.evaluate("()=>{OSLO.tick(.02);return OSLO.st.need}")>0 and time.time()-t0<60:time.sleep(.2)
        print(x,y,z,t,pg.evaluate("()=>{for(let i=0;i<60;i++)OSLO.tick(.05);OSLO.frame();return [Gfx.stats.tri/1e6,Gfx.stats.draw,OSLO.cam.h,OSLO.tiles.size]}"),round(time.time()-t0));
    snap(pg,'far.png');print(L);b.close()
