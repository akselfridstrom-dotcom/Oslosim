from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("OSLO_RACE.brief(8)");load(pg);pg.keyboard.press('Digit4');pg.evaluate("()=>{for(let i=0;i<110;i++)OSLO.tick(.033)}")
    for i in range(14):
        load(pg);r=pg.evaluate("""()=>{const S=OSLO_RACE.S,pl=OSLO.pl,e=OSLO_RACE.LEG[8].e,k=[...e];e[0]=563.5;e[1]=-1369;OSLO_RACE.plan();S.rt=1e9;const L=S.route.L;e[0]=k[0];e[1]=k[1];go_(60);return [Math.round(pl.x),Math.round(pl.y),+pl.z.toFixed(1),Math.round(L),OSLO.world.mat(pl.x,pl.y),S.route.p.slice(0,4).map(p=>p.map(Math.round))]}""");print(r)
    snap(pg,'e.png');print(L[:4]);b.close()
