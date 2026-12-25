from rt import *
with sync_playwright() as p:
    b,pg,L=start(p,390,800,has_touch=True,is_mobile=True);load(pg);snap(pg,'q1.png')
    pg.evaluate("OSLO_RACE.brief(0)");load(pg);pg.evaluate("()=>{for(let i=0;i<30;i++)OSLO.tick(.05)}");snap(pg,'q2.png')
    pg.evaluate("OSLO_RACE.count('bike');for(let i=0;i<110;i++)OSLO.tick(.033)");
    for i in range(4):load(pg);pg.evaluate("()=>go_(60)")
    pg.evaluate("document.getElementById('count').style.opacity=0");time.sleep(.6);load(pg);snap(pg,'q3.png');print(L[:5]);b.close()
    
