from rt import *
with sync_playwright() as p:
    b,pg,L=start(p)
    for i in range(10):
        pg.evaluate(f"OSLO_RACE.brief({i})");load(pg);pg.keyboard.press('Digit1');pg.evaluate("()=>{for(let i=0;i<110;i++)OSLO.tick(.033)}");r=run(pg,600,sprint=1);print('bike leg',i+1,r)
        if r['mode']!='done':print(pg.evaluate("()=>{const S=OSLO_RACE.S,P=OSLO.pl;return [S.route.p.slice(-6),S.offR,OSLO.world.mat(P.x,P.y),P.z,P.on&&P.on.z,OSLO_RACE.LEG[S.leg].e]}"));snap(pg,'e.png')
    print(L[:5]);b.close()
