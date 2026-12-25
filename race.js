// The race: ten legs in a row, each starting on foot where the last one ended. The players find their own way.
function Race(O){
const{st,city,pl,bus,world,hooks,say,cam,inp,touch}=O,LEG=O.race.legs,$=i=>document.getElementById(i),el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e};
const fmt=(t,d=1)=>{if(!(t>0))return'–';t=d?Math.floor(t*10+1e-6)/10:Math.round(t);const m=Math.floor(t/60),s=t-m*60;return m+':'+(s<10?'0':'')+s.toFixed(d)},cap=s=>s[0].toUpperCase()+s.slice(1),km=d=>d<1000?Math.round(d/10)*10+' m':(d/1000).toFixed(1)+' km';
const VIA=['On foot','Bike','E-scooter','Car','Public transport'],RIVAL=[['Cyclist','#37c871',1],['Driver','#ff7a59',3],['Commuter','#4db2ff',0]];
const S={mode:'menu',full:false,leg:0,clock:0,pen:0,lost:0,tries:0,times:[],via:[],trace:[],cd:0,riv:[],used:new Set(),live:null,over:0,cool:0,wp:[],wi:0,hurtT:0};
// times from before these rules stay in storage but are not compared
let mem={best:[],tot:0,run:null,wp:{}};try{mem={...mem,...JSON.parse(localStorage.getItem('oslo-race-3')||'{}')}}catch(e){}
// players by the name they type: each name has its own best times on this device. The one playing now sits directly in mem
const nameOf=v=>typeof v==='string'?[...v.normalize('NFC').replace(/[\p{C}\p{Zl}\p{Zp}]/gu,' ').replace(/\s+/g,' ').trim()].slice(0,20).join('').trim():'',okName=n=>/[\p{L}\p{N}]/u.test(n),keyOf=n=>'p_'+n.toLowerCase();
if(!mem.P||typeof mem.P!=='object')mem.P={};mem.me=nameOf(mem.me);if(!okName(mem.me))mem.me='';
const mine=()=>({n:mem.me,best:mem.best,tot:mem.tot,run:mem.run,courier:mem.courier,fly:mem.fly});
const keep=()=>{if(mem.me)mem.P[keyOf(mem.me)]=mine();try{localStorage.setItem('oslo-race-3',JSON.stringify(mem))}catch(e){}};
const ghostKey=(i,k=keyOf(mem.me))=>'oslo-ghost3-'+i+(k===mem.first?'':'-'+k);
function setName(v){
  const n=nameOf(v);if(!okName(n))return false;const k=keyOf(n);
  if(mem.me){keep();const o=keyOf(mem.me),q=mem.P[o];if(o!==k&&!q.best.some(Boolean)&&!q.tot&&!q.run&&!q.courier?.best&&!q.fly?.some(Boolean)&&o!==mem.first)delete mem.P[o]}
  // times from before there were names go to the first name typed here
  else if(!mem.first){mem.first=k;if(!mem.P[k])mem.P[k]=mine()}
  const q=mem.P[k]||{};mem.me=okName(nameOf(q.n))?nameOf(q.n):n;mem.best=Array.isArray(q.best)?q.best:[];mem.tot=q.tot||0;mem.run=q.run||null;mem.courier=q.courier;mem.fly=Array.isArray(q.fly)?q.fly:undefined;keep();Net.pull();menu();return true}
const mode=()=>pl.ride?4:pl.tun?5:!pl.car?0:pl.car.ty===8?1:pl.car.ty===9?2:3;
const away=()=>{const g=LEG[S.leg].e;return Math.hypot(g[0]-pl.x,g[1]-pl.y)};
hooks.racing=()=>/^(run|count|brief|done|hurt|cbrief|ccount|courier|cdone|fmenu|fbrief|fcount|fly|fdown|fsink|fdone)$/.test(S.mode);
// metro exits follow the player's own plan, otherwise the nearest stairs
hooks.exit=()=>S.wp[S.wi]||null;

