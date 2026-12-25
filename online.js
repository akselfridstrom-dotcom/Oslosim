// Shared records on the open website. Offers the game the same three doors as Claude does (db, user, room),
// backed by the small server in server/. Without an address here, or without contact, results stay in this browser.
(()=>{
const HOST=self.OSLO_HOST||'oslosim.thegrid2040.workers.dev';if(!HOST||self.claude?.use||!self.WebSocket)return;
let key='';try{key=localStorage.getItem('oslo-key')||'';if(!/^[0-9a-f]{32}$/.test(key)){key=[...crypto.getRandomValues(new Uint8Array(16))].map(b=>b.toString(16).padStart(2,'0')).join('');localStorage.setItem('oslo-key',key)}}catch(e){return}
let ws=null,id='',board=null,wait=1000,last=null,q=0,beat=0,met;const first=new Promise(r=>met=r),subs=[],asks=new Map();
const send=m=>{if(ws?.readyState!==1)return false;ws.send(JSON.stringify(m));return true};
const snap=()=>({docs:Object.entries(board).map(([id,p])=>({id,data:()=>({p})})),metadata:{fromCache:false}});
const trace=(n,i,t)=>{try{const M=JSON.parse(localStorage.getItem('oslo-race-3')||'{}'),k='p_'+n.toLowerCase(),o=JSON.parse(localStorage.getItem('oslo-ghost3-'+i+(k===M.first?'':'-'+k))||'null');return o&&Math.abs(o.t-t)<.05?o.p:null}catch(e){return null}};
// sends only what the server does not have, each time with the route that proves it
function push(){
  if(!last||!board||ws?.readyState!==1)return;const have=new Map((board[id]||[]).map(v=>[v.n.toLowerCase(),v]));
  for(const v of last){const o=have.get(v.n.toLowerCase()),legs=[];v.l.forEach((t,i)=>{if(t&&(!o?.l[i]||t<o.l[i]-.01)){const p=trace(v.n,i,t);if(p)legs.push({i,t,m:v.m[i],p})}});
    // flights: three trips on time, landing points, and distance. All but the points come with their route
    (v.fl||[]).forEach((t,i)=>{const h=o?.fl?.[i]||0;if(!t||h&&(i<3?t>h-.01:t<=h))return;let p=null;if(i!==3)try{const g=JSON.parse(localStorage.getItem('oslo-fly1-'+i+'-p_'+v.n.toLowerCase())||'null');p=g&&Math.abs(g.t-t)<.05?g.p:null}catch(e){}if(p||i===3)legs.push({i:20+i,t,p})});
    const s={q:++q,n:v.n};if(v.tot&&(!o?.tot||v.tot<o.tot-.01))s.tot=v.tot;if(v.kr>(o?.kr||0))s.kr=v.kr;
    // one leg at a time keeps each message small; the total goes last, since it is checked against the legs
    for(const g of legs)send({save:{q:++q,n:v.n,legs:[g]}});if(s.tot||s.kr)send({save:s})}}
function open(){
  let w;try{w=new WebSocket((/^localhost:/.test(HOST)?'ws://':'wss://')+HOST+'/live')}catch(e){return}ws=w;
  w.onopen=()=>{send({hi:key});clearInterval(beat);beat=setInterval(()=>{if(w.readyState===1)w.send('ping')},45000)};
  w.onmessage=e=>{if(e.data==='pong')return;let m;try{m=JSON.parse(e.data)}catch(x){return}
    if(m.id){id=m.id;wait=1000}
    if(m.board){board=m.board;met();for(const f of subs)f(snap());if(m.id)push()}
    if(m.ghost){asks.get(m.ghost)?.(m);asks.delete(m.ghost)}
    if(m.no?.length)console.warn('Not accepted by the server:',m.no.join(', '))};
  w.onclose=()=>{clearInterval(beat);if(ws!==w)return;ws=null;for(const f of asks.values())f({});asks.clear();setTimeout(open,wait*(.7+Math.random()*.6));wait=Math.min(wait*2,120000)}}
const db={collection:()=>({onSnapshot(f){subs.push(f);if(board)setTimeout(()=>f(snap()),0)}}),
  doc:path=>({async set(v){if(path.startsWith('times/')){last=v.p;push()}},
    get(){const[,who,,leg]=path.split('/'),n=++q;return new Promise(r=>{const done=m=>r({exists:!!m.p,data:()=>({t:m.t,p:m.p})});asks.set(n,done);if(!send({ghost:{id:who,i:+leg.slice(3)-1+(leg[0]==='f'?20:0),q:n}})){asks.delete(n);done({})}else setTimeout(()=>{if(asks.delete(n))done({})},8000)})}})};
const user={id:async()=>id,can:async()=>true,profiles:async()=>({})};
self.OSLO_NET={use:async n=>{if(n==='room')return null;await first;return n==='db'?db:n==='user'?user:null}};
open()})();
