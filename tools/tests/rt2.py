import time,sys,json
from playwright.sync_api import sync_playwright
from rt import start as _s, load, snap
ROUTER="()=>{"+open('/home/claude/build/router.js').read()+"\nself.Router=Router;}"
AUTO=r"""(wk)=>{const O=OSLO,R=OSLO_RACE,S=R.S,pl=O.pl,H=Math.hypot;window.K=(c,d)=>dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c}));window.tap=c=>{K(c,1);K(c,0)};
const paths=new City(parseRoads(wk),O.meta.grid),walk=new Router(paths,true),road=new Router(O.city);
window.A={mode:'bike',rt:null,ph:0,log:[]};window.rel=()=>{for(const c of['KeyW','KeyA','KeyS','KeyD','ShiftLeft','Space'])K(c,0)};
const wrap_=a=>Math.atan2(Math.sin(a),Math.cos(a));
window.near_=(L,x,y,f)=>{let b=null,d=1e9;for(const q of L){const p=f?f(q):q,k=H(p[0]-x,p[1]-y);if(k<d){d=k;b=p}}return[b,d]};
window.go2=n=>{const g=R.LEG[S.leg].e;for(let i=0;i<n&&S.mode==='run';i++){
  if(pl.ride||pl.wait||pl.busy>0){rel();O.tick(.033);continue}
  const want={bike:8,scooter:9,car:0}[A.mode],have=pl.car?(pl.car.ty<8?0:pl.car.ty):-1;
  if(A.ph===0&&want!==undefined&&have!==want){ // find one
    if(!A.t||A.tn--<0){A.tn=900;let t;if(want===0){t=null;let d=1e9;O.world.parked(pl.x,pl.y,400,(tt,i,c)=>{const k=H(c.x-pl.x,c.y-pl.y);if(k<d&&c.ty<3){d=k;t=[c.x,c.y]}})}
      else{let d=1e9;for(const c of O.city.idle)if(c.ty===want){const k=H(c.x-pl.x,c.y-pl.y);if(k<d){d=k;t=[c.x,c.y]}}if(!t)t=near_(want===8?O.bus.bikes:O.bus.kicks,pl.x,pl.y)[0]}
      A.t=t;A.rt=walk.find(pl.x,pl.y,t[0],t[1],false)}
    const c=O.city.idle.concat().filter(c=>want?c.ty===want:c.ty<8).some(c=>H(c.x-pl.x,c.y-pl.y)<2.4+(want?0:1.4))||(!want&&H(A.t[0]-pl.x,A.t[1]-pl.y)<3.4);
    if(c){tap('KeyE');O.tick(.033);if(pl.car){A.ph=1;A.rt=null;A.log.push([pl.car.ty,+S.clock.toFixed(1)])}else A.t=null}
  }else if(!A.rt||A.off>14||(A.m!==have)){A.m=have;A.off=0;
    if(have===0){let r=road.find(pl.x,pl.y,g[0],g[1],true),e=r.p[Math.max(0,r.p.length-2)];A.park=e;A.rt=r}else A.rt=walk.find(pl.x,pl.y,g[0],g[1],false);if(A.ph===0)A.ph=1}
  const r=A.rt,v=H(pl.vx,pl.vy);if(!r){O.tick(.033);continue}
  if(have===0&&(H(A.park[0]-pl.x,A.park[1]-pl.y)<14||r.L-road.along(r,pl.x,pl.y).s<22)){rel();K('Space',1);for(let q=0;q<90&&H(pl.vx,pl.vy)>.5;q++)O.tick(.033);K('Space',0);tap('KeyE');O.tick(.033);A.mode='foot';A.ph=1;A.rt=null;continue}
  const at=(s)=>{let k=1;while(k<r.c.length-1&&r.c[k]<s)k++;const t=Math.max(0,Math.min(1,(s-r.c[k-1])/((r.c[k]-r.c[k-1])||1)));return[r.p[k-1][0]+(r.p[k][0]-r.p[k-1][0])*t,r.p[k-1][1]+(r.p[k][1]-r.p[k-1][1])*t,Math.atan2(r.p[k][1]-r.p[k-1][1],r.p[k][0]-r.p[k-1][0])]};
  const q=walk.along(r,pl.x,pl.y);A.off=q.d;const car=have===0,la=q.s+(car?5+v*.55:2.2+v*.5),o_=car?(((A.pk=(A.pk||0)-1)<=0?(A.pk=9,A.o=(()=>{const B=[];for(const b of O.city.idle)if(b.ty<8)B.push(b);for(const b of O.city.traffic)if(b.v<.6&&(b.wait>4||b.dyn>0||Math.cos(b.a-pl.a)<.3))B.push(b);const free=o=>{let n=0;for(let d=1;d<17;d+=2){const w=at(q.s+d),x=w[0]+Math.sin(w[2])*o,y=w[1]-Math.cos(w[2])*o;let hit=false;for(const b of B)if(Math.abs(b.x-x)<8&&Math.abs(b.y-y)<8&&sat(x,y,w[2],1.4,1.15,b.x,b.y,b.a,CAR[b.ty].l/2,CAR[b.ty].w)){hit=true;break}if(!hit)O.world.parked(x,y,5,(t,i,b)=>{if(sat(x,y,w[2],1.4,1.1,b.x,b.y,b.a,CAR[b.ty].l/2,CAR[b.ty].w))hit=true});if(!hit&&!pl.tun)O.world.walls(x,y,1.1,()=>hit=true);if(hit)break;n=d}return n};let b=1.6,bn=free(1.6);if(bn<15)for(const o of[.6,2.4,-.4,-1.4,3.2,-2.4,-3.4,4.2]){const n=free(o);if(n>bn+1){bn=n;b=o}}return b})()):0),A.o):((A.sw>0?A.sw--:0)?2.8:.4),p=at(la),tx=p[0]+Math.sin(p[2])*o_,ty=p[1]-Math.cos(p[2])*o_;
  if(pl.car){const df=wrap_(Math.atan2(ty-pl.y,tx-pl.x)-pl.a);
    // slow for bends ahead
    let vt=car?13:A.fast?12:8.6;for(let d=2;d<(car?34:18);d+=2){const b=Math.abs(wrap_(at(q.s+d+3)[2]-at(q.s+d-3)[2]));if(b>.25){const vb=(car?5.2:3.6)/Math.max(.35,b*.75);vt=Math.min(vt,Math.sqrt(vb*vb+2*(car?3.5:2.5)*Math.max(0,d-3)))}}
    // and for traffic in front
    const hx=Math.cos(pl.a),hy=Math.sin(pl.a);let clear=1e9;const ck=b=>{const dx=b.x-pl.x,dy=b.y-pl.y,u=dx*hx+dy*hy,w=Math.abs(-dx*hy+dy*hx);const hl=CAR[b.ty].l/2,L=Math.abs(Math.cos(b.a-pl.a))*hl+CAR[b.ty].w,W=Math.abs(Math.sin(b.a-pl.a))*hl+CAR[b.ty].w+(car?1:.4)+.45;if(u>0&&w<W)clear=Math.min(clear,u-L-(car?2.4:1));if(b.v>1||b.vx)for(const t of[.6,1.2]){const X=dx+(b.vx||0)*t,Y=dy+(b.vy||0)*t,u=X*hx+Y*hy,w=Math.abs(-X*hy+Y*hx);if(u>0&&w<W)clear=Math.min(clear,u-L-(car?2.4:1))}};
    for(const b of O.city.traffic)if(Math.abs(b.x-pl.x)<45&&Math.abs(b.y-pl.y)<45&&!!b.tun===pl.tun)ck(b);for(const o of O.city.svc)for(const m of o.mods)if(Math.abs(m.x-pl.x)<45&&Math.abs(m.y-pl.y)<45&&!m.tun)ck(m);for(const b of O.city.idle)if(b.ty<8)ck(b);
    if(!car)for(let d=0;d<9;d+=1)if(O.world.mat(pl.x+hx*d,pl.y+hy*d)===206){vt=Math.min(vt,3.6+d*.25);break}
    if(!car&&!pl.tun&&pl.z<2)for(let d=1.5;d<9;d+=1){let hit=false;O.world.walls(pl.x+hx*d,pl.y+hy*d,.45,()=>hit=true);if(hit){clear=Math.min(clear,Math.max(2.2,d+.8));break}}
    vt=Math.min(vt,Math.sqrt(2*(car?4:3)*Math.max(0,clear-1)));
    A.im=v<.5?(A.im||0)+1:A.im;if(!car&&A.im===40)A.sw=160;if(A.im>70){vt=Math.max(vt,car?3.5:2.5);if(A.im++>150)A.im=0}
    if(v<.4)A.st=(A.st||0)+1;else A.st=Math.max(0,(A.st||0)-3);if(A.st>150){A.un=car?70:40;A.st=0;A.uns=(A.uns||0)+1}
    if(A.un-->0){K('KeyW',0);K('KeyS',1);K('KeyA',df<0);K('KeyD',df>0)}else{K('KeyA',df>.05);K('KeyD',df<-.05);K('KeyW',v<vt-.3);K('KeyS',v>vt+1);}
    K('ShiftLeft',!!A.fast&&pl.puff>.3)}
  else{const l=H(tx-pl.x,ty-pl.y)||1,ux=(tx-pl.x)/l,uy=(ty-pl.y)/l,mv=H(pl.x-(A.lx||0),pl.y-(A.ly||0));A.lx=pl.x;A.ly=pl.y;if(mv<.03)A.s2=(A.s2||0)+1;if(A.s2>12){A.s2=-22;A.sd=-(A.sd||1)}let UX=ux,UY=uy;if(A.s2<0){A.s2++;UX=-uy*A.sd;UY=ux*A.sd}
    // look before crossing
    let stop=false;for(const w of O.city.threats)if(!w.tun&&Math.abs(w.z-pl.z)<2)for(const[x,y,t]of w.fut)if(t<2.3&&H(x-pl.x-UX*1.8,y-pl.y-UY*1.8)<w.w+1.5+(w.l>5?1.2:0))stop=true;if(stop){A.pw=(A.pw||0)+1;if(A.pw>90){stop=false;if(A.pw>150)A.pw=0}}else A.pw=Math.max(0,(A.pw||0)-2);
    K('KeyD',!stop&&UX>.38);K('KeyA',!stop&&UX<-.38);K('KeyW',!stop&&UY>.38);K('KeyS',!stop&&UY<-.38);K('ShiftLeft',pl.puff>.3)}
  O.tick(.033)}
 rel();return{mode:S.mode,clock:+S.clock.toFixed(1),pen:S.pen,x:Math.round(pl.x),y:Math.round(pl.y),v:+H(pl.vx,pl.vy).toFixed(1),left:Math.round(H(R.LEG[S.leg].e[0]-pl.x,R.LEG[S.leg].e[1]-pl.y)),car:pl.car&&pl.car.ty,hurt:pl.hurt,took:A.log,uns:A.uns,off:Math.round(A.off||0)}};
window.arm=(m,fast)=>{Object.assign(A,{mode:m,fast,rt:null,ph:0,log:[],t:null,off:0,st:0,un:0,uns:0,m:undefined,s2:0})}}"""
def start(p,**k):
    b,pg,L=_s(p,**k);pg.evaluate(ROUTER);pg.evaluate(AUTO,open('/home/claude/build/paths.json').read());return b,pg,L
