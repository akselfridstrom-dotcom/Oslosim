// Paraglider: off the hill at Holmenkollen, over the city, and down on a mark. The air is the same for everyone.
function Flight(X){
const{O,S,el,card,fmt,km,Net,mem,keep,keyOf,tag,panel,enter,toMenu,pin,pos}=X,{st,city,pl,bus,world,cam,say}=O,$=i=>document.getElementById(i),H=Math.hypot;
const TILT=.62,CEIL=750,HOLM=[-4766,6117],HOLMZ=5,WIND=[3.4,3.4];
// where each trip begins (metres, height above what is there, heading) and where it ends
const TRIPS=[
  {n:'Holmenkollen to the Opera House',s:HOLM,z:HOLMZ,a:-.5,e:[134,-282],to:'the Opera House roof',d:'Eight kilometres. You must find rising air on the way.'},
  {n:'Holmenkollen to Frogner Park',s:HOLM,z:HOLMZ,a:-.5,e:[-2496,1532],to:'Frogner Park',d:'The short one. A good first flight.'},
  {n:'Grefsenkollen to the Palace',s:[3040,5290],z:25,a:-2.3,e:[-1148,640],to:'the Palace Square',d:'Six kilometres from the other side of the city.'}];
const MARKS=[{to:'the Palace Square',e:[-1148,640],s:[-330,1080],h:185},{to:'the Opera House roof',e:[134,-282],s:[-760,-640],h:190},{to:'the City Hall Square',e:[-1004,166],s:[-1900,-80],h:180}];
const K=['t0','t1','t2','pts','dist'],unit=(i,v)=>i<3?fmt(v):i===3?v+' points':km(v),better=(i,a,b)=>!b||(i<3?a<b:a>b);
const G={on:false,k:-1,i:0,x:0,y:0,z:0,a:0,v:0,b:0,vs:0,air:0,t:0,cd:0,yaw:0,agl:0,trace:[],got:[],end:0,ghost:null,said:0};let A=null;
const load=()=>A?Promise.resolve():fetch('data/air.json').then(r=>{if(!r.ok)throw new Error('air '+r.status);return r.json()}).then(j=>A=j);
const active=()=>S.mode[0]==='f'&&S.mode!=='free',flying=()=>active()&&S.mode!=='fsink';
const best=i=>mem.fly?.[i]||0,rec=i=>{let b=null;for(const v of Net.all()){const x=v.fl?.[i];if(x&&(!b||better(i,x,b.t)||x===b.t&&v.me))b={t:x,n:v.n,me:v.me,id:v.id,k:v.k}}return b};
const gkey=(i,k=keyOf(mem.me))=>'oslo-fly1-'+i+'-'+k;

// ---------- the air: rising columns, slow sink over water and forest, and wind that is lifted by a hillside
function lift(x,y,z,g){
  if(!A)return 0;const h=z-g,i=clamp((x+7000)/A.g|0,0,A.nx-1),j=clamp((y+8000)/A.g|0,0,A.ny-1);let w=(A.base.charCodeAt(j*A.nx+i)-65)/20-1;
  for(const[a,b,r,s]of A.th){const dx=x-a,dy=y-b;if(Math.abs(dx)>r*2.2||Math.abs(dy)>r*2.2)continue;const q=(dx*dx+dy*dy)/(r*r);w+=s*Math.exp(-q*1.2)-.7*Math.exp(-((Math.sqrt(q)-1.65)**2)*7)}
  w*=clamp(.3+h/160,.3,1);const D=60,gx=(world.hg(x+D,y)-world.hg(x-D,y))/(2*D),gy=(world.hg(x,y+D)-world.hg(x,y-D))/(2*D);w+=clamp((WIND[0]*gx+WIND[1]*gy)*1.7,-1.6,3.4)*Math.exp(-Math.max(0,h)/150);
  return w>0?w*clamp((CEIL-z)/90,0,1):w}
const sinkOf=v=>v<20?2.2+.026*(20-v)**2:2.2+.034*(v-20)**2;

// ---------- choosing a flight
const row=(b,s,m,r,f)=>{const e=el('button','fl');e.type='button';const t=el('span','',b);t.append(el('small','',s));e.append(t);const q=el('em','',m??'–');if(r)q.append(el('small','',(r.me?'record':r.n)+' '+r.v));e.append(q);e.onclick=f;return e};
function menu(){
  if(!st.ready)return;S.mode='fmenu';S.full=false;S.live=null;S.riv=[];S.wp=[];S.wi=0;G.on=false;enter();document.body.classList.remove('race');panel(null);reset(TRIPS[0].s,TRIPS[0].z,TRIPS[0].a);
  const R=i=>{const r=rec(i);return r&&{...r,v:unit(i,r.t)}},B=i=>best(i)?unit(i,best(i)):null;
  card(c=>{c.append(el('p','over','Paraglider'),el('h2','','Choose a flight'),el('h3','fh','Fly to a mark, against the clock'));
    TRIPS.forEach((t,i)=>c.append(row(t.n,t.d,B(i),R(i),()=>brief('trip',i))));c.append(el('h3','fh','Other flights'));
    c.append(row('Precision landing','Three marks. Land as close to the middle as you can.',B(3),R(3),()=>brief('land',0)),row('As far as you can','From Holmenkollen, in any direction. Only a safe landing counts.',B(4),R(4),()=>brief('far',0)),row('Free flight','No clock and no mark, just the city below you.','',null,()=>brief('free',0)));
    const b=el('div','btns'),m=el('button','sec','Menu');m.onclick=toMenu;b.append(m);c.append(b);return k=>k==='Enter'||k==='Space'});
  load().catch(e=>{console.error(e);say('The air did not load. Try again',4000)})}
function reset(s,up,a,abs){
  st.hold=true;st.free=null;st.zoom=1;pl.reset();Object.assign(pl,{x:s[0],y:s[1],puff:1,road:null});city.clear();O.restock();
  Object.assign(G,{x:s[0],y:s[1],a,yaw:a,v:14,b:0,vs:0,air:0,t:0,trace:[],up,z:0,abs,end:0,why:'',near:1e9,imp:0});set()}
// the height of the start is known once the ground there has loaded
function set(){const g=world.hg(G.x,G.y);G.z=(G.abs?g:world.top(G.x,G.y))+G.up;G.agl=G.z-g;sync()}
const sync=()=>{pl.puff=1;pl.x=G.x;pl.y=G.y;pl.a=G.a;pl.z=Math.max(0,G.z-world.hg(G.x,G.y));pl.vx=Math.cos(G.a)*G.v;pl.vy=Math.sin(G.a)*G.v;if(S.mode==='fmenu'||S.mode==='fbrief')pl.vx=pl.vy=0};
const TXT={trip:'The clock stops when you land. Every metre more than five from the middle adds a second, and you must come down within 120 metres.',land:'You begin in the air, near each mark. The middle gives 100 points and every metre costs one. A hard landing costs 15.',far:'The distance is measured in a straight line from Holmenkollen. A crash or the fjord gives nothing.',free:'Land wherever you like and walk on from there, or take off again.'};
function brief(k,i){
  G.k=k;G.i=i;G.got=[];G.ghost=null;S.wp=[];S.wi=0;S.mode='fbrief';aim();const t=TRIPS[i],r=k==='free'?null:rec(k==='trip'?i:k==='land'?3:4),b=k==='free'?0:best(k==='trip'?i:k==='land'?3:4),q=k==='trip'?i:k==='land'?3:4;
  if(k==='trip')ghost(i);
  card(c=>{c.append(el('p','over','Paraglider'),el('h2','',k==='trip'?t.n:k==='land'?'Precision landing':k==='far'?'As far as you can':'Free flight'));const l=[b?'your best '+unit(q,b):'',r?'record '+unit(q,r.t)+' by '+(r.me?'you':r.n):''].filter(Boolean).join(' · ');if(l)c.append(el('p','',l));
    c.append(el('p','rules',TXT[k]),el('p','rules','You always sink a little. Rising air lifts you: look for circling birds and the orange fields on the map, and turn inside them. Water and forest pull you down. Hillsides that face south-west give lift.'),el('p','dim',matchMedia('(pointer:coarse)').matches?'Stick left and right to turn, up for speed. Hold Brake just before the ground for a soft landing.':'A and D turn, W gives speed. S or Space brakes: hold it just before the ground for a soft landing.'));
    const gh=el('p','ask','');gh.style.color='#ffd23c';c.append(gh);S.paint=()=>{const v=G.ghost;gh.style.display=v?'':'none';gh.textContent=v?'You fly against '+v.n+', '+fmt(v.t)+'.':''};S.paint();
    const B=el('div','btns'),mk=(x,f,p,k)=>{const b=el('button',p?'pri':'sec');if(k)b.append(el('kbd','',k));b.append(el('span','',x));b.onclick=f;B.append(b)};mk('Take off',start,true,'Enter');if(k!=='land')mk('Look at the map',()=>O.act.map(true),false,'M');mk('Back',menu,false);c.append(B);return k=>{if(k==='Enter'||k==='Space'){start();return true}}})}
function aim(){if(G.k==='land'){const m=MARKS[G.i];reset(m.s,m.h,Math.atan2(m.e[1]-m.s[1],m.e[0]-m.s[0]),true)}else{const t=TRIPS[G.k==='trip'?G.i:0];reset(t.s,t.z,t.a)}}
const goal=()=>G.k==='trip'?TRIPS[G.i]:G.k==='land'?MARKS[G.i]:null;
function start(){if(S.mode!=='fbrief')return;if(!A){say('Loading the air');load().then(start,()=>say('The air did not load. Try again',4000));return}card(null);S.mode='fcount';G.cd=3.2}
async function ghost(i){
  const r=rec(i);let v=null;const ok=o=>o&&Array.isArray(o.p)&&o.p.length<40000&&o.p.every(n=>typeof n==='number'&&isFinite(n));
  if(r&&!r.me){if(mem.P[r.k])try{const o=JSON.parse(localStorage.getItem(gkey(i,r.k))||'null');if(ok(o)&&Math.abs(o.t-r.t)<.05)v={...o,n:r.n+"'s ghost"}}catch(e){}
    if(!v&&Net.db&&r.id)try{const s=await Net.db.doc('ghosts/'+r.id+'/legs/f1-'+(i+1)).get(),o=s.exists&&s.data();if(ok(o)&&Math.abs(o.t-r.t)<.05)v={t:o.t,p:o.p,n:r.n+"'s ghost"}}catch(e){}}
  if(!v)try{const o=JSON.parse(localStorage.getItem(gkey(i))||'null');if(ok(o))v={...o,n:'your best flight'}}catch(e){}
  if(v&&G.k==='trip'&&G.i===i&&active()){G.ghost=v;if(S.mode==='fbrief')S.paint?.()}}

// ---------- flying
const near=()=>{let b=1e9;if(A)for(const t of A.th){const d=H(t[0]-G.x,t[1]-G.y);if(d<b)b=d}return b};
function tick(real){
  if(!active())return;
  if(S.mode==='fmenu'||S.mode==='fbrief'){if(world.tile(G.x,G.y))set();return}
  if(S.mode==='fcount'){if(!world.tile(G.x,G.y))return;set();G.cd-=real;const n=Math.ceil(G.cd-.2);$('count').textContent=n>0?n:'Go';$('count').style.opacity=1;if(G.cd<=.2){S.mode='fly';st.hold=false;G.v=16;setTimeout(()=>$('count').style.opacity=0,500)}return}
  if(S.mode==='fsink'){if((G.end-=real)<=0&&(!pl.wet||pl.wet.t>3.1))done();return}
  if(S.mode==='fdown'){G.v*=Math.exp(-real*3.5);G.x+=Math.cos(G.a)*G.v*real;G.y+=Math.sin(G.a)*G.v*real;if(G.why){G.b+=(1.2-G.b)*Math.min(1,real*4);G.z=Math.max(world.hg(G.x,G.y),G.z-9*real)}else{G.b*=Math.exp(-real*6);G.z=world.top(G.x,G.y)}G.vs=0;sync();if((G.end-=real)<=0)done();return}
  if(S.mode!=='fly')return;const n=Math.max(1,Math.ceil(real/.017));for(let i=0;i<n&&S.mode==='fly';i++)step(real/n)}
function step(dt){
  const I=O.inp,dz=v=>v>.99?1:Math.max(0,(v-.45)/.55),slow=Math.max(dz(I.down),I.brake?1:0),vt=slow>.05?22-8.5*slow:22+8*Math.max(dz(I.up),I.boost?1:0),dv=clamp((vt-G.v)*1.3,-7,4);G.v+=dv*dt;G.t+=dt;
  const bt=clamp(I.left-I.right,-1,1)*.80;G.b+=clamp(bt-G.b,-2*dt,2*dt);G.a=wrap(G.a+9.81*Math.tan(G.b)/G.v*dt);
  const x=G.x+Math.cos(G.a)*G.v*dt,y=G.y+Math.sin(G.a)*G.v*dt,g=world.hg(x,y);G.air+=(lift(G.x,G.y,G.z,g)-G.air)*Math.min(1,dt*2.5);
  // speed can be turned into height for a moment: that is what makes a soft landing
  const w=G.air-sinkOf(G.v)/Math.pow(Math.cos(G.b),1.4)+clamp(-dv*G.v/9.81*.34,-1.2,2.6);G.vs+=(w-G.vs)*Math.min(1,dt*3.5);
  const z=G.z+G.vs*dt,T=world.top(x,y),T0=world.top(G.x,G.y);
  while(G.t>=G.trace.length/4*2)G.trace.push(Math.round(G.x*10),Math.round(G.y*10),Math.round(G.z*10),0);
  if(z<=T+.15){
    if(T-z>1.8&&T-T0>1.6)return crash('You flew into '+(T-g>1.5?'a building':'the hillside'));
    G.x=x;G.y=y;G.z=T;G.imp=-G.vs;const wet=T-g<1&&world.mat(x,y)===9&&world.deep(x,y);sync();
    if(wet){S.mode='fsink';G.end=1;G.why='You came down in deep water and sank';st.h=95;pl.z=0;pl.sink();return}
    if(G.imp>5.6||G.v>27.5)return crash('You hit the ground too hard',1);
    S.mode='fdown';G.end=1.1;return}
  G.x=x;G.y=y;G.z=Math.min(z,CEIL+5);G.agl=G.z-g;sync();
  if(x<-6900||x>11900||y<-7900||y>7900)return crash('You flew out of the map');
  for(let i=S.wi;i<S.wp.length;i++)if(H(S.wp[i][0]-x,S.wp[i][1]-y)<110){S.wi=i+1;break}
  if(G.air>2.2&&G.said<2&&G.t>4&&G.agl>40&&!G.hot){G.said++;say('Rising air. Turn here to gain height',2600)}G.hot=G.air>1.2}
function crash(why){G.why=why;pl.shake=.9;S.mode='fdown';G.end=1.5}
const off=()=>{const g=goal();return g?H(g.e[0]-G.x,g.e[1]-G.y):0};

// ---------- after the landing
function save(i,v){
  const b=best(i),r=rec(i),nb=better(i,v,b),nr=!r||better(i,v,r.t);if(nb){mem.fly=[0,1,2,3,4].map(k=>k===i?v:best(k));keep()}
  if(nb&&i!==3){const o={t:v,p:[...G.trace,Math.round(G.x*10),Math.round(G.y*10),Math.round(G.z*10),0]};try{localStorage.setItem(gkey(i),JSON.stringify(o))}catch(e){}
    if(i<3&&Net.db&&Net.id&&Net.write!==false&&!Net.all().some(q=>q.id===Net.id&&!q.me&&q.fl?.[i]&&q.fl[i]<v))Net.db.doc('ghosts/'+Net.id+'/legs/f1-'+(i+1)).set(o).catch(()=>{})}
  if(nb)Net.save(); // after the route is stored, because the result is sent together with it
  return(nr?(r?'New record! ':'The first result here. '):'')+(!b?'Your first landing on this one.':nb?'Better than your best, '+unit(i,b)+'.':v===b?'The same as your best.':'Your best is '+unit(i,b)+'.')+(nr&&i<3&&Net.db?' Others will fly against your ghost.':'')}
const soft=()=>G.imp<1.3?'A very soft landing':G.imp<2.9?'A good landing':G.imp<4.2?'A firm landing':'A hard landing';
function done(){
  if(st.map)O.act.map(false);const d=Math.round(off()*10)/10,bad=!!G.why;let over='Paraglider',head,text,again=()=>{brief(G.k,G.k==='trip'?G.i:0)};
  if(G.k==='land'){const p=bad?0:Math.max(0,Math.round(101-Math.max(1,d))-(G.imp>4.2?15:0));G.got.push({to:goal().to,p,t:bad?G.why:d.toFixed(1)+' m from the middle. '+soft()});
    if(G.got.length<MARKS.length){say(p+' points. '+(bad?G.why:Math.round(d)+' m from the middle'),3200);G.i++;aim();S.mode='fcount';G.cd=3.2;return}
    const s=G.got.reduce((a,q)=>a+q.p,0);head=s+' of 300 points';text=s?save(3,s):'No points this time.'}
  else if(bad){head=/water/.test(G.why)?'You sank':/map/.test(G.why)?'Out of the map':'You crashed';text=G.why+'.'+(G.k==='trip'?' There were '+km(d)+' left to '+goal().to+'.':G.k==='far'?' Only a safe landing counts.':'')}
  else if(G.k==='trip'){if(d>120){head='You landed '+km(d)+' away';text=soft()+', but not close enough to '+goal().to+' to count.'}else{const c=Math.floor(G.t*10)/10,pen=Math.round(Math.max(0,d-5)*10)/10,t=Math.round((c+pen)*10)/10;head=fmt(t);text=soft()+', '+d.toFixed(1)+' m from the middle'+(pen?' (+'+pen.toFixed(1)+' s)':'')+'. '+save(G.i,t)}}
  else if(G.k==='far'){const m=Math.round(H(G.x-HOLM[0],G.y-HOLM[1]));head=km(m);text=soft()+' after '+fmt(G.t,0)+' in the air. '+save(4,m)}
  else{head='You have landed';text=soft()+' after '+fmt(G.t,0)+' in the air.'}
  S.mode='fdone';st.hold=true;const t0=performance.now(),walk=G.k==='free'&&!bad&&world.top(G.x,G.y)-world.hg(G.x,G.y)<1.5;
  card(c=>{c.append(el('p','over',over),el('h2','',head),el('p','',text));
    if(G.k==='land'){const L=el('div','res one');G.got.forEach((q,i)=>{const r=el('div','who');r.append(el('b','',i+1),el('span','',q.to[0].toUpperCase()+q.to.slice(1)+': '+q.t),el('em','',q.p));L.append(r)});c.append(L)}
    const B=el('div','btns'),mk=(x,f,p)=>{const b=el('button',p?'pri':'sec',x);b.onclick=f;B.append(b)};mk('Fly again',again,true);if(walk)mk('Walk from here',()=>{const{x,y}=G;S.mode='free';card(null);st.hold=false;pl.reset();pl.z=0;pl.place(x,y)},false);mk('Other flights',menu,false);mk('Menu',toMenu,false);c.append(B);return k=>{if(k==='Enter'||k==='Space'){if(performance.now()-t0>700)again();return true}}})}

// ---------- the camera hangs behind and above, further away the higher you are
function air(dt){
  if(!flying())return null;const g=world.hg(G.x,G.y),h=Math.max(0,G.z-g),c=Math.cos(TILT),d=(68+h*.10)*clamp(st.zoom,.6,2),t=Math.min(1150,Math.max(h/c+d,h/c*1.16));
  G.yaw=wrap(G.yaw+wrap(G.a-G.yaw)*(1-Math.exp(-dt*1.5)));G.ch=G.ch===undefined||S.mode==='fmenu'?t:G.ch+(t-G.ch)*(1-Math.exp(-dt*3));const o=h*Math.tan(TILT);G.zc=G.zc===undefined||Math.abs(G.zc-g)>60?g:G.zc+(g-G.zc)*(1-Math.exp(-dt*3));const k=G.z-G.zc;
  // the lowest ground in view decides how much of the city has to be drawn
  let lo=G.zc;for(let i=0;i<4;i++)for(const s of[-.6,-.3,0,.3,.6]){const q=k*(.2+i*.7);lo=Math.min(lo,world.hg(G.x+Math.cos(G.yaw+s)*q,G.y+Math.sin(G.yaw+s)*q))}
  return{low:G.zc-lo+15,x:G.x+Math.cos(G.yaw)*k*Math.tan(TILT),y:G.y+Math.sin(G.yaw)*k*Math.tan(TILT),h:Math.max(G.ch,k/c*1.14+20),zc:G.zc,yaw:G.yaw}}
function frame(add,see){
  if(!flying())return;const h=(x,y)=>world.hg(x,y);if(S.mode!=='fmenu'||1)add(14,G.x,G.y,G.z-h(G.x,G.y),G.a,[.95,.20,.03],0,-G.b,clamp(-(G.v-22)*.012,-.12,.12),0,4.2);
  const g=goal();if(g){const z=world.top(...g.e)-h(...g.e);if(see(...g.e))add(16,g.e[0],g.e[1],z+1.6,0,[1,1,1],0);tag('fin',(G.k==='trip'?'Finish: ':'Land here: ')+g.to,g.e[0],g.e[1],z+4,'fin','')}
  if(A)for(const[x,y,r,s]of A.th){if(H(x-G.x,y-G.y)>1300)continue;const b=h(x,y),n=Math.round(8+s),up=clamp(G.z-b,120,CEIL-b);tag('th'+x+y,'▲ '+s.toFixed(0)+' m/s',x,y,Math.max(30,up-110),'lift','');for(let i=0;i<n;i++){const u=((i*.618+S.t*.013*(1+i%3*.3))%1),z=up-190+u*230,w=S.t*(.42+.05*(i%4))+i*2.4,q=r*(.25+.35*((i*.37)%1));add(15,x+Math.cos(w)*q,y+Math.sin(w)*q,z,w+1.57,[1,1,1],0,-.35)}}
  const v=G.ghost;if(v&&S.mode==='fly'&&G.t<v.t){const p=pos(v,G.t);if(p){v.x=p.x;v.y=p.y;add(14,p.x,p.y,p.z-h(p.x,p.y),p.a,[1,.62,.05],0,0,0,1,4.2);tag('fgh',v.n,p.x,p.y,p.z-h(p.x,p.y)+10,'who','#ffd23c')}}}
const chase=()=>{const v=G.ghost,g=goal();if(!v||!g||S.mode!=='fly')return'';if(G.t>=v.t)return v.n+' has landed';if(v.x===undefined)return'';const d=H(g.e[0]-v.x,g.e[1]-v.y)-off();return Math.abs(d)<20?'level with '+v.n:km(Math.abs(d))+(d>0?' ahead of ':' behind ')+v.n};
function hud(){
  const on=active()&&S.mode!=='fmenu'&&S.mode!=='fbrief'&&S.mode!=='fdone';$('air').style.display=on?'flex':'none';document.body.classList.toggle('air',active());$('pF').textContent=active()?'Speed':'Sprint';if(!active())return false;
  $('rh').style.display=on?'':'none';$('speed').children[1].textContent='km/h · paraglider';$('puff').style.display='none';const g=goal();
  $('rhLeg').textContent=g?(G.k==='land'?(G.i+1)+' of 3: ':'To ')+g.to:G.k==='far'?'As far as you can':'Free flight';
  $('rhT').textContent=G.k==='far'?km(H(G.x-HOLM[0],G.y-HOLM[1])):G.k==='land'?km(off()):fmt(G.t,G.k==='free'?0:1)==='–'?'0:00':fmt(G.t,G.k==='free'?0:1);
  $('rhS').textContent=[G.k==='trip'?km(off())+' left':G.k==='land'?G.got.reduce((a,q)=>a+q.p,0)+' points':'',chase()].filter(Boolean).join(' · ');
  $('aAlt').textContent=Math.max(0,Math.round(G.z-world.top(G.x,G.y)))+' m up';const v=G.vs,e=$('aVar');e.textContent=(v>=0?'▲ ':'▼ ')+Math.abs(v).toFixed(1)+' m/s';e.style.color=v>.2?'#7fe3a6':v<-3.4?'#ff9a86':'#fff';return true}
// rising air as orange fields, on both maps
function fields(c,X,Y,s){if(A)for(const[x,y,r,p]of A.th){const a=X(x),b=Y(y),q=r*1.15*s;if(a<-q||b<-q||a>innerWidth+q||b>innerHeight+q)continue;c.fillStyle='rgba(255,140,20,'+(.16+p*.045).toFixed(2)+')';c.strokeStyle='rgba(255,120,0,.9)';c.lineWidth=1.5;c.beginPath();c.arc(a,b,q,0,7);c.fill();c.stroke()}}
const spot=(c,x,y,r)=>{c.fillStyle='#ffd23c';c.strokeStyle='#16181c';c.lineWidth=2.5;c.beginPath();c.arc(x,y,r,0,7);c.fill();c.stroke()};
function mini(c,X,Y){fields(c,X,Y,.2);const g=goal();if(g)spot(c,X(g.e[0]),Y(g.e[1]),10)}
function map(c,X,Y,s){fields(c,X,Y,s);const L=(t,p,f)=>{const x=X(p[0]),y=Y(p[1]),w=c.measureText(t).width+16;spot(c,x,y,8);c.fillStyle=f;c.beginPath();c.roundRect(x+13,y-12,w,24,5);c.fill();c.fillStyle='#16181c';c.fillText(t,x+21,y+1.5)};if(G.k!=='land')L('Take-off',TRIPS[G.k==='trip'?G.i:0].s,'#fff');const g=goal();if(g)L('Land here: '+g.to,g.e,'#ffd23c')}
function view(M){const g=goal(),p=g?g.e:[-1500,1500];M.x=(G.x+p[0])/2;M.y=(G.y+p[1])/2;M.s=clamp(Math.min((innerWidth-120)/(Math.abs(G.x-p[0])+1500),(innerHeight-220)/(Math.abs(G.y-p[1])+1500)),.05,.5)}
$('bFly').onclick=e=>{e.currentTarget.blur();menu()};
// the best of each kind, for the lists on the menu
const recs=()=>[['To the Opera',0],['To Frogner Park',1],['To the Palace',2],['Precision landing',3],['Longest flight',4]].map(([t,i])=>{const r=rec(i);return r&&{t,n:r.n,me:r.me,v:unit(i,r.t)}}).filter(Boolean);
return{recs,G,active,flying,menu,brief,start,tick,air,frame,hud,mini,map,view,rec,unit,lift,done,near,TRIPS,MARKS,get A(){return A},stop(){if(active()){pl.z=0;pl.vx=pl.vy=0}G.on=false;$('air').style.display='none';document.body.classList.remove('air')}}}
