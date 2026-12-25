from rt import *
import sys
x,y,z,f=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';const O=OSLO;O.st.hold=false;O.pl.x={x};O.pl.y={y};O.st.free={{x:{x},y:{y}}};O.st.zoom={z};O.city.clear()}}")
    for i in range(5):load(pg)
    print(pg.evaluate(f"()=>{{for(let i=0;i<120;i++)OSLO.tick(.05);OSLO.hooks.k=0;const o=[];OSLO.world.walls({x},{y},4,(nx,ny,d)=>o.push([nx.toFixed(2),ny.toFixed(2),(4-d).toFixed(2)]));return [o,OSLO.world.mat({x},{y})]}}"))
    if len(sys.argv)>5:pg.evaluate(sys.argv[5])
    snap(pg,f);print(L[:3]);b.close()