def leg(pg,i,mode,fast=False,maxs=900,retry=4,quiet=False):
    pg.evaluate(f"()=>{{OSLO_RACE.S.full=false;OSLO_RACE.brief({i})}}");load(pg);pg.evaluate("()=>OSLO_RACE.count()");falls=[]
    pg.evaluate("([m,f])=>{for(let i=0;i<110;i++)OSLO.tick(.033);arm(m,f)}",[mode,fast])
    for a in range(retry):
        for _ in range(int(maxs/5)):
            load(pg);r=pg.evaluate("()=>go2(150)")
            if r['mode']!='run':break
        if r['mode']!='hurt':break
        falls.append((r['hurt'],r['clock'],r['x'],r['y']))
        pg.evaluate("()=>{for(let i=0;i<70;i++)OSLO.tick(.033);}");c=pg.evaluate("document.getElementById('card').innerText.slice(0,160)");falls[-1]=falls[-1]+(c.replace('\n',' / '),)
        pg.keyboard.press('Enter');pg.evaluate("async()=>{await new Promise(r=>setTimeout(r,550))}");pg.keyboard.press('Enter');load(pg);pg.evaluate("([m,f])=>{for(let i=0;i<110;i++)OSLO.tick(.033);arm(m,f)}",[mode,fast])
    return r,falls
if __name__=='__main__':
    with sync_playwright() as p:
        b,pg,L=start(p)
        for i in [int(x) for x in sys.argv[2].split(',')]:
            t=time.time();r,f=leg(pg,i,sys.argv[1],len(sys.argv)>3);print(sys.argv[1],'leg',i+1,r,'est',pg.evaluate(f"OSLO_RACE.LEG[{i}].est"),round(time.time()-t),'s');[print('   fall',x) for x in f]
            if r['mode']!='done':snap(pg,f'stuck{i}.png')
            sys.stdout.flush()
        print(L[:6]);b.close()
