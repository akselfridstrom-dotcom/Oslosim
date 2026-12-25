from rt2 import *
# ride a line on a leg: walk to the stop, R, pick, get off, walk on
with sync_playwright() as p:
    b,pg,L=start(p)
    for i in [int(x) for x in sys.argv[1].split(',')]:
        pg.evaluate(f"()=>{{OSLO_RACE.S.full=false;OSLO_RACE.brief({i})}}");load(pg);pg.evaluate("()=>OSLO_RACE.count()")
        if not pg.evaluate('i=>(OSLO_RACE.LEG[i].ride||[]).length',i):print(i+1,'no line helps on this leg');continue
        info=pg.evaluate("""()=>{for(let i=0;i<110;i++)OSLO.tick(.033);arm('foot');A.ph=1;const O=OSLO,S=OSLO_RACE.S,g=OSLO_RACE.LEG[S.leg].ride[0],[m,r,to,a,b]=g,l=O.bus.L.find(q=>q.m===m&&q.r===r&&q.to===to),i=l.st.findIndex(s=>s.n===a),j=l.st.findIndex((s,k)=>k>i&&s.n===b),s=l.st[i],e=l.st[j];let t=[s.x,s.y];if(s.e)t=near_(s.e,O.pl.x,O.pl.y)[0];window.T={l,i,j,t};O.hooks.point(t[0],t[1],1);O.hooks.point(e.x,e.y,1);window.G=[...OSLO_RACE.LEG[S.leg].e];return [g,S.wp]}""")
        for q in range(4000):
            load(pg);r=pg.evaluate("()=>{const e=OSLO_RACE.LEG[OSLO_RACE.S.leg].e;e[0]=T.t[0];e[1]=T.t[1];if(Math.hypot(T.t[0]-OSLO.pl.x,T.t[1]-OSLO.pl.y)>17)go2(6);const d=Math.hypot(T.t[0]-OSLO.pl.x,T.t[1]-OSLO.pl.y);e[0]=G[0];e[1]=G[1];return [d,OSLO_RACE.S.mode]}")
            if r[0]<18 or r[1]!='run':break
        pg.evaluate("()=>{rel();for(let i=0;i<20;i++)OSLO.tick(.033)}")
        res=pg.evaluate("()=>{tap('KeyR');const el=[...document.querySelectorAll('#ptp .dep')],k=el.findIndex(x=>x.textContent.includes(T.l.to)&&x.querySelector('.ln').textContent===T.l.r);return [k,el.map(x=>x.textContent),OSLO_RACE.S.clock,OSLO_RACE.S.wi]}")
        print(i+1,info,r,res);snap(pg,f'p{i}a.png');pg.keyboard.press('Digit%d'%((res[0]+1)%10))
        n=0;pg.evaluate("()=>{const w=OSLO.pl.wait;T.j=w.l.st.findIndex((s,k)=>k>w.i&&s.n===T.l.st[T.j].n)}")
        while pg.evaluate("()=>{for(let i=0;i<10;i++)OSLO.tick(.033);return !!OSLO.pl.wait}") and n<900:n+=1
        pg.evaluate("()=>{if(OSLO.pl.ride)OSLO.pl.ride.off=T.j;for(let i=0;i<200;i++)OSLO.tick(.033)}");load(pg);print('  riding',pg.evaluate("()=>[!!OSLO.pl.ride,OSLO_RACE.S.clock,OSLO.pl.ride&&OSLO.bus.late(OSLO.pl.ride.l,OSLO.pl.ride.k)]"));snap(pg,f'p{i}b.png')
        n=0
        while pg.evaluate("()=>{for(let i=0;i<10;i++)OSLO.tick(.033);return !!(OSLO.pl.ride||OSLO.pl.busy>0)}") and n<3000:
            n+=1
            if n%20==0:load(pg)
        load(pg);pg.evaluate("()=>{A.rt=null}")
        for _ in range(150):
            load(pg);r=pg.evaluate("()=>go2(150)")
            if r['mode']!='run':break
        print('  end',r,flush=True)
    print(L[:4]);b.close()
