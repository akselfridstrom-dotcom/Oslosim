import sys,json,time,asyncio
from playwright.sync_api import sync_playwright
# usage: shot.py name x y h light snow tilt [w h]
jobs=json.loads(sys.argv[1]);W,H=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (1280,800)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':W,'height':H});logs=[]
    pg.on('console',lambda m:logs.append(m.type+': '+m.text[:1500]));pg.on('pageerror',lambda e:logs.append('ERR '+str(e)[:1500]))
    # hold the page's own loop: frames are stepped here
    pg.add_init_script("window.__raf=requestAnimationFrame;window.requestAnimationFrame=f=>0;")
    pg.goto('http://localhost:8123/index.html');t=time.time()
    try:pg.wait_for_function('window.GTO',timeout=60000,polling=200)
    except Exception as e:print('no start',e);print('\n'.join(logs));sys.exit()
    print('loaded',round(time.time()-t,1))
    for j in jobs:
        pg.evaluate("""j=>{const g=GTO,s=g.st;s.playing=true;document.getElementById('start').style.display='none';s.light=j.l||0;s.snow=!!j.s;s.tilt=!!j.t;s.q=j.q||1;if(j.x!==undefined){g.pl.place(j.x,j.y);g.city.traffic=[];g.city.trams=[];g.city.peds=[];g.city.warm=false}
          s.free=j.free===0?null:{x:j.x,y:j.y};s.zoom=(j.h||90)/64;s.h=64}""",j)
        for _ in range(400):
            n=pg.evaluate("()=>{GTO.tick(.016);const g=GTO,c=g.cam,r=Math.max(c.hx,c.hy)*1.3,[X,Y,,,T]=g.meta.grid;let m=0;for(const a of[-r,0,r])for(const b of[-r,0,r])if(!g.world.tile(c.x+a,c.y+b))m++;return m}")
            if n==0:break
            time.sleep(.1)
        pg.evaluate("n=>{for(let i=0;i<n;i++)GTO.tick(.05)}",j.get('n',90))
        t=time.time();st=pg.evaluate("()=>{GTO.frame();const g=Gfx.gl,p=new Uint8Array(4);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,p);return [Gfx.stats,g.getError(),GTO.city.traffic.length,GTO.city.trams.length,GTO.city.peds.length]}")
        
        if j.get('hud'):pg.evaluate("()=>{GTO.frame();GTO.hud()}");pg.screenshot(path=j['f'],timeout=120000)
        else:
            import base64
            open(j['f'],'wb').write(base64.b64decode(pg.evaluate("()=>{GTO.frame();return Gfx.cv.toDataURL('image/png').split(',')[1]}")))
        print(j['f'],st,round(time.time()-t,2))
    print('\n'.join(logs[:20]));b.close()
