// Bike courier: a ten minute shift. Real shops and street addresses, at most three orders in the box, and the player picks the route.
function Courier(X){
const{O,S,el,card,fmt,km,cap,Net,mem,keep,tag,panel,enter,toMenu,pin}=X,{st,city,pl,bus,world,cam,say}=O,$=i=>document.getElementById(i);
const SHIFT=600,BOX=3,OPEN=4,HOME=[-56,544],kr=n=>Math.round(n)+' kr',COL=['#ffd23c','#7fe3a6','#8fc7ff'];
// what is in the box decides how to ride
const GOODS={hot:{n:['Hot dinner','Hot pizza','Hot soup'],r:'Hot: the tip shrinks with time',k:1,tip:.6},cake:{n:['Cream cake','Wedding cake','Fresh pastry'],r:'Fragile: brake gently, avoid bumps',k:1.45,soft:1},flower:{n:['Flowers','A big bouquet'],r:'Fragile: brake gently, avoid bumps',k:1.4,soft:1},
  med:{n:['Medicine'],r:'Urgent: no pay after the deadline',k:1.75,due:1},doc:{n:['Contract to sign','Documents'],r:'Urgent: no pay after the deadline',k:1.7,due:1},par:{n:['Parcel'],r:'Sturdy: no hurry, fixed pay',k:1}};
const G={t:0,pay:0,jobs:[],offers:[],done:[],lost:0,on:false,gen:0,warn:0,open:true,cd:0};let P=null,D=null,seq=0;
const get=()=>P?Promise.resolve():fetch('data/courier.json').then(r=>{if(!r.ok)throw new Error('courier '+r.status);return r.json()}).then(j=>{const f=a=>({x:a[0],y:a[1],st:a[2],nr:a[3],g:a[4],n:a[5]});P=j.p.map(f);D=j.d.map(f)});
const H=Math.hypot,dist=(a,b)=>H(a.x-b.x,a.y-b.y),road=d=>d*1.35,addr=p=>p.st+' '+p.nr,any=L=>L[Math.random()*L.length|0],active=()=>/^c(brief|count|ourier|done)$/.test(S.mode);
let P0=[];
// offers come from shops near the player, to doors some way off
function offer(){
  const used=[...G.offers,...G.jobs].map(o=>o.p),K=G.offers.map(o=>o.p.g),L=[];
  for(const q of P){const d=dist(q,pl);if(d<40||d>750||used.some(u=>dist(u,q)<40)||P0.includes(q))continue;L.push([q,Math.random()*(d<400?1:.6)*(q.g==='hot'||q.g==='par'?.75:1.3)*(K.includes(q.g)?.3:1)])}
  if(!L.length)for(const q of P)if(!used.includes(q))L.push([q,-dist(q,pl)]);
  L.sort((a,b)=>b[1]-a[1]);const p=L[0]?.[0];if(!p)return null;P0.push(p);if(P0.length>12)P0.shift();
  const T=D.filter(q=>{const d=dist(q,p);return d>260&&d<1000&&!used.some(u=>dist(u,q)<40)}),d=any(T.length?T:D),g=GOODS[p.g],m=road(dist(p,d)),pay=Math.round((40+44*m/1000)*g.k/5)*5;
  return{id:++seq,p,d,g,what:any(g.n),m,pay,tip:g.tip?Math.round(pay*g.tip/5)*5:0,T:Math.round((g.due?60:50)+m/(g.due?4.1:4.6)),st:'get',t:0,ok:1}}
const worth=j=>j.g.due&&j.t>j.T?0:(j.pay+(j.tip?j.tip*clamp(1-(j.t-j.T)/(j.T*.6),0,1):0))*(j.g.soft?j.ok:1);
const goal=j=>j.st==='get'?j.p:j.d,slot=()=>{for(let i=0;i<BOX;i++)if(!G.jobs.some(j=>j.s===i))return i;return -1};
function take(o){if(!G.offers.includes(o))return;const s=slot();if(s<0){say('The box is full: three orders at a time');return}G.offers.splice(G.offers.indexOf(o),1);o.s=s;G.jobs.push(o);G.gen=2.5;say('Pick up at '+o.p.n+', '+addr(o.p),2600);if(!G.still||slot()<0)G.open=false;board()}
function drop(j){G.jobs.splice(G.jobs.indexOf(j),1);board()}

// ---------- the order board
function row(num,col,a,b,c,pay,f){const e=el(f?'button':'div','job');if(f){e.type='button';e.onclick=f}const k=el('kbd','',num);if(col){k.style.background=col;k.style.color='#16181c';k.style.borderColor=col}const t=el('span','',a);t.append(el('small','',b));if(c)t.append(el('i','',c));e.append(k,t,el('em','',pay));return e}
const left=j=>j.st==='get'?'Pick up at '+j.p.n+', '+addr(j.p):'Deliver to '+addr(j.d),state=j=>j.st==='get'?j.g.r:j.g.due?(j.t<j.T?fmt(j.T-j.t,0)+' left':'Too late'):j.g.tip?(j.t<j.T?'Full tip for '+fmt(j.T-j.t,0):j.t<j.T*1.6?'The tip is shrinking':'No tip left'):j.g.soft?(j.ok>.995?'In perfect shape':Math.round(j.ok*100)+' % intact'):'No hurry';
// the full list is only up while the player chooses; otherwise a small strip shows what is under way
function board(){
  const B=$('jobs'),on=S.mode==='courier',show=on&&G.open;B.style.display=show?'block':'none';$('bJobs').firstChild.textContent=show?'Hide orders':'Orders';strip();if(!show)return;const y=B.scrollTop;B.textContent='';
  const hd=el('div','jhead'),x0=el('button','','Hide');x0.type='button';x0.append(el('kbd','','O'));x0.onclick=flip;hd.append(el('b','',G.jobs.length?'Orders':'Choose an order'),x0);B.append(hd);
  if(G.jobs.length){B.append(el('h3','','Your orders'));for(const j of mine()){const r=row(j.s+1,COL[j.s],j.what,left(j),state(j),kr(worth(j)));if(j.st==='get'){const x=el('button','jx','Drop');x.type='button';x.title='Give this order back';x.onclick=()=>drop(j);r.append(x)}B.append(r)}}
  const full=slot()<0;B.append(el('h3','',full?'Open orders (your box is full)':'Open orders'));G.offers.forEach((o,i)=>{const r=row('ABCD'[i],'',o.what,trip(o),o.g.r,kr(o.pay)+(o.tip?' + '+o.tip:''),()=>take(o));r.disabled=full;B.append(r)});B.scrollTop=y}
const trip=o=>o.p.n+', '+addr(o.p)+' ('+km(dist(o.p,pl))+')\nto '+addr(o.d)+' ('+km(o.m)+')';
const mine=()=>[...G.jobs].sort((a,b)=>a.s-b.s),speed=()=>H(pl.vx,pl.vy);
const flip=()=>{G.open=!G.open;G.still=speed()<1;board()};
const brief1=j=>j.st==='get'?'Fetch at '+addr(j.p):'To '+addr(j.d),brief2=j=>j.st==='get'?'':j.g.due||j.g.tip?(j.t<j.T?fmt(j.T-j.t,0):j.g.due?'Late':'Cold'):j.g.soft?Math.round(j.ok*100)+' %':'';
function strip(){const Q=$('jstrip');if(S.mode!=='courier'||G.open){Q.style.display='none';return}Q.style.display='block';Q.textContent='';if(!G.jobs.length)Q.append(el('span','js0','Choose an order'));for(const j of mine()){const r=el('span','js'),k=el('kbd','',j.s+1);k.style.background=COL[j.s];r.append(k,el('span','',brief1(j)),el('em','',brief2(j)));Q.append(r)}}

// ---------- a shift from start to end
function brief(){
  if(!st.ready)return;S.mode='cbrief';S.full=false;S.live=null;S.riv=[];S.wp=[];S.wi=0;G.on=false;G.open=true;enter();document.body.classList.remove('race');panel(null);home();
  const m=mem.courier,r=Net.shifts()[0];
  card(c=>{c.append(el('p','over','Bike courier'),el('h2','','A ten minute shift'),el('p','',[m?'Your best shift '+kr(m.best):'',r?'record '+kr(r.t)+' by '+(r.id===Net.id?'you':Net.name(r.id)):''].filter(Boolean).join(' · ')||'Earn as much as you can.'));
    c.append(el('p','rules','You start on foot at Youngstorget: find a city bike or an e-scooter. Choose orders from the board, pick them up and stop at the door to deliver. The box holds three, so orders that lie along the same way pay best.'),el('p','rules','The addresses are marked on the city map. The way there is up to you, with your own waypoints if you like.'),el('p','dim','Fall or crash, and everything in the box is lost. Only what you have delivered when the shift ends is paid.'));
    const B=el('div','btns'),go=el('button','pri'),me=el('button','sec','Menu');go.append(el('kbd','','Enter'),el('span','','Start shift'));go.onclick=start;me.onclick=toMenu;B.append(go,me);c.append(B);return k=>{if(k==='Enter'||k==='Space'){start();return true}}});
  get().catch(e=>{console.error(e);say('The addresses did not load. Try again',4000);P=null})}
function home(){st.hold=true;st.free=null;st.zoom=1;pl.reset();Object.assign(pl,{puff:1,road:null});city.clear();O.restock();bus.t=0;bus.D.clear();bus.N.clear();pl.place(...HOME)}
function start(){if(S.mode!=='cbrief')return;if(!P){say('Loading the addresses');get().then(start,()=>say('The addresses did not load. Try again',4000));return}
  card(null);Object.assign(G,{t:SHIFT,pay:0,jobs:[],offers:[],done:[],lost:0,on:true,gen:0,warn:0,cd:3.2,fell:0,go:false,still:true,open:true});P0=[];pv=null;S.mode='ccount';for(let i=0;i<OPEN;i++){const o=offer();if(o)G.offers.push(o)}}
function end(){
  S.mode='cdone';G.on=false;st.hold=true;st.ff=false;if(st.map)O.act.map(false);pl.vx=pl.vy=0;board();const T=G.pay,old=mem.courier?.best||0,best=T>old,rec=Net.shifts()[0],t0=performance.now();
  mem.courier={best:Math.max(T,old),n:(mem.courier?.n||0)+1,d:best?G.done.length:mem.courier?.d||0};keep();if(best)Net.saveShift();
  card(c=>{c.append(el('p','over','Shift over'),el('h2','',kr(T)),el('p','',(G.done.length===1?'1 delivery. ':G.done.length+' deliveries. ')+(!T?'Nothing was delivered this time.':best?(!rec||T>rec.t?(Net.db&&Net.id&&rec?'New record! ':''):'')+(old?kr(T-old)+' better than your best.':'Your first paid shift.'):T===old?'The same as your best.':kr(old-T)+' behind your best.')+(G.lost?' '+(G.lost===1?'1 order was':G.lost+' orders were')+' lost in falls.':'')+(G.jobs.some(j=>j.st==='go')?' What was still in the box is not paid.':'')));
    if(G.done.length){const L=el('div','res');G.done.forEach((j,i)=>{const r=el('div','who');r.append(el('b','',i+1),el('span','',j.what+' to '+addr(j.d)),el('em','',kr(j.got)));L.append(r)});c.append(L)}
    const B=el('div','btns'),a=el('button','pri','Another shift'),m=el('button','sec','Menu');a.onclick=brief;m.onclick=toMenu;B.append(a,m);c.append(B);return k=>{if(k==='Enter'||k==='Space'){if(performance.now()-t0>700)brief();return true}}})}
let pv=null,boardT=0;
function tick(dt,real){
  if(S.mode==='ccount'){G.cd-=real;const n=Math.ceil(G.cd-.2);$('count').textContent=n>0?n:'Go';$('count').style.opacity=1;if(G.cd<=.2){S.mode='courier';st.hold=false;board();setTimeout(()=>$('count').style.opacity=0,500)}return}
  if(S.mode!=='courier')return;const sp=speed();
  // the clock waits until the first order is chosen or the player sets off, and setting off folds the list away
  if(!G.go&&(G.jobs.length||sp>1))G.go=true;if(G.open&&G.still&&sp>1.4){G.open=false;board()}if(!G.go)return;G.t-=dt;if(G.t<=60&&!G.warn){G.warn=1;say('One minute left of the shift',3000)}
  if(G.t<=0){G.t=0;end();return}
  for(const j of G.jobs)if(j.st==='go')j.t+=dt;
  for(let i=S.wi;i<S.wp.length;i++)if(H(S.wp[i][0]-pl.x,S.wp[i][1]-pl.y)<18){S.wi=i+1;break}
  // the box feels hard braking and knocks: anything that takes speed off faster than normal brakes do
  const v=H(pl.vx,pl.vy),ty=pl.car?.ty;if(pv&&ty>=8&&pv.ty===ty&&pv.v>2.4&&!pl.hurt){const hit=Math.max(0,pv.v-v-6.3*dt);if(hit>.02)for(const j of G.jobs)if(j.st==='go'&&j.g.soft)j.ok=Math.max(.2,j.ok-hit*.07)}pv={v,ty};
  if(pl.hurt){const n=G.jobs.filter(j=>j.st==='go').length;if(n){G.lost+=n;G.fell=n;G.jobs=G.jobs.filter(j=>j.st!=='go');board()}
    if(pl.down>1.7&&!(pl.wet&&pl.wet.t<3.2)){const w=pl.hurt.why;pl.place(pl.x,pl.y);say(w+(G.fell?'. The goods are ruined':'')+'. Find a new ride',3600);G.fell=0}return}
  if(v<2.4&&!pl.fresh)for(const j of[...G.jobs]){const q=goal(j);if(H(q.x-pl.x,q.y-pl.y)>10)continue;
    if(j.st==='get'){j.st='go';j.t=0;say(j.what+' picked up. Deliver to '+addr(j.d),3200)}
    else{j.got=Math.round(worth(j));G.pay+=j.got;G.done.push(j);G.jobs.splice(G.jobs.indexOf(j),1);say(j.got?'Delivered. +'+kr(j.got):'Delivered too late. No pay',3000)}board()}
  // new offers fill the gaps, and far away ones are replaced
  if((G.gen-=dt)<=0){G.gen=2.5;if(G.offers.length<OPEN){const o=offer();if(o){G.offers.push(o);board()}}else{const i=G.offers.findIndex(o=>dist(o.p,pl)>1100);if(i>=0){G.offers.splice(i,1);board()}}}
  if((boardT-=real)<=0){boardT=1;if(!$('jobs').matches(':hover')||G.jobs.length)live()}}
// once a second only the numbers change, so nothing moves under a finger
function live(){strip();const B=$('jobs');if(B.style.display==='none')return;const R=B.querySelectorAll('div.job'),L=[...G.jobs].sort((a,b)=>a.s-b.s);if(R.length!==L.length)return board();L.forEach((j,i)=>{R[i].querySelector('i').textContent=state(j);R[i].querySelector('em').textContent=kr(worth(j))});B.querySelectorAll('button.job').forEach((r,i)=>{const o=G.offers[i];if(o)r.querySelector('small').textContent=trip(o)})}

// ---------- in the city, on the small map and on the big one
function frame(add,see){if(S.mode!=='courier'&&S.mode!=='ccount')return;for(const j of G.jobs){const q=goal(j);if(see(q.x,q.y))add(12,q.x,q.y,Math.sin(S.t*3)*.15,S.t,[1,3,5].map(i=>(parseInt(COL[j.s].slice(i,i+2),16)/255)**2.2),0,0,0,0,0);tag('j'+j.id,(j.s+1)+' '+(j.st==='get'?'Pick up: '+j.p.n:'Deliver: '+addr(j.d)),q.x,q.y,5,'job',COL[j.s])}}
function mini(c,A,B){for(const j of G.jobs){const q=goal(j),x=A(q.x),y=B(q.y);if(x<0||y<0||x>380||y>380)continue;num(c,x,y,j.s+1,COL[j.s],13)}}
function num(c,x,y,n,f,r,sq){c.save();c.fillStyle=f;c.strokeStyle='#16181c';c.lineWidth=2;c.beginPath();if(sq)c.roundRect(x-r*.9,y-r*.9,r*1.8,r*1.8,3);else c.arc(x,y,r,0,7);c.fill();c.stroke();c.fillStyle='#16181c';c.font='900 '+Math.round(r*1.25)+'px Overpass,sans-serif';c.textAlign='center';c.textBaseline='middle';c.fillText(n,x,y+1);c.restore()}
function map(c,A,B){
  const lab=(t,x,y,f)=>{const w=c.measureText(t).width+16;c.fillStyle=f;c.strokeStyle='#16181c';c.lineWidth=1.5;c.beginPath();c.roundRect(x+15,y-12,w,24,5);c.fill();c.stroke();c.fillStyle='#16181c';c.fillText(t,x+23,y+1.5)};
  if(slot()>=0)G.offers.forEach((o,i)=>{const x=A(o.p.x),y=B(o.p.y),u=A(o.d.x),v=B(o.d.y);num(c,u,v,'ABCD'[i],'#fff',9,1);num(c,x,y,'ABCD'[i],'#fff',11);lab(o.what+', '+kr(o.pay),x,y,'#fff')});
  for(const j of G.jobs){if(j.st==='get'){num(c,A(j.d.x),B(j.d.y),j.s+1,COL[j.s],11,1);lab(addr(j.d),A(j.d.x),B(j.d.y),COL[j.s])}const q=goal(j),x=A(q.x),y=B(q.y);num(c,x,y,j.s+1,COL[j.s],12,j.st==='go');lab(j.st==='get'?'Pick up: '+j.p.n:'Deliver: '+addr(j.d),x,y,COL[j.s])}}
function hud(){const on=S.mode==='courier'||S.mode==='ccount';$('bJobs').style.display=on?'':'none';if(!on){$('jobs').style.display=$('jstrip').style.display='none';return false}
  $('rh').style.display='';$('rhLeg').textContent=G.done.length===1?'1 delivery':G.done.length+' deliveries';$('rhT').textContent=fmt(G.t,0)==='–'?'0:00':fmt(G.t,0);$('rhS').textContent=kr(G.pay)+' earned · '+G.jobs.filter(j=>j.st==='go').length+' of 3 in the box';return true}
function key(k){if(S.mode!=='courier')return false;if(k==='KeyO'){flip();return true}return false}
$('bCour').onclick=e=>{e.currentTarget.blur();brief()};$('jstrip').onclick=e=>{e.currentTarget.blur();flip()};$('bJobs').onclick=e=>{e.currentTarget.blur();flip()};
return{G,active,brief,start,tick,frame,mini,map,hud,key,end,take,worth,stop(){G.on=false;$('jobs').style.display='none';$('bJobs').style.display=$('jstrip').style.display='none'},get P(){return P},get D(){return D}}}
