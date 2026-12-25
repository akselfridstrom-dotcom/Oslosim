from real import *
SZ=[(1280,800,0),(900,650,0),(640,800,0),(390,844,1),(390,660,1),(844,390,1)]
def begin(pg):
    pg.evaluate("()=>document.getElementById('bCour').click()");pg.wait_for_function("()=>OSLO_RACE.Co.P",polling=100);load(pg);pg.evaluate("()=>{for(let i=0;i<20;i++)OSLO.tick(.03)}");pg.keyboard.press('Enter');pg.evaluate("()=>{for(let i=0;i<150;i++)OSLO.tick(.033)}");load(pg)
if __name__=='__main__':
    with sync_playwright() as p:
        for i,(w,h,ph) in enumerate(SZ):
            b,pg,L=go(p,w,h,bool(ph));ready(pg);begin(pg);pg.wait_for_timeout(700);snap(pg,f'/tmp/s_o{i}a.png');b.close()
