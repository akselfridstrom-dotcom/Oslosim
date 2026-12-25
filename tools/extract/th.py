from rt import *
with sync_playwright() as p:
    b,pg,L=start(p,1200,630);pg.evaluate("()=>{const O=OSLO;O.st.light=1;O.begin();O.st.hold=true;O.st.q=1;O.pl.car=null;O.pl.x=120;O.pl.y=-190;O.st.free={x:170,y:-130};O.st.tilt=true;O.st.zoom=5;for(let i=0;i<120;i++)O.tick(.05)}")
    for _ in range(200):
        if pg.evaluate("()=>{OSLO.tick(.02);return OSLO.st.need===0}"):break
        time.sleep(.15)
    pg.evaluate("()=>{for(let i=0;i<40;i++)OSLO.tick(.05);document.querySelectorAll('.hud,#tags').forEach(e=>e.style.display='none');const d=document.createElement('div');d.innerHTML='Oslo<br>Simulator';d.style.cssText='position:fixed;left:44px;bottom:26px;z-index:9;font:900 104px/.88 Overpass,Inter,sans-serif;letter-spacing:-.03em;color:#fff;text-shadow:0 4px 34px rgba(0,0,0,.65)';document.body.append(d)}")
    pg.evaluate("()=>{OSLO.frame();OSLO.frame()}");pg.screenshot(path='../site/thumb.jpg',type='jpeg',quality=86,timeout=180000);b.close()
