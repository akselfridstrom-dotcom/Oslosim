# how far do triangles stick out of the 125 m cell they are listed in?
import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
W=open('/home/claude/site3/worker.js').read()
a="o[cellAt(x,y)].push(L[i],L[i+1],L[i+2])}return o};";assert W.count(a)==1
W=W.replace(a,"{const q=cellAt(x,y),X=(q&15)*125,Y=(q>>4)*125,g=(k,l,h)=>Math.max(l-Math.min(f[a+k],f[b+k],f[c+k]),Math.max(f[a+k],f[b+k],f[c+k])-h);const e=Math.max(g(0,X-500,X-375),g(1,Y-500,Y-375));m=Math.max(m,e);if(e>62)n++}"+a).replace("const cells=(L,V)=>{const o=","const OV=[],cells=(L,V)=>{let m=-1e9,n=0;const o=").replace("o[cellAt(x,y)].push(L[i],L[i+1],L[i+2])}return o};","o[cellAt(x,y)].push(L[i],L[i+1],L[i+2])}OV.push([Math.round(m),n,L.length/3]);return o};").replace("const o={ti,tj,","const o={ov:OV,ti,tj,")
MJ=open('/home/claude/site3/main.js').read().replace('function got(w,o){','function got(w,o){if(o.ov)(window.OVS=window.OVS||[]).push(o.ov);')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport={'width':900,'height':600});E=[];pg.on('pageerror',lambda e:E.append(str(e)));pg.on('console',lambda m:m.type=='error' and E.append(m.text[:200]))
    pg.route('**/worker.js',lambda r:r.fulfill(body=W,content_type='text/javascript'));pg.route('**/main.js',lambda r:r.fulfill(body=MJ,content_type='text/javascript'));pg.add_init_script("window.requestAnimationFrame=f=>0;");pg.goto('http://localhost:8126/index.html');pg.wait_for_function('window.OSLO_RACE',timeout=90000,polling=200)
    for x,y in [(-1200,0),(500,-1500),(-4000,500),(500,1500),(-2500,4500)]:
        pg.evaluate("([x,y])=>{const O=OSLO;if(!O.st.playing)O.begin();OSLO_RACE.S.mode='free';O.pl.reset();O.pl.x=x;O.pl.y=y;O.pl.busy=1e9;O.st.free={x,y};O.city.clear()}",[x,y])
        for _ in range(4):load(pg)
        print(x,y,pg.evaluate("()=>{const r=[];for(const t of window.OVS)t.forEach((o,i)=>{const q=r[i]||(r[i]=[-1e9,0,0]);q[0]=Math.max(q[0],o[0]);q[1]+=o[1];q[2]+=o[2]});window.OVS=[];return r.map((q,i)=>['water','foam','d1','d2','d3','bld','x','y'][i]+' max '+q[0]+' n>62: '+q[1]+'/'+q[2]).join(' | ')}"))
    print(E[:3]);b.close()
