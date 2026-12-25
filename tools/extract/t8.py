from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("OSLO_RACE.brief(8)");load(pg);pg.keyboard.press('Digit1');pg.evaluate("()=>{for(let i=0;i<110;i++)OSLO.tick(.033)}")
    prev=[0,0];same=0
    for i in range(300):
        load(pg);r=pg.evaluate("()=>{const r=go_(60);return [r.x,r.y,r.v,r.clock,r.left,r.mode]}")
        same=same+1 if abs(r[0]-prev[0])+abs(r[1]-prev[1])<5 else 0;prev=r
        if same>5 or r[5]!='run':break
    print(r,pg.evaluate("()=>{const S=OSLO_RACE.S,P=OSLO.pl,q=S.route.p.filter(p=>Math.hypot(p[0]-P.x,p[1]-P.y)<45).map(p=>p.map(Math.round));const w=[];OSLO.world.walls(P.x,P.y,3,(x,y,d)=>w.push([+x.toFixed(2),+y.toFixed(2),+d.toFixed(2)]));return JSON.stringify([q,w])}"));pg.evaluate("OSLO.st.zoom=.8;for(let i=0;i<30;i++)OSLO.tick(.02)");snap(pg,'e.png');b.close()
