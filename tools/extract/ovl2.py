# counts how long any two vehicles overlap, over several busy places
import sys,time,json
from playwright.sync_api import sync_playwright
port=sys.argv[1];secs=int(sys.argv[2]) if len(sys.argv)>2 else 60
P=[('Jernbanetorget',40,150),('Majorstuen',-1944,2235),('Olaf Ryes plass',462,1420),('Stortingsgata',-700,390),('Carl Berner',1950,2050),('Bjorvika',330,-190),('Bislett',-900,1600)][:1]
JS="""([x,y,secs])=>{const O=OSLO,c=O.city;const R=[];let ov=0,veh=0,pairs={},maxd=0,vs=0,n=0;
const box=o=>({x:o.x,y:o.y,z:o.z,a:o.a,l:CAR[o.ty].l/2-.12,w:CAR[o.ty].w-.12,ty:o.ty});
const sat=(A,B)=>{const T=[A.x-B.x,A.y-B.y];let m=1e9;for(const[a,b]of[[A,0],[A,1],[B,0],[B,1]]){const n=b?[-Math.sin(a.a),Math.cos(a.a)]:[Math.cos(a.a),Math.sin(a.a)],r=q=>q.l*Math.abs(n[0]*Math.cos(q.a)+n[1]*Math.sin(q.a))+q.w*Math.abs(-n[0]*Math.sin(q.a)+n[1]*Math.cos(q.a)),o=r(A)+r(B)-Math.abs(T[0]*n[0]+T[1]*n[1]);if(o<=0)return 0;m=Math.min(m,o)}return m};
for(let i=0;i<secs*20;i++){O.tick(.05);const L=[];c.traffic.forEach((t,i)=>{if(!(t.e&&t.e.f&4)&&!t.tun)L.push([box(t),'car'+(t.id??i),t.v])});for(const s of[...c.svc,...c.trams])if(s.mods)for(const m of s.mods)if(!m.tun)L.push([box({...m,ty:s.ty}),'svc'+(s.l?s.l.i+':'+s.k:'r'),s.v]);
 for(const t of c.idle)if(CAR[t.ty].m>200)L.push([box(t),'idl'+(t._n??=Math.random()),0]);window.stk=c.traffic.filter(t=>t.wait>20).length;window.lat=Math.max(0,...c.svc.map(o=>O.bus.late?.(o.l,o.k)||0));window.mv=c.traffic.reduce((a,t)=>a+t.v,0)/(c.traffic.length||1);window.loose=c.idle.filter(t=>CAR[t.ty].m>200).length;for(const q of L)if(!(q[0].x+q[0].y+q[0].a+q[2]>-1e9))throw new Error('invalid position '+q[1]);veh+=c.traffic.length;n++;for(const q of L)vs+=q[2];
 for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const A=L[i],B=L[j];if(A[1]===B[1]||Math.abs(A[0].x-B[0].x)>22||Math.abs(A[0].y-B[0].y)>22||Math.abs(A[0].z-B[0].z)>2.5)continue;const d=sat(A[0],B[0]);if(d>.05){ov+=.05;maxd=Math.max(maxd,d);const k=(A[1].slice(0,3)+'-'+B[1].slice(0,3));pairs[k]=(pairs[k]||0)+.05;const z=A[1]+'|'+B[1]+' '+(A[0].x|0)+','+(A[0].y|0);window.zz=window.zz||{};if(!zz[z])zz[z]=[c.t.toFixed(1),d.toFixed(2),A[2].toFixed(1),B[2].toFixed(1),((A[0].a-B[0].a)*57)|0].join(' ')}}}
return{overlap_seconds_per_minute:+(ov/secs*60).toFixed(1),kinds:Object.fromEntries(Object.entries(pairs).map(([k,v])=>[k,+(v/secs*60).toFixed(1)])),deepest_m:+maxd.toFixed(2),cars:Math.round(veh/n),stuck:window.stk,worst_delay_s:Math.round(window.lat),mean_speed:+window.mv.toFixed(1),abandoned:window.loose}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page();E=[];pg.on('pageerror',lambda e:E.append(str(e.stack)[:700]))
    pg.add_init_script("window.requestAnimationFrame=f=>0;");pg.goto(f'http://localhost:{port}/index.html');pg.wait_for_function('window.OSLO_RACE',timeout=90000,polling=200)
    for _ in range(200):
        if pg.evaluate("()=>{OSLO.tick(.016);return !!OSLO.st.ready}"):break
        time.sleep(.1)
    pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    for n,x,y in P:
        pg.evaluate(f"()=>{{const O=OSLO;O.pl.car=null;O.pl.busy=1e9;O.pl.x={x};O.pl.y={y};O.pl.z=0;O.st.free={{x:{x},y:{y}}};O.st.zoom=2.4;O.city.traffic=[];O.city.trams=[];O.city.peds=[];O.city.warm=false}}")
        for _ in range(200):
            if pg.evaluate("()=>{OSLO.st.hold=true;OSLO.tick(.001);OSLO.st.hold=false;return OSLO.st.need===0}"):break
            time.sleep(.1)
        t=time.time();print(n,pg.evaluate(JS,[x,y,secs]),'sim cost',round((time.time()-t)/secs/20*1000,1),'ms/step',flush=True)
    print(json.dumps(pg.evaluate('()=>[self.zz,OSLO.bus.L.map((l,i)=>i+l.m+l.r+l.to)]'),ensure_ascii=False)[:2600]);print(E[:3]);b.close()