// flights: three trips on time, then landing points and distance, where more is better
const LEGF=[0,1,2,3,4],flBest=(a,b)=>LEGF.map(i=>{const x=a?.[i]||0,y=b?.[i]||0;return x&&y?(i<3?Math.min(x,y):Math.max(x,y)):x||y});
// ---------- shared times, ghosts and live players
const Net={db:null,user:null,room:null,id:null,times:new Map(),names:{},peers:[],raw:{},seen:new Set(),t:0,ok:false,
  async init(){
    const use=n=>Promise.resolve((self.claude?.use?self.claude:self.OSLO_NET)?.use?.(n)).catch(()=>null);
    use('user').then(async u=>{this.user=u;if(u){this.id=await u.id().catch(()=>null);this.write=await u.can('data.write').catch(()=>null);this.paint();this.pull()}});
    use('db').then(d=>{this.db=d;if(!d){this.paint();return}d.collection('times').onSnapshot(s=>{this.ok=true;this.times.clear();this.raw={};for(const q of s.docs){const raw=q.data()||{};this.raw[q.id]=raw;this.times.set(q.id,this.list(raw))}this.live=!s.metadata?.fromCache;this.who([...this.times.keys()]);this.pull()},()=>{this.ok=false;this.paint()})});
    use('room').then(r=>{this.room=r;if(!r)return;r.onPeers(c=>{this.peers=c.peers.filter(p=>!p.sameTab&&p.kind==='viewer');this.who(this.peers.map(p=>p.by).filter(Boolean));for(const p of c.joined)if(p.presence?.go?.id)this.seen.add(p.presence.go.id);for(const p of c.updated){const g=p.presence?.go;if(!p.sameTab&&g&&typeof g.id==='string'&&!this.seen.has(g.id)){this.seen.add(g.id);invite(g.id,this.peer(p))}}this.online()},()=>{this.peers=[];this.online()})})},
  // the named players in one account's record; times from before there were names have an empty name
  list(raw){const ok=t=>typeof t==='number'&&isFinite(t)&&t>15&&t<36000?t:0,kr=v=>typeof v==='number'&&v>0&&v<20000?Math.round(v):0,fl=v=>LEGF.map((_,i)=>{const x=v?.fl?.[i];return i<3?ok(x):typeof x==='number'&&x>0&&x<(i===3?301:26000)?Math.round(x):0}),one=(n,v,c)=>({n,l:LEG.map((_,i)=>ok(v?.l?.[i])),m:LEG.map((_,i)=>String(v?.m?.[i]??'').slice(0,40)),tot:ok(v?.tot),kr:kr(c),fl:fl(v)});
    if(Array.isArray(raw.p)){const seen=new Set();return raw.p.slice(0,40).map(v=>one(nameOf(v?.n),v,v?.kr)).filter(v=>okName(v.n)&&!seen.has(keyOf(v.n))&&seen.add(keyOf(v.n)))}
    return raw.v3||raw.courier?[one('',raw.v3,raw.courier?.best)]:[]},
  // everyone on the board: shared players, and those who have played on this device
  all(){const A=[],me=mem.me?keyOf(mem.me):'';for(const[id,L]of this.times)for(const v of L)A.push({...v,id,k:keyOf(v.n),n:v.n||this.names[id]||'Another player',me:id===this.id&&!!v.n&&keyOf(v.n)===me});
    for(const k in mem.P){const q=mem.P[k],l=LEG.map((_,i)=>q.best?.[i]?.t||0),m=LEG.map((_,i)=>q.best?.[i]?.m||''),o=this.id&&A.find(v=>v.id===this.id&&v.k===k);if(o){o.l=o.l.map((t,i)=>{if(l[i]&&(!t||l[i]<t)){o.m[i]=m[i];return l[i]}return t});if(q.tot&&(!o.tot||q.tot<o.tot))o.tot=q.tot;o.kr=Math.max(o.kr,q.courier?.best||0);o.fl=flBest(o.fl,q.fly)}else A.push({n:q.n,l,m,tot:q.tot||0,kr:q.courier?.best||0,fl:flBest([],q.fly),id:'',k,me:k===me})}return A},
  // brings the player's own times from other devices here, and sends what is new
  pull(){if(!this.db||!this.id||!this.live||!mem.me)return;const L=this.times.get(this.id)||[],k=keyOf(mem.me),named=Array.isArray(this.raw[this.id]?.p),v=named?L.find(v=>keyOf(v.n)===k):L[0];
    if(v){v.l.forEach((t,i)=>{if(t&&(!mem.best[i]?.t||t<mem.best[i].t))mem.best[i]={t,m:v.m[i]}});if(v.tot&&(!mem.tot||v.tot<mem.tot))mem.tot=v.tot;if(v.kr>(mem.courier?.best||0))mem.courier={n:0,d:0,...mem.courier,best:v.kr};if(v.fl.some(Boolean))mem.fly=flBest(v.fl,mem.fly);keep()}
    this.save();menu()},
  async who(ids){if(this.user&&ids.length){const p=await this.user.profiles([...new Set(ids)]).catch(()=>null);if(p)for(const k in p)this.names[k]=p[k].name||''}this.paint()},
  peer(p){const n=nameOf(p.presence?.nm);return okName(n)?n:this.name(p.by)},
  name(id){return(id&&this.names[id])||'Another player'},
  record(i){let b=null;for(const v of this.all()){const t=i<0?v.tot:v.l[i];if(t&&(!b||t<b.t||t===b.t&&v.me))b={t,id:v.id,k:v.k,n:v.n,me:v.me,m:i<0?'':v.m[i]}}return b},
  top(i,n=5){return this.all().map(v=>({...v,t:i<0?v.tot:v.l[i]})).filter(v=>v.t).sort((a,b)=>a.t-b.t).slice(0,n)},
  shifts(){return this.all().filter(v=>v.kr).map(v=>({...v,t:v.kr})).sort((a,b)=>b.t-a.t).slice(0,5)},
  async save(){if(!this.db||!this.id||!this.live||this.write===false)return;const raw=this.raw[this.id]||{},had=Array.isArray(raw.p),L=had?this.list(raw):[],p=new Map(L.map(v=>[keyOf(v.n),v]));
    for(const k in mem.P){const q=mem.P[k],o=p.get(k),l=LEG.map((_,i)=>{const a=q.best?.[i]?.t||0,b=o?.l[i]||0;return a&&b?Math.min(a,b):a||b}),m=LEG.map((_,i)=>q.best?.[i]&&(!o?.l[i]||q.best[i].t<=o.l[i])?q.best[i].m||'':o?.m[i]||''),tot=q.tot&&o?.tot?Math.min(q.tot,o.tot):q.tot||o?.tot||0,kr=Math.max(o?.kr||0,q.courier?.best||0),fl=flBest(o?.fl||[],q.fly);if(tot||kr||fl.some(Boolean)||l.some(Boolean))p.set(k,{n:o?.n||q.n,l,m,tot,kr,fl})}
    const out=[...p.values()].slice(0,40),s=JSON.stringify(out);if(!out.length||s===JSON.stringify(L)||s===this.sent)return;this.sent=s;
    try{await this.db.doc('times/'+this.id).set({...raw,p:out,at:Date.now()})}catch(e){console.warn('times not shared',e.code);this.sent='';this.write=false;this.paint()}},
  saveShift(){return this.save()},
  async saveGhost(i,t,p){if(!this.db||!this.id||this.write===false||this.all().some(v=>v.id===this.id&&!v.me&&v.l[i]&&v.l[i]<t))return;try{await this.db.doc('ghosts/'+this.id+'/legs/r3-'+(i+1)).set({t,p})}catch(e){console.warn('ghost not shared',e.code)}},
  async ghost(i){const r=this.record(i);if(!r||r.me)return null;if(mem.P[r.k]&&(!r.id||r.id===this.id))try{const o=JSON.parse(localStorage.getItem(ghostKey(i,r.k))||'null');if(o&&Math.abs(o.t-r.t)<.05)return{n:r.n+"'s ghost",rec:true,c:'#ffd23c',t:r.t,p:o.p}}catch(e){}if(!this.db||!r.id)return null;try{const s=await this.db.doc('ghosts/'+r.id+'/legs/r3-'+(i+1)).get(),v=s.exists&&s.data();if(!v||!Array.isArray(v.p)||v.p.length>40000||!v.p.every(n=>typeof n==='number'&&isFinite(n)))return null;if(Math.abs(v.t-r.t)>.05)return null;return{n:r.n+"'s ghost",rec:true,c:'#ffd23c',t:r.t,p:v.p}}catch(e){return null}},
  send(dt){this.t-=dt;if(this.t>0||!this.room||!st.playing)return;this.t=.1;this.room.presence({nm:mem.me,x:Math.round(pl.x*10)/10,y:Math.round(pl.y*10)/10,z:Math.round((pl.z-(pl.wet?pl.wet.d:0))*10)/10,a:Math.round(pl.a*100)/100,m:mode(),ty:pl.car?pl.car.ty:0,l:hooks.racing()&&!Co.active()?S.leg+1:0,c:Math.round(S.clock),n:S.times.length,tot:Math.round(sum(S.times)+S.lost+(S.mode==='run'?S.clock+S.pen:0)),r:S.live||null}).catch(()=>{})},
  paint(){menu()},
  online(){const n=new Set(this.peers.map(p=>p.by||p.peer)).size;$('online').textContent=n?n+(n===1?' other player is':' other players are')+' in the city now':this.room?'No other players are here right now':'';$('bLive').style.display=n?'':'none'}};
const sum=a=>a.reduce((x,y)=>x+y,0);

