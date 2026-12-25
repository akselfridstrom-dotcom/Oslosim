import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);I=[]
    for w,h,m in[(390,780,1),(780,390,1),(1200,760,0),(620,700,0)]:
        c=b.new_context(viewport={'width':w,'height':h},is_mobile=bool(m),has_touch=bool(m));pg=c.new_page();pg.add_init_script("window.requestAnimationFrame=f=>0;");pg.goto('http://localhost:8126/index.html');pg.wait_for_function('window.OSLO_RACE',timeout=90000,polling=200)
        load(pg)
        def shot(n):
            pg.evaluate("()=>{for(let i=0;i<20;i++)OSLO.tick(.033);OSLO.frame();OSLO.hud();OSLO.frame()}");time.sleep(.5);print(w,h,n,pg.evaluate("""()=>{const e=document.getElementById('credit'),r=e.getBoundingClientRect(),q=e.querySelector('a').getBoundingClientRect(),t=document.elementFromPoint(q.x+q.width/2,q.y+q.height/2);const hit=[...document.querySelectorAll('#mini,#speed,#card,#ptp,#stick,#pads button,#hint,button')].filter(x=>{const a=x.getBoundingClientRect(),s=getComputedStyle(x);return a.width&&s.visibility!='hidden'&&!x.closest('#start')&&a.bottom>r.top+1&&a.top<r.bottom&&a.right>r.left&&a.left<r.right}).map(x=>x.id||x.textContent.slice(0,15));return['bottom gap',innerHeight-r.bottom,'left',r.left|0,'right',r.right|0,'on top',e.contains(t),'overlap',hit]}"""))
            pg.screenshot(path='/tmp/c.png',timeout=180000);I.append(Image.open('/tmp/c.png').convert('RGB'))
        shot('menu');pg.evaluate("()=>OSLO_RACE.brief(0)");load(pg);shot('brief');pg.evaluate("()=>{OSLO_RACE.count();for(let i=0;i<140;i++)OSLO.tick(.033)}");shot('play');pg.evaluate("()=>OSLO.act.map(true)");shot('map');c.close()
    b.close()
    H=780;W=sum(i.width for i in I[:4])
    s=Image.new('RGB',(3200,H+400+760+20));y=0
    for k in range(3):
        x=0
        for i in I[k*4:k*4+4]:
            if k==2:i=i.resize((790,500))
            s.paste(i,(x,y));x+=i.width+8
        y+=[790,400,0][k]
    s.save('lk.jpg',quality=84)
