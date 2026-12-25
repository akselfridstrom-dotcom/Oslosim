import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
P=[tuple(map(float,a.split(','))) for a in sys.argv[1:]]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport={'width':1100,'height':760})
    pg.add_init_script("window.requestAnimationFrame=f=>0;");pg.goto('http://localhost:8126/index.html');pg.wait_for_function('window.OSLO_RACE',timeout=90000,polling=200)
    for i,(x,y,z) in enumerate(P):
        pg.evaluate(f"()=>{{if(!OSLO.st.playing)OSLO.begin();OSLO_RACE.S.mode='free';const O=OSLO;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.busy=1e9;O.st.free={{x:{x},y:{y}}};O.st.zoom={z};O.city.clear();O.city.warm=false}}")
        for _ in range(200):
            if pg.evaluate("()=>{OSLO.tick(.016);return OSLO.st.need===0}"):break
            time.sleep(.1)
        pg.evaluate("()=>{for(let i=0;i<30;i++)OSLO.tick(.05)}");pg.evaluate("()=>new Promise(r=>{OSLO.tick(.016);r()})");pg.screenshot(path=f'/home/claude/city/lk{i}.png')
        print(pg.evaluate("""([x,y])=>{const C=OSLO.city,o=[],s=new Set();C.scan(x,y,16,(e,i,t,d)=>{if(s.has(e))return;s.add(e);o.push(['k'+e.k,'f'+e.f,'w'+e.w.toFixed(1),'L'+e.L.toFixed(0),'d'+d.toFixed(1),e.n].join(' '))});const W=[];OSLO.world.parked(x,y,14,(t,i,b)=>W.push(CAR[b.ty].n+' '+(b.x-x).toFixed(1)+','+(b.y-y).toFixed(1)));return o.join('; ')+' | P '+W.join('; ')}""",[x,y]))
    b.close()
