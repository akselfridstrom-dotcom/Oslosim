import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1000,'height':700});pg.add_init_script("window.requestAnimationFrame=f=>0;");pg.goto('http://localhost:8126/index.html');pg.wait_for_function('window.OSLO_RACE',timeout=90000,polling=200)
    pg.evaluate("()=>{const u=Gfx.upload;window.TS=[];Gfx.upload=o=>{TS.push([o.ti,o.tj,o.gv.byteLength,o.gi.byteLength,o.bv.byteLength,o.bi.byteLength,o.tf.byteLength,o.seg.byteLength]);return u(o)};OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    for x,y in((-480,350),(-3500,6000),(-300,900),(3377,-4088),(-1944,2235),(540,-1270),(7404,5428)):
        pg.evaluate(f"()=>{{const O=OSLO;O.pl.x={x};O.pl.y={y};O.st.free={{x:{x},y:{y}}};O.st.zoom=1}}")
        for i in range(3):load(pg)
        t0=time.time()
        while pg.evaluate("()=>{OSLO.tick(.02);return OSLO.st.need}")>0 and time.time()-t0<60:time.sleep(.2)
    r=pg.evaluate("TS")
    for q in r:print(q[0],q[1],*[round(v/1e6,1) for v in q[2:]],'sum',round(sum(q[2:])/1e6,1))
    b.close()
