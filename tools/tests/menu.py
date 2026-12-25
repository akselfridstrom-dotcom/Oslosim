import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for n,(w,h,m) in enumerate([(1100,760,0),(1440,860,0),(390,800,1)]):
        c=b.new_context(viewport={'width':w,'height':h},is_mobile=bool(m),has_touch=bool(m),device_scale_factor=1);pg=c.new_page();E=[];pg.on('pageerror',lambda e:E.append(str(e)));pg.on('console',lambda m:m.type=='error' and E.append(m.text))
        pg.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 0};");pg.goto('http://localhost:8126/index.html');pg.wait_for_function('window.OSLO_RACE',timeout=90000,polling=200)
        for _ in range(300):
            if pg.evaluate("()=>{OSLO.tick(.016);return OSLO.st.need===0&&!!OSLO.st.ready}"):break
            time.sleep(.1)
        pg.evaluate("()=>{for(let i=0;i<40;i++)OSLO.tick(.05);OSLO.frame(.016)}");pg.screenshot(path=f'/home/claude/city/mn{n}.png');print(E[:3])
        if m:
            pg.evaluate("()=>{OSLO_RACE.brief(0)}");time.sleep(.3)
            for _ in range(60):pg.evaluate("()=>OSLO.tick(.033)")
            pg.evaluate("()=>OSLO.frame(.016)");pg.screenshot(path='/home/claude/city/mn3.png')
            pg.evaluate("()=>{OSLO_RACE.count();for(let i=0;i<140;i++)OSLO.tick(.033);OSLO.frame(.016)}");pg.screenshot(path='/home/claude/city/mn4.png')
        c.close()
    b.close()
