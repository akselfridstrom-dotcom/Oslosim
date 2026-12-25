# put a car on water all over the city and see whether it can keep driving
import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    g=pg.evaluate("()=>OSLO.meta.grid");print(g);n=ok=0;bad=[]
    for j in range(0,16):
        for i in range(0,19):
            cx,cy=g[0]+i*1000+500,g[1]+j*1000+500
            pg.evaluate("([x,y])=>{const O=OSLO;O.pl.reset();O.pl.x=x;O.pl.y=y;O.pl.busy=1e9;O.st.free=null;O.city.clear()}",[cx,cy])
            for _ in range(200):
                if pg.evaluate("([x,y])=>{OSLO.tick(.001);return !!OSLO.world.tile(x,y)}",[cx,cy]):break
                time.sleep(.05)
            r=pg.evaluate("""([x0,y0])=>{const O=OSLO,W=O.world,p=O.pl,t=W.tile(x0,y0);if(!t||!t.ras)return null;const C=[];for(let y=6;y<494;y+=2)for(let x=6;x<494;x+=2)if([[0,0],[3,0],[-3,0],[0,3],[0,-3]].every(q=>t.ras[(y+q[1])*500+x+q[0]]===9))C.push([t.x+x*2+1,t.y+y*2+1]);
              const out=[];let n=0;for(let k=0;k<Math.min(40,C.length);k++){const q=C[Math.random()*C.length|0];p.reset();p.x=q[0];p.y=q[1];p.z=0;p.a=Math.random()*6.28;p.car={ty:0,c:[1,0,0],br:0};n++;let m=0;const inp={up:1,down:0,left:0,right:0,brake:0};for(let i=0;i<60&&!p.hurt;i++){O.city.gather(p);p.step(.033,inp)}if(!p.hurt){const B=p.on;out.push([Math.round(q[0]),Math.round(q[1]),+Math.hypot(p.x-q[0],p.y-q[1]).toFixed(1),B?['on k'+B.e.k+' f'+B.e.f+' w'+B.e.w+' z'+B.z.toFixed(1),B.e.n||''].join(' '):'none','mat '+W.mat(p.x,p.y),'z'+p.z.toFixed(1)])}}return[C.length,n,out]}""",[cx,cy])
            if r and r[1]:n+=r[1];ok+=r[1]-len(r[2]);bad+=r[2]
    print('tried',n,'sank',ok);import collections
    print(collections.Counter(q[3].split(' w')[0]+' '+q[4] for q in bad).most_common(12));json.dump(bad,open('sea.json','w'))
    for q in bad[::max(1,len(bad)//25)]:print(q)
    b.close()
