import sys
SRC='/tmp/p/';OUT='/home/claude/site/';bad=[]
class F:
    def __init__(s,n):s.n=n;s.t=open(SRC+n).read()
    def r(s,a,b,n=1):
        c=s.t.count(a)
        if c!=n:bad.append((s.n,c,a[:120]));return
        s.t=s.t.replace(a,b)
    def cut(s,a,b,new):
        i=s.t.find(a);j=s.t.find(b,i) if i>=0 else -1
        if i<0 or j<0:bad.append((s.n,'cut',i,j,a[:80],b[:60]));return
        s.t=s.t[:i]+new+s.t[j:]
R=F('race.js');r=R.r;cut=R.cut
r("// The race: ten legs in a row, each starting where the last one ended. Times count per leg and in total.","// The race: ten legs in a row, each starting on foot where the last one ended. The players find their own way.")
r("VIA=['On foot','Bike','Skateboard'","VIA=['On foot','Bike','E-scooter'")
cut("const router=new Router(city)","let mem=","const S={mode:'menu',full:false,leg:0,clock:0,pen:0,lost:0,tries:0,times:[],via:[],trace:[],cd:0,riv:[],used:new Set(),live:null,over:0,cool:0,wp:[],wi:0,hurtT:0};\n// times from before these rules stay in storage but are not compared\n")
r("let mem={best:[],tot:0,run:null}","let mem={best:[],tot:0,run:null,wp:{}}")
r("localStorage.getItem('oslo-race')","localStorage.getItem('oslo-race-2')");r("localStorage.setItem('oslo-race',","localStorage.setItem('oslo-race-2',")
r("localStorage.getItem('oslo-ghost-'+S.leg)","localStorage.getItem('oslo-ghost2-'+S.leg)");r("localStorage.setItem('oslo-ghost-'+i","localStorage.setItem('oslo-ghost2-'+i")
r("const goal=()=>S.mode==='run'||S.mode==='count'?LEG[S.leg].e:null,away","const away")
r("hooks.goal=goal;hooks.racing=()=>S.mode==='run'||S.mode==='count'||S.mode==='brief'||S.mode==='done';","hooks.racing=()=>/^(run|count|brief|done|hurt)$/.test(S.mode);\n// metro exits follow the player's own plan, otherwise the nearest stairs\nhooks.exit=()=>S.wp[S.wi]||null;")
r("peers:[],seen:new Set()","peers:[],raw:{},seen:new Set()")
r("for(const q of s.docs){const v=q.data()||{},ok","for(const q of s.docs){const raw=q.data()||{},v=raw.v2||{},ok")
r("this.times.set(q.id,{l:LEG","this.raw[q.id]=raw;this.times.set(q.id,{l:LEG")
r(".set({l,m,tot,at:Date.now()})",".set({...(this.raw[this.id]||{}),v2:{l,m,tot,at:Date.now()}})")
r("'/legs/'+(i+1)","'/legs/r2-'+(i+1)",2)
r("tot:Math.round(sum(S.times)+(S.mode==='run'?S.clock+S.pen:0))","tot:Math.round(sum(S.times)+S.lost+(S.mode==='run'?S.clock+S.pen:0))")
r("st.playing=false;st.hold=false;st.route=null;pl.wait","st.playing=false;st.hold=false;pl.hurt=null;pl.down=0;pl.wait")
r("st.hold=false;pl.car=null;pl.place(O.MARK[0][1]-120,O.MARK[0][2]+120,false);pl.car=null;say('Explore: E for cars and bikes, Q for the skateboard, R at a stop',4200)","st.hold=false;S.wp=[];S.wi=0;pl.place(O.MARK[0][1]-120,O.MARK[0][2]+120);say('Explore: E takes a bike, scooter or car, R rides from a stop',4200)")
r("hooks.free=()=>{S.mode='free';","hooks.free=()=>{S.mode='free';S.wp=[];S.wi=0;st.hold=false;card(null);")
r("26000);joinLive(id,20)}","66000);joinLive(id,LOBBY)}")
r("let inv=0;function invite","const LOBBY=60,BETWEEN=45;function invite");r("inv=20;const t0","const t0");r("const l=20-(performance","const l=LOBBY-8-(performance");r("Math.max(3,20-(performance","Math.max(8,LOBBY-(performance")
r("nx=()=>brief(i+1,S.live?12:0)","nx=()=>brief(i+1,S.live?BETWEEN:0)")
cut("function brief(i,left=0){","function finish(){","""function brief(i,left=0){
  const g=LEG[i];S.mode='brief';S.tries=0;S.leg=i;S.lost=0;S.wp=(mem.wp[i]||[]).map(p=>p.slice());enter();document.body.classList.add('race');place(i);
  card(c=>{
    c.append(el('p','over',S.full?'Leg '+(i+1)+' of 10':'Leg '+(i+1)+', single race'),el('h2','',cap(g.a)+' to '+g.b));
    const rec=Net.record(i),m=mem.best[i];c.append(el('p','',[g.km.toFixed(1)+' km',m?'your best '+fmt(m.t):'',rec?'record '+fmt(rec.t)+' by '+(rec.id===Net.id?'you':Net.name(rec.id)):''].filter(Boolean).join(' · ')));
    c.append(el('p','rules','You start on foot: find a bike, scooter, car or stop on the way. Set your own waypoints on the map, because nothing else will show you the route. Crash or fall, and the leg starts again.'),el('p','dim','For comparison: about '+fmt(g.est.bike,0)+' by bike, '+fmt(g.est.car,0)+' by car, '+fmt(g.est.pt,0)+' by public transport.'));
    const w=el('p','ask','');c.append(w);const B=el('div','btns'),mk=(x,f,k)=>{const b=el('button','sec'),t=el('span','',x);b.append(el('kbd','',k),t);b.onclick=f;B.append(b);return b},pb=mk('',()=>O.act.map(true),'M'),go=mk('Start leg',()=>count(),'Enter');c.append(B);
    S.paint=()=>{const n=S.wp.length;pb.lastChild.textContent=n?'Change route on the map':'Plan route on the map';pb.className=n?'sec':'pri';go.className=n?'pri':'sec';w.textContent=(left?'Everyone starts in '+Math.ceil(Math.max(0,auto))+' s. ':'')+(n?n+(n===1?' waypoint':' waypoints')+' set.':'No waypoints set.')};
    if(left){go.style.display='none';autoFn=t=>{S.paint();if(t<=0){O.act.map(false);count()}}}
    S.paint();return k=>{if(k==='Enter'||k==='Space'){if(!left)count();return true}}});
  if(left){auto=left;S.paint()}
}
// put the player at the start of a leg, on foot, with the city as it was
function place(i){
  const g=LEG[i];S.clock=0;S.pen=0;S.riv=[];S.used.clear();S.wi=0;S.over=S.cool=0;st.hold=true;st.free=null;st.zoom=1;panel(null);
  pl.reset();Object.assign(pl,{x:g.s[0],y:g.s[1],z:0,road:null,puff:1});pl.a=Math.PI/2;city.clear();O.restock();bus.t=0;bus.D.clear();bus.N.clear();
  Net.ghost(i).then(v=>{if(v&&S.leg===i&&S.mode!=='menu'&&!S.riv.some(r=>r.c===v.c))S.riv.push(v)});
  g.riv.forEach(([t,p],i)=>{const k=RIVAL[i][3]||1;S.riv.push({n:RIVAL[i][0],c:RIVAL[i][1],t:t*k,p,k})});
  try{const o=JSON.parse(localStorage.getItem('oslo-ghost2-'+i)||'null');if(o)S.riv.push({n:'Your best',c:'#c9a2ff',t:o.t,p:o.p})}catch(e){}
}
function count(){card(null);S.mode='count';S.cd=3.2;S.trace=[];bus.t=0}
// hurt: the leg has to be run again from its start
function restart(){S.tries++;place(S.leg);count()}
function hurtCard(){
  const h=pl.hurt||{why:'You got hurt',kmh:0},t=S.clock+S.pen;st.hold=true;if(S.live)S.lost+=t;
  card(c=>{c.append(el('p','over','Leg '+(S.leg+1)+' stopped after '+fmt(t)),el('h2','','You got hurt'),el('p','',h.why+(h.kmh>3?' at '+h.kmh+' km/h':'')+'.'),el('p','rules','The leg starts again from '+LEG[S.leg].a+(S.live?', and the lost time counts in your total.':'.')));
    const t0=performance.now(),B=el('div','btns'),mk=(x,f,p,k)=>{const b=el('button',p?'pri':'sec');if(k)b.append(el('kbd','',k));b.append(el('span','',x));b.onclick=f;B.append(b)};mk('Restart leg',restart,true,'Enter');
    mk('Change route first',()=>{S.tries++;place(S.leg);card(null);S.replan=true;S.mode='brief';S.paint=null;O.act.map(true)},false);mk('Menu',toMenu,false);c.append(B);
    return k=>{if(k==='Enter'||k==='Space'){if(performance.now()-t0>500)restart();return true}}});
}
""")
r("st.hold=true;st.route=null;panel(null);pl.vx=pl.vy=0;","st.hold=true;panel(null);pl.vx=pl.vy=0;")
r("S.times[i-(S.full?0:i)]=t;","S.times[i-(S.full?0:i)]=t+S.lost;")
r("' s of speeding fines.':'')));","' s of speeding fines.':'')+(S.tries?' '+S.tries+(S.tries===1?' restart':' restarts')+(S.lost?', '+fmt(S.lost)+' lost.':'.'):'')));")
r("auto=15;autoFn=v=>{w.textContent='Next leg in '+Math.ceil(Math.max(0,v))+' s';","auto=12;autoFn=v=>{w.textContent='On to the next leg in '+Math.ceil(Math.max(0,v))+' s';")
r("!old?'First time on this leg.'","!old?'Your first finish on this leg.'")
r("if(pl.ride||pl.busy>0||pl.wet>0)return;","if(pl.ride||pl.busy>0||pl.down)return;")
r("if(pl.car){if(pl.car.ty===9)pl.board();else{const m=pl.toggle();if(m||pl.car){say(m||'Brake first');return}}}","if(pl.car){const m=pl.toggle();if(m||pl.car){say(m||'Brake first');return}}")
r("n=bus.next(r),g=goal();","n=bus.next(r),g=S.wp[S.wi],gn=S.wi+1;")
r("bi=bs&&bs.d<away()-100?bs.j:-1;","bi=bs&&bs.d<Math.hypot(g[0]-pl.x,g[1]-pl.y)-100?bs.j:-1;")
r("(i===bi?' (closest to the finish)':'')","(i===bi?' (closest to your waypoint '+gn+')':'')")
r("fmt(Math.max(1,l.ph+r.k*l.H+l.A[i]-bus.t),0)","fmt(Math.max(1,l.ph+r.k*l.H+l.A[i]+bus.late(l,r.k)-bus.t),0)")
r("const g=goal(),me=g?away():0;","const g=S.wp[S.wi],gn=S.wi+1,me=g?Math.hypot(g[0]-pl.x,g[1]-pl.y):0;")
r("w.n+' is '+km(w.d)+' from the finish'","w.n+' is '+km(w.d)+' from your waypoint '+gn")
r("panel(null);S.rt=0;say(pl.busy>0?pl.why:'You got off. Q for the skateboard',1800)","panel(null);say(pl.busy>0?pl.why:'You got off',1800)")
r("return!!(pl.wait||pl.busy>0||st.hold)}","return!!(pl.wait||pl.busy>0||st.hold||pl.down)}")
cut("// ---------- guidance","const pos=(r,t)=>","""// ---------- the player's own waypoints: the only guidance there is
const saveWp=()=>{if(hooks.racing()){mem.wp[S.leg]=S.wp.map(p=>p.map(Math.round));keep()}if(S.mode==='brief')S.paint?.();S.tool?.()};
let held=-1;const nearWp=(x,y,r)=>{let b=-1,d=r;S.wp.forEach((p,i)=>{const q=Math.hypot(p[0]-x,p[1]-y);if(q<d){d=q;b=i}});return b};
hooks.grab=(x,y,s)=>hooks.racing()&&(held=nearWp(x,y,16/s))>=0;
hooks.drag=(x,y)=>{if(S.wp[held])S.wp[held]=[x,y]};
hooks.drop=click=>{if(click&&S.wp[held]){S.wp.splice(held,1);if(held<S.wi)S.wi--}held=-1;saveWp()};
hooks.point=(x,y,s)=>{if(S.mode==='done'||S.mode==='hurt'||S.wp.length>39)return;
  // a click on the line between two waypoints puts one in between
  let at=S.wp.length;for(let i=Math.max(1,S.wi);i<S.wp.length;i++){const[a,b]=S.wp[i-1],dx=S.wp[i][0]-a,dy=S.wp[i][1]-b,t=clamp(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1),0,1);if(Math.hypot(x-a-dx*t,y-b-dy*t)<9/s){at=i;break}}S.wp.splice(at,0,[x,y]);saveWp()};
""")
r("S.t=0;let tr=0,rib=0;","S.t=0;")
r("S.mode='run';st.hold=false;S.took=false;","S.mode='run';st.hold=false;")
r("S.used.add(m===5?3:m);if(pl.car&&pl.car.ty<8)S.took=true;","S.used.add(m===5?3:m);")
r("    if(!pl.ride&&!pl.wait&&!(pl.busy>0)&&away()<14){finish();return}\n    if(!pl.ride&&!pl.wait&&S.t>S.rt&&(!S.route||S.rmode!==m||S.offR>40))plan();\n","    if(pl.hurt){S.mode='hurt';S.hurtT=1.7;st.ff=false;panel(null);pl.wait=null;if(st.map)O.act.map(false);return}\n    for(let i=S.wi;i<S.wp.length;i++)if(Math.hypot(S.wp[i][0]-pl.x,S.wp[i][1]-pl.y)<18){S.wi=i+1;break}\n    if(!pl.ride&&!pl.wait&&!(pl.busy>0)&&away()<14){finish();return}\n")
r("  if((S.mode==='run'||S.mode==='count')&&!pl.ride){if((rib-=real)<=0){rib=.12;ribbon()}}else st.route=null;\n","  if(S.mode==='hurt'&&S.hurtT>0&&(S.hurtT-=real)<=0)hurtCard();\n  if(S.mode==='free'&&pl.hurt&&pl.down>1.7){const w=pl.hurt.why;pl.place(pl.x,pl.y);say(w+'. In a race you would start the leg again',3200)}\n")
r("if(run)tag('fin',cap(g.b)+' · '+km(away()),g.e[0],g.e[1],6,'fin','',true)}","if(run)tag('fin','Finish: '+g.b,g.e[0],g.e[1],6,'fin','')}")
r("  if(run&&S.car&&!S.took)tag('car','Your car · '+km(Math.hypot(S.car.x-pl.x,S.car.y-pl.y)),S.car.x,S.car.y,2,'fin','',true);\n","  if(run)for(let i=S.wi;i<S.wp.length;i++){const[x,y]=S.wp[i];if(see(x,y))add(12,x,y,Math.sin(S.t*3)*.15,S.t,[.95,.10,.50],0,0,0,0,0);if(i===S.wi)tag('wp',(i+1)+' · '+km(Math.hypot(x-pl.x,y-pl.y)),x,y,5,'way','',true)}\n")
r("{add(0,p.x,p.y,p.z,p.a,c,0);beams(p.x,p.y,p.a,0,0)}else who(p.m,p.x,p.y,p.z,p.a,c,S.clock*(p.m?9:12),c)","{add(0,p.x,p.y,p.z,p.a,c,0,0,0,1);beams(p.x,p.y,p.a,0,0)}else who(p.m,p.x,p.y,p.z,p.a,c,S.clock*(p.m?9:12),c,0,1)")
r("add(clamp(v.ty|0,0,7),s.x,s.y,s.z,s.a,c,0);else who(clamp(v.m|0,0,2),s.x,s.y,s.z,s.a,c,s.ph,c)","add(clamp(v.ty|0,0,7),s.x,s.y,s.z,s.a,c,0,0,0,1);else who(clamp(v.m|0,0,2),s.x,s.y,s.z,s.a,c,s.ph,c,0,1)")
r("S.full?'total '+fmt(sum(S.times)+S.clock+S.pen):''","S.full?'total '+fmt(sum(S.times)+S.lost+S.clock+S.pen):''");r("S.pen?'fines +'+S.pen+' s':''].filter","S.pen?'fines +'+S.pen+' s':'',S.tries?'try '+(S.tries+1):''].filter")
r("v.tx||(v.t?fmt(v.t,0):v.d>1e7?'':km(v.d))","v.tx||(v.t?fmt(v.t,0):'')")
cut("if(S.mode==='run'&&S.park&&","if(s.length&&slow)","")
r("else if(!pl.car||pl.car.ty===9){let b=5,n='';for(const c of city.idle){const d=Math.hypot(c.x-pl.x,c.y-pl.y);if(d<b){b=d;n=c.ty===8?'Take a bike':'Take the car'}}","else if(!pl.car){let b=4.2,n='';for(const c of city.idle){const d=Math.hypot(c.x-pl.x,c.y-pl.y)-(c.ty<8?1:0);if(d<b){b=d;n=c.ty===8?'Take a bike':c.ty===9?'Take the e-scooter':'Take the car'}}")
r("parked(pl.x,pl.y,5,(t,i,c)=>{const d=Math.hypot(c.x-pl.x,c.y-pl.y);","parked(pl.x,pl.y,5,(t,i,c)=>{const d=Math.hypot(c.x-pl.x,c.y-pl.y)-1;")
cut("  const r=S.route;if(r&&(S.mode==='run'","  for(const s of bus.signs(cam.x,cam.y,280))","  const on=S.mode==='run'||S.mode==='count';if(on&&S.wp[S.wi]){c.strokeStyle='#ff2f92';c.lineWidth=4;c.setLineDash([10,8]);c.beginPath();c.moveTo(X(pl.x),Y(pl.y));for(let i=S.wi;i<S.wp.length;i++)c.lineTo(X(S.wp[i][0]),Y(S.wp[i][1]));c.stroke();c.setLineDash([])}\n  const dot=(L,f,r)=>{c.fillStyle=f;for(const b of L)if(Math.abs(b[0]-cam.x)<280&&Math.abs(b[1]-cam.y)<280){c.beginPath();c.arc(X(b[0]),Y(b[1]),r,0,7);c.fill()}};dot(bus.kicks,'#12a35a',3.5);dot(bus.bikes,'#1c62b5',6);\n")
cut("  if(S.mode==='run')for(const r of S.riv)if(S.clock<r.t&&r.x!==undefined)","hooks.mapOpen=","""  if(on)for(let i=S.wi;i<S.wp.length;i++)pin(c,X(S.wp[i][0]),Y(S.wp[i][1]),i+1,11)};
function pin(c,x,y,n,r,old){c.save();c.fillStyle=old?'#8b8f98':'#ff2f92';c.strokeStyle='#fff';c.lineWidth=2;c.beginPath();c.arc(x,y,r,0,7);c.fill();c.stroke();c.fillStyle='#fff';c.font='900 '+Math.round(r*1.25)+'px Overpass,sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText(n,x,y+1);c.restore()}
""")
cut("hooks.mapOpen=","hooks.map=","""hooks.mapOpen=(h,M)=>{
  const R=hooks.racing(),U=$('bUndo'),C=$('bClear');S.tool=()=>{U.style.display=C.style.display=hooks.racing()&&S.wp.length?'':'none'};S.tool();$('bClose').textContent=S.replan?'Start leg':R?'Done':'Close';
  h.textContent=R?(S.mode==='run'?'The clock is running. ':'')+'Click to set waypoints in order. Drag one to move it, click it to remove it.':'Click anywhere to go there. Drag and scroll to look around.';
  if(S.mode==='brief'){const g=LEG[S.leg];M.x=(g.s[0]+g.e[0])/2;M.y=(g.s[1]+g.e[1])/2;M.s=clamp(Math.min((innerWidth-140)/(Math.abs(g.s[0]-g.e[0])+200),(innerHeight-240)/(Math.abs(g.s[1]-g.e[1])+200)),.1,.9)}else if(R)M.s=Math.max(M.s,.4)};
$('bUndo').onclick=()=>{S.wp.pop();S.wi=Math.min(S.wi,S.wp.length);saveWp()};$('bClear').onclick=()=>{S.wp=[];S.wi=0;saveWp()};
hooks.mapClose=()=>{if(S.replan){S.replan=false;if(S.mode==='brief')count()}};
""")
cut("  if(hooks.racing()){const r=S.route;","  if(s>.11){","")
r("if(s>.16)lab(q.n,x,y,l.M.c,'#fff')}}};\nmenu();","""if(s>.16)lab(q.n,x,y,l.M.c,'#fff')}}
  const dots=(L,f,r)=>{c.fillStyle=f;c.strokeStyle='#fff';c.lineWidth=1.2;for(const b of L){const x=X(b[0]),y=Y(b[1]);if(x<0||y<0||x>innerWidth||y>innerHeight)continue;c.beginPath();c.arc(x,y,r,0,7);c.fill();if(r>3)c.stroke()}};
  if(s>.3)dots(bus.kicks,'#12a35a',Math.min(5,1.5+s*3));if(s>.14)dots(bus.bikes,'#1c62b5',Math.min(7,3+s*5));
  if(hooks.racing()){const g=LEG[S.leg];
    if(S.wp.length){c.strokeStyle='#ff2f92';c.lineWidth=3.5;c.setLineDash([12,8]);c.beginPath();S.wp.forEach((p,i)=>i?c.lineTo(X(p[0]),Y(p[1])):c.moveTo(X(p[0]),Y(p[1])));c.stroke();c.setLineDash([])}
    for(const[p,t,k]of[[g.s,'Start: '+g.a,'#fff'],[g.e,'Finish: '+g.b,'#ffd23c']]){const x=X(p[0]),y=Y(p[1]);c.fillStyle=k;c.strokeStyle='#16181c';c.lineWidth=2;c.beginPath();c.arc(x,y,9,0,7);c.fill();c.stroke();const w=c.measureText(t).width+16;c.fillStyle=k;c.beginPath();c.roundRect(x+13,y-12,w,24,5);c.fill();c.fillStyle='#16181c';c.fillText(t,x+21,y+1.5)}
    S.wp.forEach((p,i)=>pin(c,X(p[0]),Y(p[1]),i+1,12,i<S.wi))}
  // what the coloured dots mean
  const K=[['#1c62b5','City bikes',s>.14],['#12a35a','E-scooters',s>.3],...Object.values(MODE).map(m=>[m.c,m.n,true])].filter(k=>k[2]);let y=innerHeight-22-K.length*21;c.fillStyle='rgba(14,18,24,.82)';c.beginPath();c.roundRect(14,y-4,132,K.length*21+14,7);c.fill();y+=14;for(const[f,t]of K){c.fillStyle=f;c.beginPath();c.arc(29,y,5.5,0,7);c.fill();c.fillStyle='#fff';c.fillText(t,43,y+1.5);y+=21}};
menu();""")
r("self.OSLO_RACE={S,Net,mem,brief,count,finish,toMenu,openStops,plan,pos,LEG}","self.OSLO_RACE={S,Net,mem,brief,count,finish,restart,toMenu,openStops,pos,LEG}")
T=F('transit.js');k=T.t.index("// ---------- route finding on the street network");open('/home/claude/build/router.js','w').write(T.t[k:]);T.t=T.t[:k]
M=F('main.js')
M.r(",get('paths.json')]","]");M.r("[m,roads,tx,mp,tr,rc,wk]","[m,roads,tx,mp,tr,rc]");M.r("paths:new City(parseRoads(wk),m.grid),MARK,docks}","MARK,docks,restock}")
M.r("hooks.point(M.x+(e.clientX-innerWidth/2)/M.s,M.y-(e.clientY-innerHeight/2)/M.s);","hooks.point(M.x+(e.clientX-innerWidth/2)/M.s,M.y-(e.clientY-innerHeight/2)/M.s,M.s);")
M.r("mapOpen()}else mapDirty=false}","mapOpen()}else{mapDirty=false;hooks.mapClose?.()}}")
M.r("function docks(){","// every bike, scooter and parked car back where it was\nfunction restock(){city.idle=[];dock.clear();dockT=0;for(const[t,i,x]of city.taken)t.cars[i*6]=x;city.taken=[]}\nfunction docks(){")
M.r("route:st.route||null,rx:st.rx||0,ry:st.ry||0,","")
Z=F('sim.js');Z.r("t.cars[i*6]=-1e6","C.take(t,i)",2);Z.r("this.threats=[];this.agents=[]","this.threats=[];this.taken=[];this.agents=[]");Z.r("  clear(){","  take(t,i){this.taken.push([t,i,t.cars[i*6]]);t.cars[i*6]=-1e6}\n  clear(){")
H=F('index.html');w=H.r
w('<button id="pS">Board</button>','')
w("Players cycle, skateboard, drive, walk or ride the real tram, metro and bus lines, against pace rivals, record ghosts and other players online.","Players start on foot, find bikes, e-scooters, cars or the real tram, metro and bus lines, and plan the route with their own waypoints. A crash or fall restarts the leg.")
w("Race through the real Oslo, landmark to landmark. Ten legs, each starting where the last one ended. Bike, skateboard, drive, or catch the tram, metro and bus.","Race through the real Oslo, landmark to landmark. Ten legs, each starting on foot where the last one ended. Plan your own route, then find a bike, scooter, car or tram on the way. Crash or fall, and the leg starts again.")
w("<span><kbd>E</kbd>car or bike</span><span><kbd>Q</kbd>skateboard</span>","<span><kbd>E</kbd>take bike, scooter or car</span>");w("<span><kbd>M</kbd>map</span></div>","<span><kbd>M</kbd>map and waypoints</span></div>")
w('<button class="x" id="bClose">Close</button></div>','<div class="tools"><button id="bUndo">Undo</button><button id="bClear">Clear</button><button class="x" id="bClose">Close</button></div></div>')
w("#map .x{","#map .tools{display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end}#map .tools button:not(.x){background:var(--panel);border-radius:7px;min-height:44px;padding:4px 16px 2px;font-weight:700}\n#map .x{")
w(".tag.veh{",".tag.way{background:#ff2f92;color:#fff;font-weight:900;font-size:16px;padding:7px 12px 4px}.tag.veh{")
H.cut(".opts{display:grid",".res{columns:2",".rules{max-width:62ch}#card .dim{color:#c3ccd6;font-size:15px}.btns kbd{border-color:currentColor;opacity:.75}\n")
w(".opts{grid-template-columns:repeat(2,minmax(0,1fr))}","");w(".opt{padding:9px 10px 6px}","");w(".opt kbd,.dep kbd{display:none}",".btns kbd,.dep kbd{display:none}")
for b in bad:print(b)
if not bad:
    for f in(R,T,M,Z,H):open(OUT+f.n,'w').write(f.t)
    print('written')
