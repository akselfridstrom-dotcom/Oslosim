import rt2
from rt import *
import random
rt2.AUTO=rt2.AUTO.replace("S.mode==='run'","OKM()").replace("R.LEG[S.leg].e","(window.GOAL||[0,0])").replace("if(H(g[0]","if(H(g[0]")
rt2.AUTO=rt2.AUTO.replace("window.A={","window.OKM=()=>S.mode==='courier'&&!window.STOP;window.A={",1)
BOT="""(greedy)=>{const O=OSLO,Co=OSLO_RACE.Co,G=Co.G,pl=O.pl,H=Math.hypot;window.LOG=[];
window.think=()=>{const near=(a)=>H(a.x-pl.x,a.y-pl.y);while(G.jobs.length<greedy&&G.offers.length){const b=[...G.offers].filter(o=>near(o.p)<900).sort((a,b)=>b.pay/(near(b.p)+b.m)-a.pay/(near(a.p)+a.m))[0];if(!b)break;Co.take(b)}
 const j=[...G.jobs].sort((a,b)=>near(a.st==='get'?a.p:a.d)-near(b.st==='get'?b.p:b.d))[0];if(!j)return null;const q=j.st==='get'?j.p:j.d;const k=j.id+j.st;if(window.GK!==k){window.GK=k;window.GOAL=[q.x,q.y];if(A.ph===1)A.rt=null}return q};
window.play=n=>{for(let i=0;i<n&&OKM();i++){const q=think();if(!q){rel();O.tick(.033);continue}
 if(pl.hurt||pl.down){if(pl.hurt&&!window.HF){window.HF=1;LOG.push(['fall',pl.hurt.why,Math.round(G.t)])}rel();O.tick(.033);A.ph=0;A.rt=null;A.t=null;continue}window.HF=0;
 const d=H(q.x-pl.x,q.y-pl.y);if(d<9){rel();if(H(pl.vx,pl.vy)>2.2)K(pl.car?'KeyS':'KeyW',pl.car?1:0);O.tick(.033);K('KeyS',0);continue}go2(1)}
 rel();return{mode:OSLO_RACE.S.mode,t:Math.round(G.t),pay:G.pay,done:G.done.length,lost:G.lost,jobs:G.jobs.map(j=>[j.s,j.st,Math.round(j.t),j.T,+j.ok.toFixed(2)]),x:pl.x|0,y:pl.y|0,car:pl.car&&pl.car.ty}}}"""
if __name__=='__main__':
    with sync_playwright() as p:
        b,pg,L=rt2.start(p)
        for cap in [int(c) for c in sys.argv[1]]:
            t=time.time();pg.evaluate("()=>OSLO_RACE.Co.brief()");pg.evaluate("()=>new Promise(r=>setTimeout(r,600))");load(pg);pg.evaluate("()=>{OSLO.tick(.02);OSLO_RACE.Co.start();for(let i=0;i<110;i++)OSLO.tick(.033)}");pg.evaluate(BOT,cap);pg.evaluate("([m])=>arm(m,false)",['bike' if cap!=2 else 'scooter']);last=None;same=0
            for n in range(400):
                load(pg);r=pg.evaluate("()=>play(100)")
                if r['mode']!='courier':break
                k=(r['x']//6,r['y']//6);same=same+1 if k==last else 0;last=k
                if same==2:print('   stuck',r['t'],r['x'],r['y'],pg.evaluate("()=>OSLO.city.idle.concat(OSLO.city.traffic).filter(c=>Math.hypot(c.x-OSLO.pl.x,c.y-OSLO.pl.y)<5).map(c=>[c.ty,+(c.v||0).toFixed(1),+(c.dyn||0).toFixed(1)])"));pg.evaluate("()=>{const r=A.rt;if(!r)return;let b=0,d=1e9;r.p.forEach((p,i)=>{const q=Math.hypot(p[0]-OSLO.pl.x,p[1]-OSLO.pl.y);if(q<d){d=q;b=i}});let k=b;while(k<r.p.length-1&&Math.hypot(r.p[k][0]-r.p[b][0],r.p[k][1]-r.p[b][1])<14)k++;OSLO.pl.x=r.p[k][0];OSLO.pl.y=r.p[k][1];OSLO.pl.vx=OSLO.pl.vy=0;A.rt=null}");same=0
                if n==14:snap(pg,f'/tmp/s_play{cap}.png')
            print('box',cap,r,round(time.time()-t),'s');print('  ',pg.evaluate("()=>OSLO_RACE.Co.G.done.map(j=>[j.what,Math.round(j.m),j.pay,j.tip,j.got,Math.round(j.t),j.T,+j.ok.toFixed(2)])"));print('  ',pg.evaluate("()=>LOG"));snap(pg,f'/tmp/s_end{cap}.png');sys.stdout.flush()
        print(L[:5]);b.close()
