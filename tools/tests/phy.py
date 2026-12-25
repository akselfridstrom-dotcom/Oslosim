from rt import *
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';const O=OSLO;O.st.hold=false;O.pl.x=-930;O.pl.y=130;O.city.clear()}")
    for i in range(5):load(pg)
    print(pg.evaluate("""()=>{const O=OSLO,pl=O.pl,c=O.city,out={};const w0=O.world.mat;O.world.mat=()=>201;O.world.walls=()=>{};O.world.hitWalls=()=>0;O.world.parked=()=>{};pl.on=null;const I=(o={})=>({up:0,down:0,left:0,right:0,brake:0,...o});
    const quiet=()=>{c.traffic=[];c.idle=[];c.svc=[];c.trams=[];c.peds=[];c.B=[]};quiet();const sc=c.scan;c.scan=()=>{};
    const set=(ty,v,a=0)=>{pl.reset();pl.x=0;pl.y=0;pl.z=0;pl.a=a;pl.car={ty,c:[1,1,1],br:0};pl.vx=v*Math.cos(a);pl.vy=v*Math.sin(a)},run=(t,inp,f)=>{for(let i=0;i<t*60;i++){pl.step(1/60,inp);f&&f(i/60)}},V=()=>Math.hypot(pl.vx,pl.vy)*3.6;
    for(const sn of[0,1]){O.world.snow=sn;const k=sn?'snow ':'dry ';
     set(0,0);let t50=0,t100=0;run(14,I({up:1}),t=>{if(!t50&&V()>50)t50=t;if(!t100&&V()>100)t100=t});out[k+'car 0-50,0-100,14s']=[t50,t100,V()|0];
     set(0,50/3.6);run(4,I({down:1}),()=>{});set(0,50/3.6);let x=0,st=0;run(5,I({down:1}),t=>{if(!st&&pl.vx<.3){st=t;x=pl.x}});out[k+'stop from 50 (s,m)']=[st.toFixed(1),x.toFixed(1)];
     for(const v of[20,40,70]){set(0,v/3.6);run(1.5,I({up:.35,left:1}));out[k+'turn at '+v+' yaw,slip,spd']=[(pl.om).toFixed(2),pl.slip.toFixed(1),V()|0]}
     set(0,60/3.6);run(1.1,I({left:1,brake:1}));out[k+'handbrake turn deg,slip']=[pl.a*57|0,pl.slip.toFixed(1),V()|0];
     for(const[ty,v]of[[8,25],[8,40],[9,20]]){set(ty,v/3.6);run(1.5,I({left:1,up:1}));out[k+(ty===8?'bike ':'scooter ')+v+' turn']=[pl.om.toFixed(2),(pl.roll*57)|0,V()|0,pl.hurt&&pl.hurt.why];set(ty,v/3.6);run(1.5,I({left:1,brake:1}));out[k+(ty===8?'bike ':'scooter ')+v+' brake+turn']=[V()|0,pl.hurt&&pl.hurt.why]}}
    O.world.snow=0;
    // collisions
    const tgt=(ty,x,y,a)=>({ty,x,y,z:0,a,v:0,vx:0,vy:0,om:0,dyn:0,roll:0,pitch:0,c:[1,1,1],br:0});
    for(const[ty,v]of[[0,15],[0,28],[0,45],[8,12],[8,22],[9,20]]){quiet();set(ty,v/3.6);const q=tgt(1,8,.4,1.57);c.idle.push(q);let mo=0;run(1.6,I({up:1}),()=>{const h=pl.car&&touch2({...pl.body()},q);if(h)mo=Math.max(mo,h.d)});out['hit parked car '+(ty===0?'car':ty===8?'bike':'scooter')+' '+v]=[pl.hurt?pl.hurt.why+' '+pl.hurt.kmh:'ok','other moved '+Math.hypot(q.x-8,q.y-.4).toFixed(2),'overlap '+mo.toFixed(3)]}
    quiet();set(0,45/3.6);c.svc=[{mods:[{...tgt(5,12,0,1.57)}]}];run(1.5,I({up:1}));out['car into tram 45']=[pl.x.toFixed(1),pl.hurt&&pl.hurt.why+' '+pl.hurt.kmh];
    quiet();set(0,24/3.6);c.svc=[{mods:[{...tgt(5,12,0,1.57)}]}];run(2.5,I({up:1}));out['car into tram 24']=[pl.x.toFixed(1),pl.hurt&&pl.hurt.why];
    quiet();pl.reset();pl.x=0;pl.y=0;const q=tgt(0,-10,0,0);q.vx=9;q.v=9;c.B=[q];q.own=q;for(let i=0;i<120;i++){q.x+=9/60;pl.step(1/60,I())}out['stood still, hit at 32']=[pl.hurt&&pl.hurt.why+' '+pl.hurt.kmh];
    return out}"""));b.close()
