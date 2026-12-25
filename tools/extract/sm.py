# snapshot of a place after n seconds
from rt import *
import sys
x,y,secs,X,Y,z=[float(v) for v in sys.argv[1:7]]
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';const O=OSLO;O.st.hold=false;O.pl.car=null;O.pl.busy=1e9;O.pl.x={x};O.pl.y={y};O.st.free={{x:{x},y:{y}}};O.st.zoom=2.4;O.city.clear()}}");
    for i in range(6):load(pg)
    pg.evaluate("s=>{for(let i=0;i<s*20;i++)OSLO.tick(.05)}",secs)
    pg.evaluate(f"()=>{{OSLO.st.free={{x:{X},y:{Y}}};OSLO.st.zoom={z};OSLO.pl.busy=0;OSLO.tick(.001);OSLO.pl.busy=1e9}}");load(pg)
    snap(pg,sys.argv[7]);b.close()
