from rt2 import *
def bring(pg):pg.evaluate("()=>{OSLO.mapDraw()}")
with sync_playwright() as p:
    b,pg,L=start(p)
    snap(pg,'u0.png')
    pg.evaluate("OSLO_RACE.brief(1)");load(pg);pg.evaluate("()=>{for(let i=0;i<40;i++)OSLO.tick(.05)}");time.sleep(.7);snap(pg,'u1.png')
    pg.keyboard.press('KeyM');time.sleep(.2)
    for x,y in [(900,330),(820,300),(640,330),(560,420),(420,360)]:pg.mouse.click(x,y)
    # drag no. 3, remove no. 2, insert between
    pg.mouse.move(640,330);pg.mouse.down();pg.mouse.move(650,360,steps=4);pg.mouse.up();pg.mouse.click(820,300)
    print('waypoints',pg.evaluate("OSLO_RACE.S.wp.length"));bring(pg);pg.screenshot(path='u2.png')
    pg.click('#bClose');print(pg.evaluate("document.getElementById('card').innerText"));pg.keyboard.press('Enter');pg.evaluate("()=>{for(let i=0;i<115;i++)OSLO.tick(.033);arm('scooter')}")
    for _ in range(40):
        load(pg);r=pg.evaluate("()=>go2(60)")
        if r['took']:break
    pg.evaluate("()=>go2(120)");load(pg);time.sleep(.6);snap(pg,'u3.png')
    pg.evaluate("()=>{K('KeyW',1);const q=OSLO.pl;for(let i=0;i<600&&OSLO_RACE.S.mode==='run';i++)OSLO.tick(.033);K('KeyW',0);}");load(pg);print(pg.evaluate("[OSLO_RACE.S.mode,JSON.stringify(OSLO.pl.hurt)]"))
    if pg.evaluate("OSLO_RACE.S.mode")=='run':pg.evaluate("OSLO.pl.injure('You rode into a wall',20)")
    pg.evaluate("()=>{for(let i=0;i<20;i++)OSLO.tick(.033)}");snap(pg,'u4.png');pg.evaluate("()=>{for(let i=0;i<60;i++)OSLO.tick(.033)}");time.sleep(.5);snap(pg,'u5.png')
    print(L[:4]);b.close()