// ---------- menu
let tab=-1,Fl=null;
function menu(){
  const T=$('legs');T.textContent='';
  LEG.forEach((g,i)=>{const b=el('button','row'),rec=Net.record(i),mine=mem.best[i];b.append(el('b','',i+1),el('span','',cap(g.a)+' to '+g.b),el('i','',g.km.toFixed(1)+' km'),el('em',mine&&rec&&mine.t<=rec.t+.05?'top':'',fmt(mine?.t)),(()=>{const e=el('em','rec',fmt(rec?.t));if(rec)e.append(el('small','',rec.n));return e})());b.disabled=!st.ready;b.title='Race this leg on its own';b.onclick=()=>{S.full=false;S.live=null;brief(i)};T.append(b)});
  const r=Net.record(-1);$('totMine').textContent=fmt(mem.tot);$('totRec').textContent=fmt(r?.t);if(r)$('totRec').append(el('small','',r.n));$('hBest').textContent=mem.me||'Best';
  const L=$('board');L.textContent='';const top=Net.top(-1);
  if(top.length){L.append(el('h3','','Fastest over all ten'));top.forEach((v,i)=>{const d=el('div','who');if(v.me)d.className='who me';d.append(el('b','',i+1),el('span','',v.n),el('em','',fmt(v.t)));L.append(d)})}
  const q=Net.shifts();if(q.length){L.append(el('h3','','Best courier shifts'));q.forEach((v,i)=>{const d=el('div','who');if(v.me)d.className='who me';d.append(el('b','',i+1),el('span','',v.n),el('em','',v.t+' kr'));L.append(d)})}
  {const F=Fl?.recs()||[];if(F.length){L.append(el('h3','','Paraglider'));F.forEach(v=>{const d=el('div','who');if(v.me)d.className='who me';d.append(el('b','','·'),el('span','',v.t+': '+v.n),el('em','',v.v));L.append(d)})}}
  $('share').textContent=!Net.db?'Names and results are saved in this browser.':Net.write===false?'You can see the shared times. To post your own, ask the owner for edit access.':'Names and results are shared with everyone who can open this page.';
  const run=mem.run;$('bResume').style.display=run?'':'none';if(run)$('bResume').textContent='Continue race from leg '+(run.i+1);
}
// a name comes first: every way into the city from the menu asks for it
let asking=!mem.me;const who=$('who');
function paintName(){$('nameForm').style.display=asking?'':'none';$('nameIs').style.display=asking?'none':'';$('nameNow').textContent=mem.me;$('nameNo').style.display=asking&&mem.me?'':'none';const D=$('names');D.textContent='';for(const k in mem.P){const o=el('option');o.value=mem.P[k].n;D.append(o)}}
function useName(){if(!setName(who.value)){$('nameMsg').textContent=who.value.trim()?'Use at least one letter or number.':'Type your name to begin.';$('nameForm').classList.add('bad');who.focus();$('nameForm').scrollIntoView({block:'center'});return false}asking=false;$('nameMsg').textContent='';$('nameForm').classList.remove('bad');who.blur();paintName();return true}
const named=()=>!asking&&!!mem.me||useName();
$('nameForm').onsubmit=e=>{e.preventDefault();useName()};who.oninput=()=>{$('nameMsg').textContent='';$('nameForm').classList.remove('bad')};
$('nameEdit').onclick=()=>{asking=true;who.value='';paintName();who.focus()};$('nameNo').onclick=()=>{asking=false;$('nameMsg').textContent='';$('nameForm').classList.remove('bad');paintName()};
for(const n of['start','invite'])$(n).addEventListener('click',e=>{const b=e.target.closest('#go,#bRace,#bCour,#bFly,#bResume,#bLive,#bJoin,.row');if(b&&!b.disabled&&!named()){e.stopImmediatePropagation();e.preventDefault()}},true);
paintName();
function toMenu(){Co.stop();Fl.stop();S.mode='menu';pl.only=false;S.live=null;st.playing=false;st.hold=false;pl.hurt=pl.wet=null;pl.down=0;pl.wait=pl.ride=null;pl.busy=0;panel(null);card(null);$('start').classList.remove('off');document.body.classList.remove('play','race');$('touch').classList.remove('on');menu()}
const enter=()=>{O.begin();pl.only=S.mode[0]==='c'&&S.mode!=='count'};
$('bRace').onclick=()=>{$('bRace').blur();S.full=true;S.live=null;S.times=[];S.via=[];mem.run=null;keep();brief(0)};
$('bResume').onclick=()=>{const r=mem.run;S.full=true;S.live=null;S.times=r.times.slice();S.via=r.via.slice();brief(r.i)};
$('go').onclick=()=>{if(!st.ready)return;$('go').blur();S.mode='free';enter();document.body.classList.remove('race');st.hold=false;S.wp=[];S.wi=0;pl.place(O.MARK[0][1]-120,O.MARK[0][2]+120);say('Explore: E takes a bike, scooter or car, R rides from a stop',4200)};
$('bMenu').onclick=e=>{e.currentTarget.blur();toMenu()};
hooks.ready=()=>{for(const b of['bFly','bCour','bRace','bResume','bLive'])$(b).disabled=false;menu()};
hooks.free=()=>{S.mode='free';S.wp=[];S.wi=0;st.hold=false;card(null);document.body.classList.remove('race')};
$('bLive').onclick=()=>{const id=Math.random().toString(36).slice(2,10);Net.seen.add(id);Net.room.presence({nm:mem.me,go:{id,t:Date.now()}}).catch(()=>{});setTimeout(()=>Net.room?.presence({go:null}).catch(()=>{}),66000);joinLive(id,LOBBY)};
function joinLive(id,left){S.full=true;S.times=[];S.via=[];S.live=id;$('invite').style.display='none';brief(0,left)}
const LOBBY=60,BETWEEN=45;function invite(id,n){if(S.mode==='run'&&S.live)return;const b=$('invite');b.style.display='flex';b.firstChild.textContent=n+' is starting a live race';const t0=performance.now(),k=setInterval(()=>{const l=LOBBY-8-(performance.now()-t0)/1000;$('bJoin').textContent='Join ('+Math.ceil(l)+')';if(l<=0||b.style.display==='none'){clearInterval(k);b.style.display='none'}},250);$('bJoin').onclick=()=>{clearInterval(k);if(st.ready)joinLive(id,Math.max(8,LOBBY-(performance.now()-t0)/1000))};$('bSkip').onclick=()=>b.style.display='none'}

