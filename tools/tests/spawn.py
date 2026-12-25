# start at every landmark and at random points of the city map: can the player walk away?
import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
import random
BF="""()=>{window.way=(x0,y0,R=45)=>{const W=OSLO.world,q=.6,N=Math.ceil(R/q)+2,S=2*N+1,seen=new Uint8Array(S*S),Q=[[0,0]];seen[N*S+N]=1;let far=0;while(Q.length){const[i,j]=Q.shift(),d=Math.hypot(i,j)*q;far=Math.max(far,d);if(d>R)return far;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const u=i+a,v=j+b,k=(v+N)*S+u+N;if(Math.abs(u)>N||Math.abs(v)>N||seen[k])continue;seen[k]=1;const x=x0+u*q,y=y0+v*q;if(W.deep(x,y)||W.roof(x,y))continue;let hit=false;W.walls(x,y,.36,()=>hit=true);if(!hit)Q.push([u,v])}}return far}}"""
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}");pg.evaluate(BF)
    P=[tuple(m) for m in pg.evaluate("()=>OSLO.MARK")]
    if len(sys.argv)>1:
        random.seed(4);g=pg.evaluate("()=>OSLO.meta.grid")
        P+= [('random',random.uniform(-6500,9000),random.uniform(-6000,7000)) for _ in range(int(sys.argv[1]))]
    P+=[('leg start %d'%(i+1),*c) for i,c in enumerate(pg.evaluate("()=>OSLO_RACE.LEG.map(l=>l.s)"))]
    bad=0
    for n,x,y in P:
        pg.evaluate("([x,y])=>{const O=OSLO;O.st.free=null;O.pl.place(x,y);O.city.clear()}",[x,y])
        for _ in range(3):load(pg)
        r=pg.evaluate("()=>{const O=OSLO,p=O.pl;for(let i=0;i<6;i++)O.tick(.033);let w=0;O.world.walls(p.x,p.y,.3,()=>w++);return[+p.x.toFixed(1),+p.y.toFixed(1),+p.z.toFixed(1),O.world.mat(p.x,p.y),w+(O.world.roof(p.x,p.y)?' ROOF':'')+(p.fresh?' FRESH':''),+way(p.x,p.y).toFixed(0),p.on?'k'+p.on.e.k+(p.on.e.n?' '+OSLO.meta.names[p.on.e.n]:''):'-',+Math.hypot(p.x-(%f),p.y-(%f)).toFixed(0)]}"%(x,y))
        if r[5]<44:bad+=1
        if r[5]<44 or n!='random':print('STUCK' if r[5]<44 else 'ok   ',n,round(x),round(y),r)
    print(len(P),'places, stuck',bad,L[:3]);b.close()
