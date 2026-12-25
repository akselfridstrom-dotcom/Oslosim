from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("OSLO_RACE.brief(7)");load(pg);pg.keyboard.press('Digit3');pg.evaluate("()=>{for(let i=0;i<110;i++)OSLO.tick(.033)}")
    prev=None;same=0
    for i in range(120):
        load(pg);r=pg.evaluate("()=>{const r=go_(90);return [r.x,r.y,r.v,r.clock,r.left,r.car,r.mode,Math.round(OSLO_RACE.S.route?OSLO_RACE.S.route.L:0)]}")
        if prev and abs(r[0]-prev[0])+abs(r[1]-prev[1])<4:same+=1
        else:same=0
        prev=r
        if i%6==0:print(r)
        if same>4 or r[6]!='run':print(r);break
    snap(pg,'e.png');print(L[:4]);b.close()
