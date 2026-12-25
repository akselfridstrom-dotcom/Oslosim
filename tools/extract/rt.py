import time,sys,json
from playwright.sync_api import sync_playwright
AUTO="""()=>{const O=OSLO,R=OSLO_RACE,S=R.S,pl=O.pl,K=(c,d)=>dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c}));window.K=K;
window.tap=c=>{K(c,1);K(c,0)};
// follow the pink/yellow guidance line with steering keys, like a player
window.go_=(n,o={})=>{let stuck=0,un=0;for(let i=0;i<n&&S.mode==='run';i++){
  if(pl.ride||pl.wait||pl.busy>0){O.tick(.033);continue}
  if(S.car&&!S.took&&!pl.car&&Math.hypot(S.car.x-pl.x,S.car.y-pl.y)<3.6)tap('KeyE');
  if(S.park&&pl.car&&pl.car.ty<8&&Math.hypot(S.park[0]-pl.x,S.park[1]-pl.y)<16){for(const c of['KeyW','KeyA','KeyD'])K(c,0);K('Space',1);for(let q=0;q<60;q++)O.tick(.033);K('Space',0);tap('KeyE')}
  const r=S.route,g=R.LEG[S.leg].e;let tx=g[0],ty=g[1];const v=Math.hypot(pl.vx,pl.vy);
  if(r){let b=1e9,s=0;for(let k=1;k<r.p.length;k++){const[ax,ay]=r.p[k-1],dx=r.p[k][0]-ax,dy=r.p[k][1]-ay,l=dx*dx+dy*dy||1e-9,t=Math.max(0,Math.min(1,((pl.x-ax)*dx+(pl.y-ay)*dy)/l)),d=Math.hypot(pl.x-ax-dx*t,pl.y-ay-dy*t);if(d<b){b=d;s=r.c[k-1]+Math.sqrt(l)*t}}
    const la=s+4+v*.6;let k=1;while(k<r.c.length-1&&r.c[k]<la)k++;const t=Math.min(1,(la-r.c[k-1])/((r.c[k]-r.c[k-1])||1));tx=r.p[k-1][0]+(r.p[k][0]-r.p[k-1][0])*t;ty=r.p[k-1][1]+(r.p[k][1]-r.p[k-1][1])*t}
  if(pl.car){const w=Math.atan2(ty-pl.y,tx-pl.x)-pl.a,df=Math.atan2(Math.sin(w),Math.cos(w)),vt=pl.car.ty<8?(Math.abs(df)>.3?6:15):(Math.abs(df)>.6?4:20);
    if(v<.5)stuck++;else stuck=Math.max(0,stuck-3);if(stuck>40){un=45;stuck=0}
    if(un-->0){K('KeyW',0);K('KeyS',1);K('KeyA',df<0);K('KeyD',df>0)}else{K('KeyS',0);K('KeyA',df>.06);K('KeyD',df<-.06);K('KeyW',v<vt)}K('ShiftLeft',!!o.sprint&&pl.puff>.3)}
  else{const l=Math.hypot(tx-pl.x,ty-pl.y)||1,ux=(tx-pl.x)/l,uy=(ty-pl.y)/l;const mv=Math.hypot(pl.x-(window.lx||0),pl.y-(window.ly||0));window.lx=pl.x;window.ly=pl.y;if(mv<.05)window.st_=(window.st_||0)+1;if(window.st_>12){window.st_=-22;window.sd=-(window.sd||1)}const q=window.st_<0?(window.st_++,window.sd):0,UX=q?-uy*q:ux,UY=q?ux*q:uy;K('KeyD',UX>.38);K('KeyA',UX<-.38);K('KeyW',UY>.38);K('KeyS',UY<-.38);K('ShiftLeft',pl.puff>.3)}
  O.tick(.033)}
  for(const c of['KeyW','KeyA','KeyS','KeyD','ShiftLeft'])K(c,0);
  return{mode:S.mode,clock:+S.clock.toFixed(1),pen:S.pen,x:Math.round(pl.x),y:Math.round(pl.y),v:+Math.hypot(pl.vx,pl.vy).toFixed(1),left:Math.round(Math.hypot(R.LEG[S.leg].e[0]-pl.x,R.LEG[S.leg].e[1]-pl.y)),car:pl.car&&pl.car.ty,ride:pl.ride&&pl.ride.l.m+pl.ride.l.r}}}"""
def start(p,w=1280,h=800,**k):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':w,'height':h},**k);pg=c.new_page();L=[]
    pg.on('console',lambda m:L.append(m.text[:500]) if m.type in('error','warning') and 'GPU stall' not in m.text and '404' not in m.text and 'font' not in m.text and 'ERR_' not in m.text else 0);pg.on('pageerror',lambda e:L.append('ERR '+str(e.stack)[:900]))
    pg.add_init_script("window.requestAnimationFrame=f=>0;");pg.goto('http://localhost:8123/index.html')
    pg.wait_for_function('window.OSLO_RACE',timeout=90000,polling=200)
    for _ in range(300):
        if pg.evaluate("()=>{OSLO.tick(.016);return !!OSLO.st.ready}"):break
        time.sleep(.1)
    pg.evaluate(AUTO);return b,pg,L
def load(pg):
    for _ in range(300):
        if pg.evaluate("()=>{OSLO.tick(.001);const c=OSLO.cam;return [-150,0,150].every(a=>[-150,0,150].every(b=>OSLO.world.tile(c.x+a,c.y+b)))}"):break
        time.sleep(.08)
def snap(pg,f):pg.evaluate("()=>{OSLO.frame();OSLO.hud();OSLO.frame()}");pg.screenshot(path=f,timeout=180000)
def run(pg,maxs=900,**o):
    r=None
    for i in range(int(maxs/6)):
        load(pg);r=pg.evaluate("o=>go_(180,o)",o)
        if r['mode']!='run':break
    return r
