import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
# follow trams and buses along whole lines and tell what they wait for
Q=[tuple(a.split(',')) for a in sys.argv[2:]] if sys.argv[2]!='all' else None;SEC=int(sys.argv[1])
with sync_playwright() as p:
    b,pg,L=start(p)
    pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    if Q is None:
        A=pg.evaluate("()=>OSLO.bus.L.filter(l=>l.m!=='T').map(l=>[l.m,l.r,l.to,l.st[Math.floor(l.st.length*.3)].n])");print(len(A),'lines');Q=A[int(sys.argv[3])::int(sys.argv[4])]
    for m,r,to,a in Q:
        print('##',m,r,to,pg.evaluate("""([m,r,to,a])=>{const O=OSLO,l=O.bus.L.find(q=>q.m===m&&q.r===r&&q.to.startsWith(to)),i=Math.max(0,l.st.findIndex(s=>s.n.startsWith(a)));O.city.clear();O.pl.reset();O.pl.x=l.st[i].x;O.pl.y=l.st[i].y;
          let k=Math.ceil((O.bus.t+20-l.ph-l.A[i]-l.dw)/l.H);O.bus.t=l.ph+k*l.H+l.A[i]+1;O.bus.D.clear();O.bus.N.clear();O.pl.ride={l,k,from:i,off:l.st.length-1};window.RL=l;window.RK=k;window.LG=[];window.WT={};return l.st.length-i+' stops'}""",[m,r,to,a]))
        for s in range(SEC//5):
            load(pg);x=pg.evaluate("""()=>{const O=OSLO,C=O.city;for(let i=0;i<100;i++){O.tick(.05);if(!O.pl.ride)return null;const o=O.bus.N.get(O.bus.key(RL,RK));if(!o||i%20)continue;if(o.v<.3&&o.w&&!o.w.stop){const nm=o=>!o?'-':o===O.pl?'PLAYER':o.l?o.l.M.n+o.l.r+'#'+o.id%1000:o.st!==undefined?'ped st'+o.st+' want'+o.want:(CAR[o.ty]||{}).n+'#'+(o.id||'idle')+(C.idle.includes(o)?' idle':'');const f=q=>nm(q)+(q&&q.wait!==undefined?' w'+q.wait.toFixed(0)+' gap'+q.gap.toFixed(1).slice(0,5)+' stop'+q.stop.toFixed(1).slice(0,5)+' '+(q.why||'').slice(0,12)+(q.hold?' by '+nm(q.by):'')+' lead '+nm(q.lead):'');
              const sg=[];const key=Math.round(o.x/8)*8+','+Math.round(o.y/8)*8;const e=WT[key]||(WT[key]=[0,'']);e[0]++;const n=o.hold&&o.stop<=o.gap?o.by:o.lead;if(e[0]%12===4)e[1]=(o.gap.toFixed(1).slice(0,5)+'/'+o.stop.toFixed(1).slice(0,5)+(o.hold?' yield ':' ')+f(n)+(n&&n.wait!==undefined?' => '+f(n.hold&&n.stop<=n.gap?n.by:n.lead):''))}}
              const w=O.bus.now(RL,RK);return[w&&w.i,O.bus.late(RL,RK)]}""")
            if x is None or x[0] is None:break
            if int(s)%10==0 and x[1]>150:break
        print('   end',x,(s+1)*5,'s; standing:');[print('     ',k,v[0],'s',v[1][:300]) for k,v in sorted(pg.evaluate("()=>Object.entries(WT)"),key=lambda q:-q[1][0])[:7]]
        sys.stdout.flush()
    b.close()
