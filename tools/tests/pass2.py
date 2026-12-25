import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    print(pg.evaluate("""async()=>{const O=OSLO,C=O.city,E=C.R.E.filter(e=>e.f&8&&e.k<=7&&!(e.f&4)&&e.w>3.4&&e.L>6);const near=E.map(e=>{const q=C.at(e,e.L/2);return[e,Math.hypot(q.x+900,q.y-900)]}).filter(a=>{const q=C.at(a[0],.5);return[[-1722,1874],[121,218],[547,924],[524,445],[462,264],[-2012,2193]].some(b=>Math.hypot(b[0]-q.x,b[1]-q.y)<12)}).map(a=>a[0]);window.PE=near;return E.length}"""))
    res=[]
    for i in range(8):
        pg.evaluate("""i=>{const O=OSLO,C=O.city,e=PE[i%PE.length],q=C.at(e,e.L/2);O.pl.reset();O.pl.x=q.x;O.pl.y=q.y;O.pl.busy=1e9;O.st.free=null}""",i)
        for k in range(3):load(pg)
        res.append(pg.evaluate("""i=>{const O=OSLO,C=O.city,e=PE[i%PE.length],p=O.pl,W=O.world,h=e.L/2;C.traffic=[];let hits=0;const ST=i>=8?Math.min(e.L*.3,12):.5;const o=[];for(const s of[.4,h*.5,h,h*1.5,e.L-.4]){const q=C.at(e,s);let d=0;for(const u of[-1.1,0,1.1])W.walls(q.x-q.dy*u,q.y+q.dx*u,.4,(a,b,c)=>d=Math.max(d,c));o.push(+d.toFixed(2))}
          // drive it
          const A=C.at(e,ST);p.reset();p.x=A.x;p.y=A.y;p.z=A.z;p.a=Math.atan2(A.dy,A.dx);p.car={ty:0,c:[1,0,0],br:0};p.tun=false;let m=0;for(let k=0;k<1700;k++){const n=C.near(p.x,p.y,30,f=>f===e);const s=n?n.s:0;m=Math.max(m,s);if(s>e.L-.8)break;const t=C.at(e,Math.min(e.L,s+3)),df=Math.atan2(Math.sin(Math.atan2(t.y-p.y,t.x-p.x)-p.a),Math.cos(Math.atan2(t.y-p.y,t.x-p.x)-p.a));C.gather(p);p.step(.033,{up:Math.hypot(p.vx,p.vy)<4?1:0,down:0,left:df>.04?1:0,right:df<-.04?1:0,brake:0})}
          return['z'+A.z.toFixed(1),e.n,Math.round(A.x),Math.round(A.y),'k'+e.k,'w'+e.w.toFixed(1),'L'+e.L.toFixed(0),'reached '+(m/e.L).toFixed(2),p.hurt?p.hurt.why:'',p.x.toFixed(1),p.y.toFixed(1),'z'+p.z.toFixed(2),'on',p.on&&p.on.e.i===e.i,p.on&&p.on.e.f,(()=>{const l=[];W.walls(p.x,p.y,1.6,(a,b,c)=>l.push(a.toFixed(1)+','+b.toFixed(1)+':'+c.toFixed(2)));return l.join(' ')})(),'park',(()=>{let n=0;W.parked(p.x,p.y,5,()=>n++);return n})(),o.join('/')].join(' ')}""",i))
    print('\n'.join(res));b.close()
