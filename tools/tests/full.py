import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p)
    print(pg.evaluate("()=>Object.keys(OSLO_RACE)"))
    pg.evaluate("()=>{OSLO_RACE.S.full=true;OSLO_RACE.brief(0)}")
    for i in range(10):
        load(pg);pg.evaluate("()=>OSLO_RACE.count()")
        r=pg.evaluate("()=>{for(let i=0;i<150;i++)OSLO.tick(.033);const S=OSLO_RACE.S,g=OSLO_RACE.LEG[S.leg];return[S.leg,S.mode,!!OSLO.pl.car,Math.round(Math.hypot(OSLO.pl.x-g.s[0],OSLO.pl.y-g.s[1]))]}")
        pg.evaluate("()=>{const S=OSLO_RACE.S,g=OSLO_RACE.LEG[S.leg];OSLO.pl.x=g.e[0];OSLO.pl.y=g.e[1]}");load(pg)
        q=pg.evaluate("()=>{for(let i=0;i<60;i++)OSLO.tick(.033);return[OSLO_RACE.S.mode,document.getElementById('card').innerText.replace(/\\s+/g,' ').slice(0,170)]}");print(r,q)
        if i<9:pg.evaluate("()=>{const B=[...document.querySelectorAll('#card button')];const n=B.find(x=>/Next|leg/i.test(x.textContent))||B[0];n.click()}")
    print(pg.evaluate("()=>Object.keys(localStorage)"),L[:3]);b.close()