// ---------- cards: briefing and result
let cardKeys=null,auto=0,autoFn=null;
function card(fill){const c=$('card');c.textContent='';cardKeys=null;auto=0;autoFn=null;c.style.display=fill?'block':'none';document.body.classList.toggle('carded',!!fill);if(fill)cardKeys=fill(c)}
function brief(i,left=0){
  const g=LEG[i];S.mode='brief';S.tries=0;S.leg=i;S.lost=0;S.wp=(mem.wp[i]||[]).map(p=>p.slice());enter();document.body.classList.add('race');place(i);
  card(c=>{
    c.append(el('p','over',S.full?'Leg '+(i+1)+' of 10':'Leg '+(i+1)+', single race'),el('h2','',cap(g.a)+' to '+g.b));
    const rec=Net.record(i),m=mem.best[i];c.append(el('p','',[g.km.toFixed(1)+' km',m?'your best '+fmt(m.t):'',rec?'record '+fmt(rec.t)+' by '+(rec.me?'you':rec.n):''].filter(Boolean).join(' · ')));
    c.append(el('p','rules','You start on foot: find a bike, scooter, car or stop on the way. Set your own waypoints on the map, because nothing else will show you the route. Crash or fall, and the leg starts again.'),el('p','dim','For comparison: about '+fmt(g.est.bike,0)+' by bike'+(g.ride.length?', ':' or ')+fmt(g.est.car,0)+' by car'+(g.ride.length?' or '+fmt(g.est.pt,0)+' by public transport.':'.')));
    const gh=el('p','ask','');gh.style.color='#ffd23c';c.append(gh);const w=el('p','ask','');c.append(w);const B=el('div','btns'),mk=(x,f,k)=>{const b=el('button','sec'),t=el('span','',x);b.append(el('kbd','',k),t);b.onclick=f;B.append(b);return b},pb=mk('',()=>O.act.map(true),'M'),go=mk('Start leg',()=>count(),'Enter');c.append(B);
    S.paint=()=>{const n=S.wp.length,v=S.riv.find(r=>r.rec);gh.style.display=v?'':'none';gh.textContent=v?'You race against '+v.n+', '+fmt(v.t)+'.':'';pb.lastChild.textContent=n?'Change route on the map':'Plan route on the map';pb.className=n?'sec':'pri';go.className=n?'pri':'sec';w.textContent=(left?'Everyone starts in '+Math.ceil(Math.max(0,auto))+' s. ':'')+(n?n+(n===1?' waypoint':' waypoints')+' set.':'No waypoints set.')};
    if(left){go.style.display='none';autoFn=t=>{S.paint();if(t<=0){O.act.map(false);count()}}}
    S.paint();return k=>{if(k==='Enter'||k==='Space'){if(!left)count();return true}}});
  if(left){auto=left;S.paint()}
}
// put the player at the start of a leg, on foot, with the city as it was
function place(i){
  const g=LEG[i];S.clock=0;S.pen=0;S.riv=[];S.used.clear();S.wi=0;S.over=S.cool=0;st.hold=true;st.free=null;st.zoom=1;panel(null);
  pl.reset();Object.assign(pl,{x:g.s[0],y:g.s[1],z:0,road:null,puff:1});pl.a=Math.PI/2;city.clear();O.restock();bus.t=0;bus.D.clear();bus.N.clear();
  Net.ghost(i).then(v=>{if(v&&S.leg===i&&S.mode!=='menu'&&!S.riv.some(r=>r.c===v.c)){S.riv.push(v);if(S.mode==='brief')S.paint?.()}});
  g.riv.forEach(([t,p],i)=>{const k=RIVAL[i][3]||1;S.riv.push({n:RIVAL[i][0],c:RIVAL[i][1],t:t*k,p,k})});
  try{const o=JSON.parse(localStorage.getItem(ghostKey(i))||'null');if(o)S.riv.push({n:'Your best',c:'#c9a2ff',t:o.t,p:o.p})}catch(e){}
}
function count(){card(null);S.mode='count';S.cd=3.2;S.trace=[];bus.t=0}
// hurt: the leg has to be run again from its start
function restart(){S.tries++;place(S.leg);count()}
function hurtCard(){
  const h=pl.hurt||{why:'You got hurt',kmh:0},t=S.clock+S.pen;st.hold=true;if(S.live)S.lost+=t;
  card(c=>{c.append(el('p','over','Leg '+(S.leg+1)+' stopped after '+fmt(t)),el('h2','',h.wet?'You sank':'You got hurt'),el('p','',h.why+(h.kmh>3?' at '+h.kmh+' km/h':'')+'.'),el('p','rules','The leg starts again from '+LEG[S.leg].a+(S.live?', and the lost time counts in your total.':'.')));
    const t0=performance.now(),B=el('div','btns'),mk=(x,f,p,k)=>{const b=el('button',p?'pri':'sec');if(k)b.append(el('kbd','',k));b.append(el('span','',x));b.onclick=f;B.append(b)};mk('Restart leg',restart,true,'Enter');
    mk('Change route first',()=>{S.tries++;place(S.leg);card(null);S.replan=true;S.mode='brief';S.paint=null;O.act.map(true)},false);mk('Menu',toMenu,false);c.append(B);
    return k=>{if(k==='Enter'||k==='Space'){if(performance.now()-t0>500)restart();return true}}});
}
function finish(){
  const i=S.leg,t=Math.round((S.clock+S.pen)*10)/10,old=mem.best[i]?.t||0,rec=Net.record(i);S.mode='done';st.hold=true;panel(null);pl.vx=pl.vy=0;
  S.trace.push(Math.round(pl.x*10),Math.round(pl.y*10),Math.round(pl.z*10),mode());S.used.add(mode()===5?3:mode());const via=[...S.used].filter(m=>m||S.used.size===1).map(m=>VIA[m]).join(' + ');
  S.times[i-(S.full?0:i)]=t+S.lost;if(S.full)S.via[i]=via;
  const best=!old||t<old;if(best){mem.best[i]={t,m:via};try{localStorage.setItem(ghostKey(i),JSON.stringify({t,p:S.trace}))}catch(e){}}
  const last=S.full&&i===LEG.length-1,tot=S.full?sum(S.times):0,oldT=mem.tot;let bestT=false;if(last){bestT=!oldT||tot<oldT;if(bestT)mem.tot=tot;mem.run=null}else if(S.full&&!S.live)mem.run={i:i+1,times:S.times.slice(),via:S.via.slice()};keep();
  if(best||bestT){Net.save();if(best)Net.saveGhost(i,t,S.trace)}
  const list=[{n:mem.me||'You',t,c:'#fff',me:true},...S.riv.map(r=>({n:r.n,t:r.t,c:r.c}))].sort((a,b)=>a.t-b.t),place=list.findIndex(v=>v.me)+1;
  card(c=>{
    c.append(el('p','over',last?'All ten legs complete':'Leg '+(i+1)+' complete'),el('h2','',last?fmt(tot)+' in total':fmt(t)));
    const d=!old?'Your first finish on this leg.':best?fmt(old-t)+' faster than your best.':fmt(t-old)+' behind your best.';
    c.append(el('p','',(last?'Final leg '+fmt(t)+'. '+(bestT?(oldT?'New personal best, by '+fmt(oldT-tot)+'.':'Your first full race.'):'Your best total is '+fmt(mem.tot)+'.'):(!rec||t<rec.t?(rec?'New record! ':''):'')+d+' '+via+'.')+(S.pen?' Includes '+S.pen+' s of speeding fines.':'')+(S.tries?' '+S.tries+(S.tries===1?' restart':' restarts')+(S.lost?', '+fmt(S.lost)+' lost.':'.'):'')));
    if((!rec||t<rec.t)&&Net.db&&Net.write!==false)c.append(el('p','ask','You hold this leg now. Others will race against your ghost.'));
    const L=el('div','res');list.forEach((v,q)=>{const r=el('div',v.me?'who me':'who');const n=el('span','',v.n);n.style.setProperty('--c',v.c);n.className='dot';r.append(el('b','',q+1),n,el('em','',fmt(v.t)));L.append(r)});c.append(L);
    if(S.full&&!last)c.append(el('p','ask','Total after '+(i+1)+(i?' legs: ':' leg: ')+fmt(tot)));
    if(last){const w=el('div','res');S.times.forEach((x,q)=>{const r=el('div','who');r.append(el('b','',q+1),el('span','',LEG[q].b),el('em','',fmt(x)));w.append(r)});c.append(w)}
    const B=el('div','btns'),mk=(x,f,p)=>{const b=el('button',p?'pri':'sec',x);b.onclick=f;B.append(b);return b};
    const nx=()=>brief(i+1,S.live?BETWEEN:0);if(S.full&&!last){mk('Next leg: '+LEG[i+1].b,nx,true);if(S.live){const w=el('p','ask','');c.append(w);auto=12;autoFn=v=>{w.textContent='On to the next leg in '+Math.ceil(Math.max(0,v))+' s';if(v<=0)nx()}}}else mk(last?'Race again':'Try this leg again',()=>last?$('bRace').onclick():brief(i),true);
    mk('Menu',toMenu,false);c.append(B);return k=>{if(k==='Enter'||k==='Space'){if(performance.now()-t0>700)B.firstChild.click();return true}}});
  const t0=performance.now();
}

