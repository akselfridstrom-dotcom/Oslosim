from rt import *
modes=sys.argv[1].split(',');first=int(sys.argv[2]) if len(sys.argv)>2 else 0
KEY={'bike':'Digit1','skate':'Digit2','car':'Digit3','pt':'Digit4'}
with sync_playwright() as p:
    b,pg,L=start(p)
    if first==0:pg.evaluate("document.getElementById('go').click()")
    else:pg.evaluate(f"OSLO_RACE.brief({first})")
    for i,m in enumerate(modes):
        i+=first;load(pg);pg.keyboard.press(KEY[m]);pg.evaluate("()=>{for(let i=0;i<110;i++)OSLO.tick(.033)}")
        if m=='pt':
            ok=pg.evaluate("""()=>{const R=OSLO_RACE,S=R.S,O=OSLO,g=R.LEG[S.leg],[m,r,to,a,b]=g.ride[0],l=O.bus.L.find(q=>q.m===m&&q.r===r&&q.to===to),i=l.st.findIndex(s=>s.n===a),j=l.st.findIndex(s=>s.n===b),s=l.st[i];let t=[s.x,s.y];if(s.e){t=s.e.slice().sort((p,q)=>Math.hypot(p[0]-O.pl.x,p[1]-O.pl.y)-Math.hypot(q[0]-O.pl.x,q[1]-O.pl.y))[0]}window.T={l,i,j,t};S.plan0=1;return [a,b,t]}""")
            for q in range(200):
                load(pg);d=pg.evaluate("""()=>{const S=OSLO_RACE.S,pl=OSLO.pl;S.rt=1e9;const d=Math.hypot(T.t[0]-pl.x,T.t[1]-pl.y);if(!window.T.r){window.T.r=1}const e=OSLO_RACE.LEG[S.leg].e,k=[...e];e[0]=T.t[0];e[1]=T.t[1];OSLO_RACE.plan();S.rt=1e9;e[0]=k[0];e[1]=k[1];if(d>9)go_(40);return d}""")
                if d<=10:break
            res=pg.evaluate("""()=>{K('KeyR',1);const el=[...document.querySelectorAll('#ptp .dep')],pick=el.findIndex(x=>x.textContent.includes(T.l.to)&&x.querySelector('.ln').textContent===T.l.r);return [el.map(x=>x.textContent),pick,OSLO_RACE.S.clock]}""")
            print('  stop',ok,'departures',res)
            if i==first or i==3:snap(pg,f'p{i}a.png')
            pg.keyboard.press('Digit%d'%((res[1]+1)%10))
            n=0
            while pg.evaluate("()=>{for(let i=0;i<10;i++)OSLO.tick(.033);return !!OSLO.pl.wait}") and n<900:n+=1
            pg.evaluate("()=>{OSLO.pl.ride.off=T.j;for(let i=0;i<260;i++)OSLO.tick(.033)}");load(pg)
            print('  riding',pg.evaluate("()=>{const r=OSLO.pl.ride;return r&&[r.l.m+r.l.r,OSLO_RACE.S.clock,OSLO.pl.under]}"));
            if i==first or i==3:snap(pg,f'p{i}b.png')
            n=0
            while pg.evaluate("()=>{for(let i=0;i<10;i++)OSLO.tick(.033);return !!(OSLO.pl.ride||OSLO.pl.busy>0)}") and n<3000:n+=1
            pg.evaluate("()=>{OSLO_RACE.S.rt=0}");load(pg)
        r=run(pg);e=pg.evaluate("OSLO_RACE.LEG[OSLO_RACE.S.leg].est")
        print(i+1,m,r,'est',e.get({'pt':'pt'}.get(m,m)))
        if r['mode']!='done':snap(pg,'stuck.png');print(pg.evaluate("()=>{const S=OSLO_RACE.S;return [S.route&&S.route.L,S.offR,OSLO.world.mat(OSLO.pl.x,OSLO.pl.y),OSLO.pl.on&&[OSLO.pl.on.e.k,OSLO.pl.on.e.f],OSLO.pl.z]}"));pg.evaluate("OSLO_RACE.finish()")
        if i<9 and i-first<len(modes)-1:
            time.sleep(.1);pg.evaluate("()=>{[...document.querySelectorAll('#card .pri')][0].click()}" if first==0 else f'OSLO_RACE.brief({i+1})')
    snap(pg,'end.png');print(pg.evaluate("[OSLO_RACE.mem.tot,JSON.stringify(OSLO_RACE.mem.best)]"));print(L[:8]);b.close()
