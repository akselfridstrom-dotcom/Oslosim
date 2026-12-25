from real import *
def scene(p,w,h,ph,t):
    b,pg,L=go(p,w,h,ph);ready(pg);snap(pg,f'/tmp/s_{t}0.png');pg.evaluate("()=>document.getElementById('bCour').click()");pg.wait_for_function("()=>OSLO_RACE.Co.P",polling=100);load(pg);pg.evaluate("()=>{for(let i=0;i<20;i++)OSLO.tick(.03)}");snap(pg,f'/tmp/s_{t}1.png')
    pg.keyboard.press('Enter');pg.evaluate("()=>{for(let i=0;i<115;i++)OSLO.tick(.033)}");load(pg);snap(pg,f'/tmp/s_{t}2.png')
    pg.evaluate("()=>{const C=OSLO_RACE.Co;C.take(C.G.offers[0]);C.take(C.G.offers[1]);const j=C.G.jobs[0];OSLO.pl.x=j.p.x;OSLO.pl.y=j.p.y;for(let i=0;i<30;i++)OSLO.tick(.033)}");load(pg);snap(pg,f'/tmp/s_{t}3.png')
    pg.evaluate("()=>{OSLO.act.map(true);OSLO.mapDraw()}");pg.screenshot(path=f'/tmp/s_{t}4.png');pg.mouse.click(w/2,h*.6);print('wp',pg.evaluate("()=>OSLO_RACE.S.wp.length"));pg.evaluate("()=>OSLO.act.map(false)")
    print('drop',pg.evaluate("()=>{const G=OSLO_RACE.Co.G,j=G.jobs.find(j=>j.st==='go');OSLO.pl.x=j.d.x;OSLO.pl.y=j.d.y;for(let i=0;i<20;i++)OSLO.tick(.033);return[G.pay,G.done.length,G.jobs.length,G.offers.length]}"))
    # a fall costs what is in the box, and the player gets up again
    print('fall',pg.evaluate("()=>{const G=OSLO_RACE.Co.G,pl=OSLO.pl,j=G.jobs[0];pl.x=j.p.x;pl.y=j.p.y;for(let i=0;i<20;i++)OSLO.tick(.033);const a=G.jobs.map(j=>j.st);pl.injure('You hit a wall',20);for(let i=0;i<120;i++)OSLO.tick(.033);return[a,G.jobs.length,G.lost,pl.hurt,OSLO_RACE.S.mode,document.getElementById('toast').textContent]}"))
    # cars and trams are not for couriers
    print('car',pg.evaluate("()=>{const pl=OSLO.pl;let c=null;OSLO.world.parked(pl.x,pl.y,400,(t,i,q)=>{c=c||q});if(!c)return'none near';pl.x=c.x+1.6;pl.y=c.y;OSLO.tick(.01);OSLO.act.use();return[pl.car,document.getElementById('toast').textContent]}"))
    pg.evaluate("()=>{OSLO_RACE.Co.G.t=.5;for(let i=0;i<40;i++)OSLO.tick(.033)}");snap(pg,f'/tmp/s_{t}5.png');print(pg.evaluate("()=>[OSLO_RACE.S.mode,JSON.stringify(FAKE.M),localStorage['oslo-race-3']]"))
    pg.evaluate("()=>OSLO_RACE.toMenu()");snap(pg,f'/tmp/s_{t}6.png')
    pg.click('#go');print('race',pg.evaluate("()=>{OSLO.hud();return[OSLO_RACE.S.mode,OSLO.pl.only,document.getElementById('jobs').style.display,document.getElementById('bJobs').style.display]}"),L);b.close()
if __name__=='__main__':
    with sync_playwright() as p:scene(p,1280,800,False,'a');scene(p,390,844,True,'b')
