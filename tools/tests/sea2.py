# 1 everything on deep water sinks  2 nobody sinks on a street, a path or a bridge
import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
import collections
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    g=pg.evaluate("()=>OSLO.meta.grid");A=collections.Counter();bad=[];wet=[]
    for j in range(16):
        for i in range(19):
            cx,cy=g[0]+i*1000+500,g[1]+j*1000+500
            pg.evaluate("([x,y])=>{const O=OSLO;O.pl.reset();O.pl.x=x;O.pl.y=y;O.pl.busy=1e9;O.st.free=null;O.city.clear()}",[cx,cy])
            for _ in range(200):
                if pg.evaluate("([x,y])=>{OSLO.tick(.001);return !!OSLO.world.tile(x,y)}",[cx,cy]):break
                time.sleep(.05)
            r=pg.evaluate("""([x0,y0])=>{const O=OSLO,W=O.world,p=O.pl,C=O.city,t=W.tile(x0,y0);if(!t||!t.ras)return null;const Q=[];for(let y=2;y<498;y++)for(let x=2;x<498;x++)if(t.ras[y*500+x]===9)Q.push([t.x+x*2+1,t.y+y*2+1]);if(!Q.length)return null;
              const out={n:0,sank:0,pool:0,edge:0,far:0,wet:[],bad:[]};const inp={up:1,down:0,left:0,right:0,brake:0};
              for(let k=0;k<Math.min(60,Q.length);k++){const q=Q[Math.random()*Q.length|0],ty=[0,8,-1][k%3];p.reset();p.x=q[0];p.y=q[1];p.a=Math.random()*6.28;p.car=ty<0?null:{ty,c:[1,0,0],br:0};const s=p.support().b;if(s)continue;out.n++;const deep=W.deep(p.x,p.y);let m=0;for(let i=0;i<70&&!p.hurt;i++){p.step(.033,inp);if(W.deep(p.x,p.y)&&!p.on)m++}if(p.wet)out.sank++;else if(W.pool(q[0],q[1]))out.pool++;else if(p.hurt)out.edge++;else if(m>12)out.wet.push([Math.round(p.x),Math.round(p.y),ty,m]);else out.far++}
              const test=(P,ox,oy,zz)=>{for(let i=3;i<P.length;i+=3){const L=Math.hypot(P[i]-P[i-3],P[i+1]-P[i-2]);for(let s=0;s<L;s+=5){const t=s/L,x=ox+P[i-3]+(P[i]-P[i-3])*t,y=oy+P[i-2]+(P[i+1]-P[i-2])*t;if(W.mat(x,y)!==9)continue;out.on=(out.on||0)+1;p.reset();p.x=x;p.y=y;p.z=Math.max(0,P[i-1]+(P[i+2]-P[i-1])*t);if(p.z<.7&&!p.support().b&&p.overboard())out.bad.push([Math.round(x),Math.round(y),zz])}}};
              const seen=new Set();C.scan(x0,y0,720,e=>{if(seen.has(e)||e.f&4||e.k>10)return;seen.add(e);test(e.p,0,0,'k'+e.k)});for(const w of t.wp)test(w,t.x,t.y,'path');p.reset();return out}""",[cx,cy])
            if not r:continue
            for k in('n','sank','pool','edge','far','on'):A[k]+=r.get(k) or 0
            bad+=r['bad'];wet+=r['wet']
    print(dict(A),'not sunk',len(wet),wet[:12]);print('sinks on a way',len(bad),collections.Counter(q[2] for q in bad),bad[::max(1,len(bad)//14)]);print(L[:3]);b.close()
