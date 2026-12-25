from cour import *
with sync_playwright() as p:
    b,pg,L=rt2.start(p);cap=int(sys.argv[1]);pg.evaluate("()=>OSLO_RACE.Co.brief()");pg.evaluate("()=>new Promise(r=>setTimeout(r,600))");load(pg);pg.evaluate("()=>{OSLO.tick(.02);OSLO_RACE.Co.start();for(let i=0;i<110;i++)OSLO.tick(.033)}");pg.evaluate(BOT,cap);pg.evaluate("([m])=>{arm(m,false);OSLO_RACE.Co.G.dbg=(h,v,w)=>LOG.push(['hit',+h.toFixed(2),+w.toFixed(1),+v.toFixed(1)])}",[sys.argv[2]])
    for n in range(130):
        load(pg);r=pg.evaluate("()=>play(150)")
        if r['mode']!='courier':break
        print(r['t'],r['done'],r['x'],r['y'],r['car'],pg.evaluate("()=>[GOAL.map(Math.round),Math.round(Math.hypot(GOAL[0]-OSLO.pl.x,GOAL[1]-OSLO.pl.y)),A.ph,Math.round(A.off),+Math.hypot(OSLO.pl.vx,OSLO.pl.vy).toFixed(1),LOG.splice(0)]"),flush=True)
    b.close()
