import json,time,math,sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1280,'height':800});logs=[]
    pg.on('console',lambda m:logs.append(m.text[:800]) if m.type=='error' else 0);pg.on('pageerror',lambda e:logs.append('ERR '+str(e)[:1200]))
    pg.add_init_script("window.requestAnimationFrame=f=>0;");pg.goto('http://localhost:8123/index.html');pg.wait_for_function('window.GTO',timeout=60000,polling=200)
    pg.evaluate("()=>{GTO.st.playing=true;document.getElementById('start').style.display='none'}")
    def load():
        for _ in range(300):
            if pg.evaluate("()=>{GTO.tick(.016);const c=GTO.cam;let m=0;for(const a of[-150,0,150])for(const b of[-150,0,150])if(!GTO.world.tile(c.x+a,c.y+b))m++;return m}")==0:break
            time.sleep(.1)
    load()
    # portals: list tunnel edges whose end node also joins an ordinary street
    info=pg.evaluate("""()=>{const C=GTO.city,R=C.R,o=[];for(const e of R.E)if(e.f&4&&e.k<=4&&e.L>60)for(const n of[e.a,e.b]){const f=C.adj[n].find(q=>!(q.f&4)&&q.k<=4&&q.L>40);if(f)o.push([e.i,f.i,n,R.nx[n],R.ny[n],GTO.meta.names[e.n],e.a===n?1:-1,e.f&1])}return o}""")
    print('portals',len(info));c=[q for q in info if math.hypot(q[3],q[4])<2500 and (q[6]==1 or not q[7])][:6];print(c)
    res=[]
    for q in c:
        r=pg.evaluate("""q=>{const[ei,fi,n]=q,C=GTO.city,R=C.R,pl=GTO.pl,f=R.E[fi],at=f.b===n?f.L-30:30,w=C.at(f,at),s=f.b===n?1:-1;GTO.st.free=null;pl.car={ty:0,c:[.5,.05,.02],br:0};pl.place(w.x,w.y);pl.x=w.x;pl.y=w.y;pl.a=Math.atan2(w.dy*s,w.dx*s);pl.z=w.z;pl.vx=pl.vy=0;C.traffic=[];return [pl.x,pl.y,pl.z]}""",q);load()
        out=pg.evaluate("""q=>{const C=GTO.city,pl=GTO.pl,e=C.R.E[q[0]];let was=0,s=0,inp=[];const d=q[6];for(let i=0;i<220;i++){C.traffic=[];
            // steer along the road
            const g=pl.tun?C.near(pl.x,pl.y,25,z=>z.f&4&&z.k<=4):C.near(pl.x,pl.y,25,z=>!(z.f&4)&&z.k<=4);let a=pl.a;if(g){const w=C.at(g.e,g.s);let h=Math.atan2(w.dy,w.dx);if(Math.cos(h-pl.a)<0)h+=Math.PI;a=h}
            pl.a=a;const v=14;pl.vx=Math.cos(a)*v;pl.vy=Math.sin(a)*v;GTO.tick(.016);if(pl.tun)was++}return [was,pl.tun,Math.round(pl.x),Math.round(pl.y)]}""",q)
        res.append((q[5],out))
        if out[1]and not any('t.png' in str(x) for x in res):
            pg.evaluate("()=>{for(let i=0;i<20;i++)GTO.tick(.05);GTO.frame();GTO.hud()}");pg.screenshot(path='t.png');res.append('t.png')
    print(res)
    # free driving with real keys for 25 simulated seconds
    pg.evaluate("()=>{GTO.pl.place(-735,395);GTO.city.traffic=[]}");load()
    pg.keyboard.down('KeyW');log=[]
    for i in range(12):
        if i%3==1:pg.keyboard.down('KeyA')
        else:pg.keyboard.up('KeyA')
        log.append(pg.evaluate("()=>{for(let i=0;i<60;i++)GTO.tick(.016);const p=GTO.pl;return [Math.round(p.x),Math.round(p.y),+p.z.toFixed(1),Math.round(Math.hypot(p.vx,p.vy)*3.6),GTO.world.mat(p.x,p.y),GTO.city.traffic.length,GTO.city.traffic.filter(c=>c.v<.2).length]}"))
    pg.keyboard.up('KeyW');pg.keyboard.up('KeyA');print(log)
    pg.evaluate("()=>{for(let i=0;i<100;i++)GTO.tick(.016)}");pg.keyboard.press('KeyE');print('on foot',pg.evaluate("()=>[GTO.pl.car===null,GTO.city.idle.length]"))
    pg.keyboard.press('KeyE');print('back in',pg.evaluate("()=>GTO.pl.car&&GTO.pl.car.ty"))
    # traffic health over a minute
    pg.evaluate("()=>{GTO.pl.place(-60,560)}");load();print('flow',pg.evaluate("()=>{const o=[];for(let i=0;i<60;i++){for(let k=0;k<30;k++)GTO.tick(.033);const T=GTO.city.traffic;o.push(T.length?+(T.reduce((a,c)=>a+c.v,0)/T.length*3.6).toFixed(0):0)}return o}"))
    t=time.time();pg.evaluate("()=>{for(let i=0;i<300;i++)GTO.tick(.016)}");print('tick ms',(time.time()-t)/300*1000)
    pg.evaluate("()=>{GTO.frame();GTO.hud()}");pg.screenshot(path='d.png')
    pg.evaluate("()=>{GTO.act.map(true);GTO.mapDraw()}");pg.screenshot(path='mp.png');print('\n'.join(logs[:10]));b.close()
