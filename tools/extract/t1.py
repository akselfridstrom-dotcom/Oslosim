from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);load(pg);snap(pg,'a1.png');print(L[:6])
    pg.evaluate("document.getElementById('go').click()");load(pg);pg.evaluate("()=>{for(let i=0;i<40;i++)OSLO.tick(.05)}");snap(pg,'a2.png')
    pg.keyboard.press('Digit1');pg.evaluate("()=>{for(let i=0;i<110;i++)OSLO.tick(.033)}");print(pg.evaluate("[OSLO_RACE.S.mode,OSLO.pl.car&&OSLO.pl.car.ty]"))
    print(pg.evaluate("()=>go_(500)"));load(pg);snap(pg,'a3.png');r=run(pg);print('BIKE leg1',r);snap(pg,'a4.png');print(L[:8]);b.close()
