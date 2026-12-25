from rt import *
with sync_playwright() as p:
    b,pg,L=start(p)
    pg.evaluate("OSLO_RACE.brief(7)");load(pg);pg.keyboard.press('Digit3');pg.evaluate("()=>{for(let i=0;i<110;i++)OSLO.tick(.033)}");print('car leg 8',run(pg))
    pg.evaluate("OSLO_RACE.brief(1)");load(pg);pg.keyboard.press('Digit3');pg.evaluate("()=>{for(let i=0;i<110;i++)OSLO.tick(.033)}");print('car leg 2',run(pg))
    # views: at the metro, choosing, riding, tram by night, map
    pg.evaluate("OSLO_RACE.brief(3)");load(pg);pg.keyboard.press('Digit2');pg.evaluate("()=>{for(let i=0;i<110;i++)OSLO.tick(.033)}")
    for i in range(12):load(pg);pg.evaluate("()=>go_(30)")
    pg.evaluate("()=>{OSLO.pl.x=-1967;OSLO.pl.y=2240;OSLO.pl.vx=OSLO.pl.vy=0;for(let i=0;i<60;i++)OSLO.tick(.033)}");load(pg);pg.keyboard.press('KeyR');pg.evaluate("()=>{for(let i=0;i<5;i++)OSLO.tick(.033)}");snap(pg,'v1.png')
    pg.keyboard.press('Digit1');pg.evaluate("()=>{for(let i=0;i<900&&!(OSLO.pl.ride&&OSLO.pl.ride.w&&OSLO.pl.ride.w.v>15);i++)OSLO.tick(.033);for(let i=0;i<60;i++)OSLO.tick(.033)}");load(pg);snap(pg,'v2.png')
    pg.evaluate("()=>{OSLO.act.map(true);OSLO.mapDraw()}");pg.screenshot(path='v3.png');pg.evaluate("OSLO.act.map(false)")
    pg.evaluate("()=>{OSLO.st.light=2;OSLO_RACE.brief(5)}");load(pg);pg.keyboard.press('Digit1');pg.evaluate("()=>{for(let i=0;i<110;i++)OSLO.tick(.033)}")
    for i in range(6):load(pg);pg.evaluate("()=>go_(60,{sprint:1})")
    load(pg);snap(pg,'v4.png');print(L[:5]);b.close()
