import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p,900,640);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false;const O=OSLO;O.pl.reset();O.pl.x=-1197;O.pl.y=0;O.pl.busy=1e9;O.st.zoom=.5;O.city.clear()}")
    for i in range(4):load(pg)
    print(pg.evaluate("()=>{const O=OSLO,W=O.world;return[[-1197,10],[-1197,-10],[-1197,-60],[-900,-600]].map(q=>[W.hg(...q),W.mat(...q),W.wet(...q),W.deep(...q)])}"))
    print(pg.evaluate("()=>{const W=OSLO.world;OSLO.pl.reset();OSLO.pl.x=-1197;OSLO.pl.y=-10;OSLO.pl.busy=1e9;W.wave(-1197,-10,1.4);for(let i=0;i<12;i++)OSLO.tick(.05);const g=OSLO.Gfx.gl;while(g.getError());OSLO.frame();return[W.waves,g.getError()]}"));pg.screenshot(path='lv.png');print(L);b.close()