// ---------- riding: stops, departures, getting off
let near=[],pan=null,panT=0;
function panel(kind){pan=kind;panT=0;$('ptp').style.display=kind?'block':'none'}
function openStops(){
  if(Fl.active())return;if(Co.active()){say('Couriers ride bikes and scooters on this shift');return}if(pl.ride||pl.busy>0||pl.down)return;if(pl.wait){pl.wait=null;panel(null);return}if(pan==='dep'){panel(null);return}
  near=bus.here(pl.x,pl.y);if(!near.length){say('No stop here. Look for the T, tram and bus signs');return}
  if(pl.car){const m=pl.toggle();if(m||pl.car){say(m||'Brake first');return}}
  panel('dep');drawPanel()}
const badge=(m,r)=>{const b=el('b','ln',r);b.style.background=MODE[m].c;return b};
let deps=[],offs=[];
function drawPanel(){
  const P=$('ptp');P.textContent='';
  if(pl.wait){const d=pl.wait,h=el('h3','');h.append(badge(d.l.m,d.l.r),el('span','','To '+d.l.to));P.append(h,el('p','',(d.at>bus.t?'Leaves '+d.l.st[d.i].n+' in '+fmt(d.at-bus.t,0):'Boarding now')),el('p','dim','Hold Space to skip ahead. The race clock runs on.'));const b=el('button','sec','Cancel');b.onclick=()=>{pl.wait=null;panel(null)};P.append(ffB(),b);return}
  if(pl.ride){const r=pl.ride,l=r.l,n=bus.next(r),g=S.wp[S.wi],gn=S.wi+1;P.append((()=>{const h=el('h3','');h.append(badge(l.m,l.r),el('span','','To '+l.to));return h})(),el('p','dim','Pick where to get off, or press E for the next stop.'));
    const bs=g?bus.best(l,n-1,g):null,bi=bs&&bs.d<Math.hypot(g[0]-pl.x,g[1]-pl.y)-100?bs.j:-1;
    offs=[];for(let i=n;i<l.st.length&&offs.length<7;i++)offs.push(i);if(bi>=0&&!offs.includes(bi))offs[offs.length-1]=bi;
    offs.forEach((i,q)=>{const b=el('button','dep'+(r.off===i?' on':''));b.append(el('kbd','',q+1),el('span','',l.st[i].n+(i===bi?' (closest to your waypoint '+gn+')':'')),el('em','',fmt(Math.max(1,l.ph+r.k*l.H+l.A[i]+bus.late(l,r.k)-bus.t),0)));b.onclick=()=>{r.off=i;drawPanel()};P.append(b)});P.append(ffB());return}
  if(pan==='dep'){deps=bus.departures(near,14);P.append(el('h3','',near[0][0].st[near[0][1]].n));const g=S.wp[S.wi],gn=S.wi+1,me=g?Math.hypot(g[0]-pl.x,g[1]-pl.y):0;for(const d of deps)d.w=g?bus.best(d.l,d.i,g):null;const lo=Math.min(...deps.map(d=>d.w?d.w.d:1e9));for(const d of deps)d.good=!!(d.w&&d.w.d<me-150&&d.w.d<lo+250);deps=deps.sort((a,b)=>b.good-a.good||a.at-b.at).slice(0,9);deps.forEach((d,q)=>{const b=el('button','dep'),t=el('span','',d.l.to),w=d.w;if(d.good){t.append(el('small','',w.n+(w.d<30?' is right by your waypoint '+gn:' is '+km(w.d)+' from your waypoint '+gn)))}b.append(el('kbd','',(q+1)%10),badge(d.l.m,d.l.r),t,el('em','',d.at-bus.t<2?'now':fmt(d.at-bus.t,0)));b.onclick=()=>{pl.wait=d;drawPanel()};P.append(b)});P.append(el('p','dim','Choose a departure. R closes this.'))}
}
const ffB=()=>{const b=el('button','sec ff',st.ff?'Skipping ahead':'Skip ahead');b.onclick=()=>{st.ff=!st.ff;drawPanel()};return b};
hooks.ride=e=>{if(e==='on'){S.used.add(4);panel('ride');drawPanel()}else{st.ff=false;panel(null);say(pl.busy>0?pl.why:'You got off',1800)}};
hooks.use=()=>{if(pl.ride){pl.ride.off=bus.next(pl.ride);drawPanel();return true}return!!(pl.wait||pl.busy>0||st.hold||pl.down)};
hooks.key=e=>{const k=e.code;if(st.map)return false;if(cardKeys&&st.playing)return cardKeys(k)||!/^Key[MTNC]$/.test(k);
  if(!st.playing)return true;if(Co.key(k))return true;if(k==='KeyR'){openStops();return true}
  const m=/^(Digit|Numpad)([0-9])$/.exec(k);if(m&&pan){const q=(+m[2]+9)%10;if(pl.ride){if(offs[q]!==undefined){pl.ride.off=offs[q];drawPanel()}}else if(!pl.wait&&deps[q]){pl.wait=deps[q];drawPanel()}return true}
  if(k==='Escape'&&pan&&!pl.ride){pl.wait=null;panel(null);return true}return false};
$('pR').onclick=openStops;

// ---------- the player's own waypoints: the only guidance there is
const saveWp=()=>{if(hooks.racing()&&!Co.active()&&!Fl.active()){mem.wp[S.leg]=S.wp.map(p=>p.map(Math.round));keep()}if(S.mode==='brief')S.paint?.();S.tool?.()};
let held=-1;const nearWp=(x,y,r)=>{let b=-1,d=r;S.wp.forEach((p,i)=>{const q=Math.hypot(p[0]-x,p[1]-y);if(q<d){d=q;b=i}});return b};
hooks.grab=(x,y,s)=>hooks.racing()&&(held=nearWp(x,y,16/s))>=0;
hooks.drag=(x,y)=>{if(S.wp[held])S.wp[held]=[x,y]};
hooks.drop=click=>{if(click&&S.wp[held]){S.wp.splice(held,1);if(held<S.wi)S.wi--}held=-1;saveWp()};
hooks.point=(x,y,s)=>{if(S.mode==='done'||S.mode==='hurt'||S.wp.length>39||S.mode==='fmenu')return;
  // a click on the line between two waypoints puts one in between
  let at=S.wp.length;for(let i=Math.max(1,S.wi);i<S.wp.length;i++){const[a,b]=S.wp[i-1],dx=S.wp[i][0]-a,dy=S.wp[i][1]-b,t=clamp(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1),0,1);if(Math.hypot(x-a-dx*t,y-b-dy*t)<9/s){at=i;break}}S.wp.splice(at,0,[x,y]);saveWp()};
