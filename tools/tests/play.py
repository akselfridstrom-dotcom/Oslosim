import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
# play.py prefix 'x,y,zoom[,flags]' : the real player camera, not the free one
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    for n,a in enumerate(sys.argv[2:]):
        v=a.split(',');x,y,z=map(float,v[:3]);o=v[3:]
        pg.evaluate(f"()=>{{const O=OSLO;O.pl.reset();O.pl.place({x},{y});O.st.free=null;O.st.zoom={z};O.st.light={2 if 'night' in o else 1 if 'dusk' in o else 0};O.st.snow={'true' if 'snow' in o else 'false'};O.st.tilt={'true' if 'tilt' in o else 'false'};O.city.clear()}}")
        for i in range(4):load(pg)
        pg.evaluate("()=>{for(let i=0;i<120;i++)OSLO.tick(.05)}");snap(pg,f'{sys.argv[1]}{n}.png')
    print(L[:3]);b.close()
