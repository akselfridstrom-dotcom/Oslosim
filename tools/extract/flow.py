import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page();pg.on('pageerror',lambda e:print('ERR',str(e)[:900]))
    pg.add_init_script("window.requestAnimationFrame=f=>0;");pg.goto('http://localhost:8123/index.html');pg.wait_for_function('window.GTO',timeout=60000,polling=200)
    # autopilot along real streets with steering keys only: does the car drive and turn well?
    pg.evaluate("""()=>{GTO.st.playing=true;GTO.st.free=null;const K=(c,d)=>dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c}));window.ap={e:null};window.auto=n=>{const C=GTO.city,pl=GTO.pl;let hits=0,off=0,sp=0;for(let i=0;i<n;i++){
      if(!ap.e){const q=C.near(pl.x,pl.y,300,e=>e.k<=5&&!(e.f&4));ap.e=q.e;const w=C.at(q.e,q.s);ap.d=q.e.f&1||Math.cos(pl.a)*w.dx+Math.sin(pl.a)*w.dy>0?1:-1;ap.nx=C.next(ap.e,ap.d,0,5)}
      let q=C.near(pl.x,pl.y,40,e=>e===ap.e),s=q?(ap.d>0?q.s:ap.e.L-q.s):ap.e.L;if(s>ap.e.L-3){const x=ap.nx;if(!x){ap.e=null;continue}ap.e=x[0];ap.d=x[1];ap.nx=C.next(ap.e,ap.d,0,5);q=C.near(pl.x,pl.y,40,e=>e===ap.e);s=q?(ap.d>0?q.s:ap.e.L-q.s):0}
      const v=Math.hypot(pl.vx,pl.vy);let la=s+5+v*.5,e=ap.e,d=ap.d;if(la>e.L&&ap.nx){la-=e.L;[e,d]=ap.nx}const t=C.lane(e,d,Math.min(la,e.L),C.off(e,0)),df=Math.atan2(Math.sin(Math.atan2(t.y-pl.y,t.x-pl.x)-pl.a),Math.cos(Math.atan2(t.y-pl.y,t.x-pl.x)-pl.a));
      K('KeyA',df>.05);K('KeyD',df<-.05);const vt=Math.abs(df)>.35?6:13;K('KeyW',v<vt);K('KeyS',v>vt+3);pl.crash=0;C.traffic=C.traffic.filter(c=>Math.hypot(c.x-pl.x,c.y-pl.y)>12);GTO.tick(.016);if(pl.crash>1.5)hits++;if(!pl.on)off++;sp+=v}return [Math.round(pl.x),Math.round(pl.y),(sp/n*3.6).toFixed(0)+'km/h','hits',hits,'off',off,'z',pl.z.toFixed(1),GTO.meta.names[ap.e?ap.e.n:0]]}}""")
    for x,y in((7300,5400),(400,150)):
        pg.evaluate(f"()=>{{GTO.pl.place({x},{y});ap.e=null}}")
        for _ in range(100):
            if pg.evaluate("()=>{GTO.tick(.016);const p=GTO.pl;return [-120,0,120].every(a=>[-120,0,120].every(b=>GTO.world.tile(p.x+a,p.y+b)))}"):break
            time.sleep(.1)
        for _ in range(6):
            r=pg.evaluate("()=>auto(200)");time.sleep(.15)
            print(r)
    b.close()