const pos=(r,t)=>{const p=r.p,n=p.length/4,u=clamp(t/2,0,n-1.001),i=u|0,f=u-i,a=i*4,b=a+4;if(n<2)return null;const x=p[a]/10,y=p[a+1]/10,X=p[b]/10,Y=p[b+1]/10,jump=Math.hypot(X-x,Y-y)>140;if(X!==x||Y!==y)r.a=Math.atan2(Y-y,X-x);return{x:jump?X:x+(X-x)*f,y:jump?Y:y+(Y-y)*f,z:(p[a+2]+(p[b+2]-p[a+2])*f)/10,m:p[b+3],a:r.a||0}};

// ---------- every step
S.t=0;
hooks.tick=(dt,real)=>{
  S.t+=real;if(auto>0){auto-=real;const f=autoFn;f?.(auto)}
  Co.tick(dt,real);Fl.tick(real);
  if(S.mode==='count'){S.cd-=real;const n=Math.ceil(S.cd-.2);$('count').textContent=n>0?n:'Go';$('count').style.opacity=1;if(S.cd<=.2){S.mode='run';st.hold=false;setTimeout(()=>$('count').style.opacity=0,500)}}
  if(S.mode==='run'){
    S.clock+=dt;const m=mode();S.used.add(m===5?3:m);
    while(S.clock>=S.trace.length/4*2)S.trace.push(Math.round(pl.x*10),Math.round(pl.y*10),Math.round(pl.z*10),m);
    // speed cameras: only for motor vehicles
    S.cool-=dt;const e=pl.on&&pl.on.e,v=Math.hypot(pl.vx,pl.vy)*3.6;if(pl.car&&pl.car.ty<8&&e&&e.v&&v>e.v+25&&S.cool<=0){if((S.over+=dt)>.7){S.over=0;S.cool=9;S.pen+=5;$('flash').classList.remove('on');void $('flash').offsetWidth;$('flash').classList.add('on');say('Speed camera: '+Math.round(v)+' in a '+e.v+' zone. 5 seconds added',2800)}}else S.over=0;
    if(pl.hurt){S.mode='hurt';S.hurtT=1.7;st.ff=false;panel(null);pl.wait=null;if(st.map)O.act.map(false);return}
    for(let i=S.wi;i<S.wp.length;i++)if(Math.hypot(S.wp[i][0]-pl.x,S.wp[i][1]-pl.y)<18){S.wi=i+1;break}
    if(!pl.ride&&!pl.wait&&!(pl.busy>0)&&away()<14){finish();return}
  }
  // a sinking player gets to go all the way down first
  if(S.mode==='hurt'&&S.hurtT>0&&(S.hurtT-=real)<=0){if(pl.wet&&pl.wet.t<3.2)S.hurtT=.05;else hurtCard()}
  if(S.mode==='free'&&pl.hurt&&pl.down>1.7&&!(pl.wet&&pl.wet.t<3.2)){const w=pl.hurt.why;pl.place(pl.x,pl.y);say(w+'. In a race you would start the leg again',3200)}
  if(pan||pl.wait||pl.ride){if(pl.wait&&pan!=='wait')panel('wait');if((panT-=real)<=0){panT=.5;if(pan==='dep'&&!bus.here(pl.x,pl.y).length)panel(null);else drawPanel()}}
  Net.send(real)};

// ---------- drawn in the world: rivals, ghosts, live players, finish
const tags=new Map();let tagN=0;
function tag(k,text,x,y,z,cls,col,edge){
  let p=Gfx.project(x,y,z+world.hgt(x,y));const W=innerWidth,H=innerHeight;let off=false;if(!p){if(!edge)return;p=[W/2,0]}
  if(edge){const big=W>900,cx=W/2,cy=H/2,dx=p[0]-cx,dy=p[1]-cy,s=Math.min(1,(cx-(dx<0?(big?345:105):(big?265:150)))/Math.abs(dx||1),(cy-(dy<0?(big?138:70):(big?70:250)))/Math.abs(dy||1));if(s<1){p=[cx+dx*s,cy+dy*s];off=true}}else if(p[0]<-60||p[1]<-30||p[0]>W+60||p[1]>H+30)return;
  let t=tags.get(k);if(!t){t=el('div','tag');$('tags').append(t);tags.set(k,t)}if(t._c!==cls){t.className='tag '+cls;t._c=cls}if(t._t!==text){t.textContent=text;t._t=text}if(t._k!==col){t.style.setProperty('--c',col||'#fff');t._k=col}t.style.transform=`translate(${p[0].toFixed(1)}px,${p[1].toFixed(1)}px) translate(-50%,-50%)`;t._n=tagN;t.classList.toggle('off',off)}
const smooth=new Map();let signs=[],signT=0,docks=[];
hooks.frame=({add,who,beams,li,see})=>{
  tagN++;const run=S.mode==='run'||S.mode==='count',H=cam.h,col=c=>[1,3,5].map(i=>(parseInt(c.slice(i,i+2),16)/255)**2.2);
  if(run||S.mode==='done'||S.mode==='brief'){
    const g=LEG[S.leg],q=g.riv[0][1],n=q.length,a=Math.atan2(q[n-3]-q[n-11],q[n-4]-q[n-12]);if(see(...g.e)){add(10,g.e[0],g.e[1],0,a,[.95,.62,.04],0);add(11,g.e[0],g.e[1],0,0,[1,1,1],0);if(st.L.night>.05)li.push(g.e[0]-cam.x,g.e[1]-cam.y,20,0,.9*st.L.night,.7*st.L.night,.2*st.L.night,0)}
    if(run)tag('fin','Finish: '+g.b,g.e[0],g.e[1],6,'fin','')}
  Co.frame(add,see);Fl.frame(add,see);
  if(run||S.mode==='courier'||S.mode==='fly')for(let i=S.wi;i<S.wp.length;i++){const[x,y]=S.wp[i];if(see(x,y))add(12,x,y,Math.sin(S.t*3)*.15,S.t,[.95,.10,.50],0,0,0,0,0);if(i===S.wi)tag('wp',(i+1)+' · '+km(Math.hypot(x-pl.x,y-pl.y)),x,y,5,'way','',true)}
  if(S.mode==='run')for(const r of S.riv){if(S.clock>=r.t)continue;const p=pos(r,S.clock/(r.k||1));if(!p)continue;r.x=p.x;r.y=p.y;const c=col(r.c);
    if(p.m!==4&&p.m!==5&&!pl.tun&&see(p.x,p.y)){if(p.m===3){add(0,p.x,p.y,p.z,p.a,c,0,0,0,1);beams(p.x,p.y,p.a,0,0)}else who(p.m,p.x,p.y,p.z,p.a,c,S.clock*(p.m?9:12),c,0,1)}
    tag('r'+r.n,r.n,p.x,p.y,3,'who',r.c)}
  for(const p of Net.peers){const v=p.presence||{};if(![v.x,v.y,v.a].every(Number.isFinite))continue;let s=smooth.get(p.peer);if(!s||Math.hypot(s.x-v.x,s.y-v.y)>60){s={x:v.x,y:v.y,a:v.a,z:0};smooth.set(p.peer,s)}s.x+=(v.x-s.x)*.18;s.y+=(v.y-s.y)*.18;s.z+=((+v.z||0)-s.z)*.18;s.a+=wrap(v.a-s.a)*.2;s.ph=(s.ph||0)+.2;
    const hue=['#ff9de0','#8cf2d0','#ffb347','#9db8ff','#e6ff7a'][[...p.peer].reduce((a,c)=>a+c.charCodeAt(0),0)%5],c=col(hue);if(v.m!==4&&v.m!==5&&see(s.x,s.y)){if(v.m===3)add(clamp(v.ty|0,0,7),s.x,s.y,s.z,s.a,c,0,0,0,1);else who(clamp(v.m|0,0,2),s.x,s.y,s.z,s.a,c,s.ph,c,0,1)}tag('p'+p.peer,Net.peer(p),s.x,s.y,3,'who live',hue)}
  if(st.playing&&H<430&&!Fl.active()&&!(pl.ride&&pl.under)){
    for(const c of city.svc){const m=c.mods[0];if(!m.tun)tag('v'+c.l.i+':'+c.k,c.l.r,m.x,m.y,4,'veh',c.l.M.c)}
    if((signT-=.016)<0){signT=.6;signs=bus.signs(cam.x,cam.y,Math.min(cam.r+20,260)).slice(0,14);docks=bus.bikes.filter(b=>Math.hypot(b[0]-cam.x,b[1]-cam.y)<Math.min(cam.r+20,240)).slice(0,6)}
    signs.forEach((s,i)=>{const nr=Math.hypot(s.x-pl.x,s.y-pl.y)<45;tag('s'+s.m+s.n+Math.round(s.x),(s.m==='T'?'T':[...s.r].join(' '))+(nr||s.m==='T'?'  '+s.n:''),s.x,s.y,3,'stop'+(s.m==='T'?' met':''),MODE[s.m].c)});
    docks.forEach(b=>tag('d'+b[0],'City bikes',b[0],b[1],2,'stop dock','#2f7fd6'))}
  for(const[k,t]of tags)if(t._n!==tagN){t.remove();tags.delete(k)}};

