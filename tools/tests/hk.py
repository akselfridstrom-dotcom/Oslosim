import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p,1100,720);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    pg.evaluate("()=>{const O=OSLO;O.pl.place(-4691,6076);O.city.clear();O.say('Holmenkollen ski jump')}")
    for _ in range(4):load(pg)
    pg.evaluate("()=>{for(let i=0;i<60;i++)OSLO.tick(.033)}");snap(pg,'hkA.png')
    # walk with the arrow keys in four directions from the start: metres covered in 12 s
    print('from the start',pg.evaluate("""()=>{const O=OSLO,p=O.pl,x=p.x,y=p.y,o={};for(const k of['KeyW','KeyA','KeyS','KeyD']){p.reset();p.x=x;p.y=y;K(k,1);for(let i=0;i<360&&!p.hurt;i++)O.tick(.033);K(k,0);o[k]=Math.round(Math.hypot(p.x-x,p.y-y))+(p.hurt?' '+p.hurt.why:'')}p.reset();p.x=x;p.y=y;return o}"""))
    # and from the old spot under the jump: is there a way out, and does walking it work?
    print('from under the jump',pg.evaluate("""()=>{const O=OSLO,W=O.world,p=O.pl,x0=-4666.2,y0=6038.1,q=.7,N=90,S=2*N+1,from=new Int32Array(S*S).fill(-1),Q=[N*S+N];from[Q[0]]=-2;let end=-1;for(let k=0;k<Q.length&&end<0;k++){const c=Q[k],i=c%S-N,j=(c/S|0)-N;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const u=i+a,v=j+b,n=(v+N)*S+u+N;if(Math.abs(u)>=N||Math.abs(v)>=N||from[n]!==-1)continue;const X=x0+u*q,Y=y0+v*q;let hit=false;W.walls(X,Y,.42,()=>hit=true);if(hit)continue;from[n]=c;Q.push(n);if(!W.roof(X,Y)&&!W.roof(X+4,Y)&&!W.roof(X-4,Y)&&!W.roof(X,Y+4)&&!W.roof(X,Y-4)){end=n;break}}}
      if(end<0)return'no way out, reached '+Q.length+' cells';const P=[];for(let c=end;c>=0;c=from[c])P.unshift([x0+((c%S)-N)*q,y0+((c/S|0)-N)*q]);p.reset();p.x=x0;p.y=y0;let i=0,t=0;for(;t<60&&i<P.length;t+=.033){while(i<P.length&&Math.hypot(P[i][0]-p.x,P[i][1]-p.y)<.9)i++;if(i>=P.length)break;const dx=P[i][0]-p.x,dy=P[i][1]-p.y,l=Math.hypot(dx,dy);K('KeyD',dx/l>.38);K('KeyA',dx/l<-.38);K('KeyW',dy/l>.38);K('KeyS',dy/l<-.38);O.tick(.033)}for(const k of['KeyW','KeyA','KeyS','KeyD'])K(k,0);window.PP=P;return['path',Math.round(P.length*q)+' m','exit',P[P.length-1].map(Math.round),'reached',i>=P.length,'in',t.toFixed(0)+' s','roof now',W.roof(p.x,p.y)]}"""))
    pg.evaluate("()=>{const O=OSLO;O.pl.reset();O.pl.x=-4666.2;O.pl.y=6038.1;for(let i=0;i<60;i++)O.tick(.033)}");snap(pg,'hkB.png')
    print(L[:3]);b.close()
