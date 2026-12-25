import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for name,vw,vh,touch in(('u1',1280,760,False),('u2',390,800,True)):
        c=b.new_context(viewport={'width':vw,'height':vh},has_touch=touch,is_mobile=touch);pg=c.new_page();L=[];pg.on('pageerror',lambda e:L.append(str(e)[:600]));pg.on('console',lambda m:L.append(m.text[:400]) if m.type=='error' else 0)
        pg.goto('http://localhost:8123/index.html');pg.wait_for_function("window.GTO",timeout=60000,polling=300);pg.evaluate("GTO.st.q=.6")
        pg.wait_for_function("!document.getElementById('go').disabled",timeout=200000,polling=500);pg.wait_for_function("[...GTO.tiles.values()].length>=2",polling=500,timeout=100000);time.sleep(4);pg.screenshot(path=name+'.png',timeout=180000)
        pg.evaluate("document.getElementById('go').click()");time.sleep(5);pg.screenshot(path=name+'b.png',timeout=180000);print(name,L,pg.evaluate("[GTO.st.playing,GTO.tiles.size,document.documentElement.scrollWidth]"));c.close()
    b.close()