// how far ahead or behind the record holder's ghost, or your own best run, measured by what is left to the finish
function chase(){const v=S.riv.find(r=>r.rec)||S.riv.find(r=>r.n==='Your best'),g=LEG[S.leg].e;if(!v||S.mode!=='run')return'';const n=v.rec?v.n:'your best';if(S.clock>=v.t)return n+' has finished';if(v.x===undefined)return'';const d=Math.hypot(g[0]-v.x,g[1]-v.y)-away();return Math.abs(d)<8?'level with '+n:km(Math.abs(d))+(d>0?' ahead of ':' behind ')+n}

// ---------- text on screen
hooks.hud=()=>{
  const run=S.mode==='run'||S.mode==='count';$('rh').style.display=run?'':'none';$('rank').style.display=run?'':'none';
  Co.hud();Fl.hud();
  if(run){const g=LEG[S.leg],b=mem.best[S.leg]?.t;$('rhLeg').textContent=(S.full?'Leg '+(S.leg+1)+' of 10':'Leg '+(S.leg+1))+' to '+g.b;$('rhT').textContent=fmt(S.clock+S.pen)==='–'?'0:00.0':fmt(S.clock+S.pen);$('rhS').textContent=[S.full?'total '+fmt(sum(S.times)+S.lost+S.clock+S.pen):'',b?'best '+fmt(b):'',S.pen?'fines +'+S.pen+' s':'',S.tries?'try '+(S.tries+1):'',chase()].filter(Boolean).join(' · ');
    const L=[{n:mem.me||'You',c:'#fff',d:away(),me:1},...S.riv.map(r=>S.clock>=r.t?{n:r.n,c:r.c,d:-1e6+r.t,t:r.t}:{n:r.n,c:r.c,d:r.x===undefined?1e9:Math.hypot(g.e[0]-r.x,g.e[1]-r.y)})];
    if(S.live)for(const p of Net.peers)if(p.presence?.r===S.live)L.push({n:Net.peer(p),c:'#fff',live:1,d:(+p.presence.n||0)>S.times.length?-2e6:p.presence.l===S.leg+1&&Number.isFinite(p.presence.x)?Math.hypot(g.e[0]-p.presence.x,g.e[1]-p.presence.y):1e8,tx:'total '+fmt(+p.presence.tot||0,0)});
    L.sort((a,b)=>a.d-b.d);const R=$('rank');while(R.children.length>L.length)R.lastChild.remove();L.forEach((v,i)=>{let e=R.children[i];if(!e){e=el('div','who');e.append(el('b'),el('span','dot'),el('em'));R.append(e)}e.className=v.me?'who me':'who';e.children[0].textContent=i+1;e.children[1].textContent=v.n;e.children[1].style.setProperty('--c',v.c);e.children[2].textContent=v.tx||(v.t?fmt(v.t,0):'')})}
  // what can be done right here
  let h='';if(st.playing&&!st.hold&&!pl.wait&&!pl.ride&&!pan){const s=bus.here(pl.x,pl.y),slow=Math.hypot(pl.vx,pl.vy)<9;if(s.length&&slow&&!pl.only)h='R  '+[...new Set(s.map(q=>q[0].M.n))].join(' and ')+' at '+s[0][0].st[s[0][1]].n;else if(!pl.car){let b=4.2,n='';for(const c of city.idle){if(pl.only&&c.ty<8)continue;const d=Math.hypot(c.x-pl.x,c.y-pl.y)-(c.ty<8?1:0);if(d<b){b=d;n=c.ty===8?'Take a bike':c.ty===9?'Take the e-scooter':'Take the car'}}if(!pl.only)world.parked(pl.x,pl.y,5,(t,i,c)=>{const d=Math.hypot(c.x-pl.x,c.y-pl.y)-1;if(d<b){b=d;n='Take the car'}});if(n)h='E  '+n}else if(pl.free)h='Car-free area: slow going by car';$('pR').style.display=s.length&&!pl.only?'':'none'}else $('pR').style.display='none';
  if(h!==hooks._h){hooks._h=h;const H=$('hint');H.textContent='';if(/^[ER]  /.test(h))H.append(el('kbd','',h[0]),document.createTextNode(h.slice(3)));else H.textContent=h;H.style.opacity=h?1:0}};
hooks.mini=(c,X,Y)=>{
  const on=S.mode==='run'||S.mode==='count'||S.mode==='courier'||S.mode==='fly';if(Fl.active())Fl.mini(c,X,Y);if(on&&S.wp[S.wi]){c.strokeStyle='#ff2f92';c.lineWidth=4;c.setLineDash([10,8]);c.beginPath();c.moveTo(X(pl.x),Y(pl.y));for(let i=S.wi;i<S.wp.length;i++)c.lineTo(X(S.wp[i][0]),Y(S.wp[i][1]));c.stroke();c.setLineDash([])}
  const dot=(L,f,r)=>{c.fillStyle=f;for(const b of L)if(Math.abs(b[0]-cam.x)<280&&Math.abs(b[1]-cam.y)<280){c.beginPath();c.arc(X(b[0]),Y(b[1]),r,0,7);c.fill()}};if(!Fl.active()){dot(bus.kicks,'#12a35a',3.5);dot(bus.bikes,'#1c62b5',6)}
  for(const s of Fl.active()?[]:bus.signs(cam.x,cam.y,280)){c.fillStyle=MODE[s.m].c;c.strokeStyle='#fff';c.lineWidth=2;c.beginPath();c.arc(X(s.x),Y(s.y),s.m==='T'?8:5,0,7);c.fill();c.stroke()}
  if(on)for(let i=S.wi;i<S.wp.length;i++)pin(c,X(S.wp[i][0]),Y(S.wp[i][1]),i+1,11);if(Co.active())Co.mini(c,X,Y)};
function pin(c,x,y,n,r,old){c.save();c.fillStyle=old?'#8b8f98':'#ff2f92';c.strokeStyle='#fff';c.lineWidth=2;c.beginPath();c.arc(x,y,r,0,7);c.fill();c.stroke();c.fillStyle='#fff';c.font='900 '+Math.round(r*1.25)+'px Overpass,sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText(n,x,y+1);c.restore()}
hooks.mapOpen=(h,M)=>{
  const R=hooks.racing(),U=$('bUndo'),C=$('bClear');S.tool=()=>{U.style.display=C.style.display=hooks.racing()&&S.wp.length?'':'none'};S.tool();$('bClose').textContent=S.replan?'Start leg':R?'Done':'Close';
  if(Fl.active()){h.textContent=(S.mode==='fly'?'You are still flying. ':'')+'Orange: rising air. Click to set waypoints for yourself.';Fl.view(M);return}
  h.textContent=Co.active()?'The clock is running. Round pins: pick up. Square pins: deliver. Click to set your own waypoints.':R?(S.mode==='run'?'The clock is running. ':'')+'Click to set waypoints in order. Drag one to move it, click it to remove it.':'Click anywhere to go there. Drag and scroll to look around.';
  if(S.mode==='brief'){const g=LEG[S.leg];M.x=(g.s[0]+g.e[0])/2;M.y=(g.s[1]+g.e[1])/2;M.s=clamp(Math.min((innerWidth-140)/(Math.abs(g.s[0]-g.e[0])+200),(innerHeight-240)/(Math.abs(g.s[1]-g.e[1])+200)),.1,.9)}else if(R)M.s=Math.max(M.s,.4)};
$('bUndo').onclick=()=>{S.wp.pop();S.wi=Math.min(S.wi,S.wp.length);saveWp()};$('bClear').onclick=()=>{S.wp=[];S.wi=0;saveWp()};
hooks.mapClose=()=>{if(S.replan){S.replan=false;if(S.mode==='brief')count()}};
hooks.map=(c,X,Y,s,used)=>{
  c.lineJoin='round';const own=Co.active()||Fl.active();if(!own)for(const l of bus.L){if(l.m==='b'&&s<.2)continue;c.strokeStyle=l.M.c;c.globalAlpha=l.m==='b'?.35:.8;c.lineWidth=l.m==='T'?3.5:l.m==='t'?2.4:1.6;c.beginPath();for(let i=0;i<l.x.length;i+=s<.2?3:1)i?c.lineTo(X(l.x[i]),Y(l.y[i])):c.moveTo(X(l.x[i]),Y(l.y[i]));c.stroke()}c.globalAlpha=1;
  const lab=(t,x,y,bg,fg)=>{const w=c.measureText(t).width+16,b=[x-8,y-13,w+18,26];if(x<-w||y<-20||x>innerWidth+20||y>innerHeight+20||used.some(u=>u[0]<b[0]+b[2]&&b[0]<u[0]+u[2]&&u[1]<b[1]+b[3]&&b[1]<u[1]+u[3]))return;used.push(b);c.fillStyle=bg;c.beginPath();c.roundRect(x+9,y-12,w,24,5);c.fill();c.fillStyle=fg;c.fillText(t,x+17,y+1.5)};
  const dots=(L,f,r)=>{c.fillStyle=f;c.strokeStyle='#fff';c.lineWidth=1.2;for(const b of L){const x=X(b[0]),y=Y(b[1]);if(x<0||y<0||x>innerWidth||y>innerHeight)continue;c.beginPath();c.arc(x,y,r,0,7);c.fill();if(r>3)c.stroke()}};
  if(!Fl.active()&&s>.3)dots(bus.kicks,'#12a35a',Math.min(5,1.5+s*3));if(!Fl.active()&&s>.14)dots(bus.bikes,'#1c62b5',Math.min(7,3+s*5));
  if(s>.11&&!own){const seen=new Set();for(const l of bus.L)if(l.m==='T'||s>.32&&l.m==='t'||s>.6)for(const q of l.st){const k=l.m+q.n;if(seen.has(k))continue;seen.add(k);const x=X(q.x),y=Y(q.y);c.fillStyle='#fff';c.strokeStyle=l.M.c;c.lineWidth=2.5;c.beginPath();c.arc(x,y,l.m==='T'?5:3.5,0,7);c.fill();c.stroke();if(s>.16)lab(q.n,x,y,l.M.c,'#fff')}}
  if(hooks.racing()){const g=LEG[S.leg];
    if(S.wp.length){c.strokeStyle='#ff2f92';c.lineWidth=3.5;c.setLineDash([12,8]);c.beginPath();S.wp.forEach((p,i)=>i?c.lineTo(X(p[0]),Y(p[1])):c.moveTo(X(p[0]),Y(p[1])));c.stroke();c.setLineDash([])}
    if(Fl.active())Fl.map(c,X,Y,s);if(!own)for(const[p,t,k]of[[g.s,'Start: '+g.a,'#fff'],[g.e,'Finish: '+g.b,'#ffd23c']]){const x=X(p[0]),y=Y(p[1]);c.fillStyle=k;c.strokeStyle='#16181c';c.lineWidth=2;c.beginPath();c.arc(x,y,9,0,7);c.fill();c.stroke();const w=c.measureText(t).width+16;c.fillStyle=k;c.beginPath();c.roundRect(x+13,y-12,w,24,5);c.fill();c.fillStyle='#16181c';c.fillText(t,x+21,y+1.5)}
    S.wp.forEach((p,i)=>pin(c,X(p[0]),Y(p[1]),i+1,12,i<S.wi));if(Co.active())Co.map(c,X,Y)}
  // what the coloured dots mean
  const K=[['#ff8c14','Rising air',Fl.active()],['#1c62b5','City bikes',s>.14&&!Fl.active()],['#12a35a','E-scooters',s>.3&&!Fl.active()],...Object.values(MODE).map(m=>[m.c,m.n,!own])].filter(k=>k[2]);let y=innerHeight-22-K.length*21;c.fillStyle='rgba(14,18,24,.82)';c.beginPath();c.roundRect(14,y-4,132,K.length*21+14,7);c.fill();y+=14;for(const[f,t]of K){c.fillStyle=f;c.beginPath();c.arc(29,y,5.5,0,7);c.fill();c.fillStyle='#fff';c.fillText(t,43,y+1.5);y+=21}};
const Co=Courier({O,S,el,card,fmt,km,cap,Net,mem,keep,tag,panel,enter,toMenu,pin});
Fl=Flight({O,S,el,card,fmt,km,Net,mem,keep,keyOf,tag,panel,enter,toMenu,pin,pos});hooks.air=Fl.air;hooks.flying=Fl.flying;
menu();Net.init();Net.online();self.OSLO_RACE={Fl,Co,S,Net,mem,setName,brief,count,finish,restart,toMenu,openStops,pos,LEG};
}
