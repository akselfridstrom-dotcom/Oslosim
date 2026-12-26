{
const $=i=>document.getElementById(i),go=$('go'),fail=m=>{go.disabled=true;go.firstChild.textContent=m};
const MARK=[['Opera House',150,-279],['Royal Palace',-1264,796],['City Hall',-915,225],['Stortinget',-554,335],['Munch Museum',293,-476],['Akershus Fortress',-772,-370],['Oslo Cathedral',-173,282],['Oslo Central Station',168,109],['National Theatre',-880,488],['National Museum',-1185,189],['Aker Brygge',-1230,103],['Astrup Fearnley Museum',-1570,-342],['Frogner Park, Monolith',-2858,1970],['Holmenkollen ski jump',-4691,6076],['Ullevaal Stadion',-878,4360],['Bislett Stadion',-929,1672],['Olaf Ryes plass',462,1435],['St. Hanshaugen',-486,1911],['Youngstorget',-56,544],['Botanical Garden',1143,911],['Fram Museum',-2825,-740],['Ekebergparken',540,-1270],['Intility Arena',3167,888],['Nydalen',1172,4670],['Majorstuen',-1944,2235],['Lambertseter',3377,-4088],['Grorud',7404,5428]];
const LIGHTS=[
  {n:'Day',sun:[-.46,-.52,.72],sunC:[2.9,2.62,2.2],sky:[.80,.88,1.02],gnd:[.36,.34,.31],night:0,exp:.62,bloom:2.2,grade:[1.02,1.0,.97]},
  {n:'Evening',sun:[-.86,.18,.36],sunC:[3.5,1.95,.98],sky:[.50,.54,.74],gnd:[.24,.20,.19],night:.28,exp:.82,bloom:1.6,grade:[1.09,.97,.90]},
  {n:'Night',sun:[.38,-.42,.80],sunC:[.13,.18,.32],sky:[.105,.135,.225],gnd:[.055,.06,.085],night:1,exp:1.38,bloom:1.0,grade:[.95,.98,1.10]}];
const nz=v=>{const l=Math.hypot(...v);return v.map(x=>x/l)};LIGHTS.forEach(l=>l.sun=nz(l.sun));
let store={};try{store=JSON.parse(localStorage.getItem('oslo-simulator')||'{}')}catch(e){}
const st={light:store.light??0,snow:!!store.snow,tilt:!!store.tilt,zoom:1,playing:false,t:0,free:null,L:null,sn:store.snow?1:0,ti:store.tilt?1:0,h:150,q:Math.min(devicePixelRatio||1,1.5),map:false};
const mix=(a,b,t)=>Array.isArray(a)?a.map((v,i)=>v+(b[i]-v)*t):typeof a==='number'?a+(b-a)*t:b;
st.L={...LIGHTS[st.light]};
if(!Gfx){fail('This browser has no WebGL 2');throw new Error('no webgl2')}
let meta,city,pl,mapImg,bus;const hooks={};const tiles=new Map(),pending=new Map(),workers=[];
// ---------- terrain: everything in the simulation is measured from the local ground, this adds the ground itself
// fine heights for the tiles near the player, a rough grid for the rest of the city
const land=new Map();let RG=null,lk=-1,lt=null;const raw=(d,n,a,b)=>{const i=a|0,j=b|0,u=a-i,v=b-j,k=j*n+i;return((d[k]*(1-u)+d[k+1]*u)*(1-v)+(d[k+n]*(1-u)+d[k+n+1]*u)*v)/25-20};
const hg=(x,y)=>{if(!RG)return 0;const g=meta.grid,X=clamp(x-g[0],0,g[2]*1000-.01),Y=clamp(y-g[1],0,g[3]*1000-.01),i=X/1000|0,j=Y/1000|0,k=j*32+i;if(k!==lk){lk=k;lt=land.get(k)}if(lt)return raw(lt.h,513,Math.min(511.999,(X-i*1000)*.512),Math.min(511.999,(Y-j*1000)*.512));return raw(RG.d,RG.nx,Math.min(RG.nx-1.001,X/RG.s),Math.min(RG.ny-1.001,Y/RG.s))},hgt=(x,y)=>pl&&pl.tun?0:hg(x,y);GND.h=hg;
const world={snow:0,hgt,hg,
  // rise per metre in direction a
  slope(x,y,a,d=2){const c=Math.cos(a)*d,s=Math.sin(a)*d,g=(hgt(x+c,y+s)-hgt(x-c,y-s))/(2*d);return Math.abs(g)>.4?0:clamp(g,-.2,.2)}, // steps and quay edges do not roll anyone away
 
  tile(x,y){const[X,Y,,,T]=meta.grid;return tiles.get(Math.floor((x-X)/T)+','+Math.floor((y-Y)/T))},
  mat(x,y){const t=this.tile(x,y);if(!t||!t.ras)return 1;return t.ras[(((y-t.y)/2|0)*500)+((x-t.x)/2|0)]},
  // under a roof or a raised part of a building, also where a street runs through it
  roof(x,y){const t=this.tile(x,y);if(!t||!t.rf)return false;const i=((y-t.y)/2|0)*500+((x-t.x)/2|0);return(t.rf[i>>3]>>(i&7)&1)===1},
  // the highest thing at a place: a roof, or the ground
  top(x,y){const t=this.tile(x,y),g=hg(x,y);if(!t||!t.top)return g;const v=t.top[((y-t.y)/2|0)*500+((x-t.x)/2|0)];return v?Math.max(g,v/10-20):g},
  ready(x,y){const[X,Y,NX,NY,T]=meta.grid,i=Math.floor((x-X)/T),j=Math.floor((y-Y)/T);return i<0||j<0||i>=NX||j>=NY||tiles.has(i+','+j)},
  // share of water around a point, smooth across the 2 m cells
  wet(x,y){const u=(x-1)/2,v=(y-1)/2,i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,m=(p,q)=>this.mat((i+p)*2+1,(j+q)*2+1)===9?1:0;return(m(0,0)*(1-a)+m(1,0)*a)*(1-b)+(m(0,1)*(1-a)+m(1,1)*a)*b},
  // fountains, reflecting pools and tiny ponds can be waded through
  pool(x,y){if(!this.PL){this.PL=new Map();for(const p of meta.pools||[]){let a=1e9,b=1e9,c=-1e9,d=-1e9;for(let i=0;i<p.length;i+=2){a=Math.min(a,p[i]);c=Math.max(c,p[i]);b=Math.min(b,p[i+1]);d=Math.max(d,p[i+1])}for(let j=Math.floor(b/100);j<=Math.floor(d/100);j++)for(let i=Math.floor(a/100);i<=Math.floor(c/100);i++){const k=i+','+j;if(!this.PL.has(k))this.PL.set(k,[]);this.PL.get(k).push(p)}}}
    for(const p of this.PL.get(Math.floor(x/100)+','+Math.floor(y/100))||[]){let n=false;for(let i=0,j=p.length-2;i<p.length;j=i,i+=2)if((p[i+1]>y)!==(p[j+1]>y)&&x<(p[j]-p[i])*(y-p[i+1])/(p[j+1]-p[i+1])+p[i])n=!n;if(n)return true}return false},
  deep(x,y){if(this.mat(x,y)!==9||this.wet(x,y)<.7||this.pool(x,y))return false;let n=0;for(let j=-2;j<3;j++)for(let i=-2;i<3;i++)if(this.mat(x+i*2,y+j*2)===9)n++;return n>9},
  waves:[],wave(x,y,s){if(this.waves.length<48)this.waves.push([x,y,hg(x,y)+.7,0,s,Math.random()])},
  walls(x,y,r,f){for(const[ax,ay]of this.corner(x,y,r+22)){const t=this.tile(ax,ay);if(!t||!t.seg)continue;const lx=x-t.x,ly=y-t.y,k=v=>clamp(v/25|0,0,39);
    for(let cy=k(ly-r);cy<=k(ly+r);cy++)for(let cx=k(lx-r);cx<=k(lx+r);cx++){const c=cy*40+cx;for(let q=t.sc[c];q<t.sc[c+1];q++){const i=t.sl[q]*4,s=t.seg,dx=s[i+2]-s[i],dy=s[i+3]-s[i+1],l=dx*dx+dy*dy||1e-6,u=clamp(((lx-s[i])*dx+(ly-s[i+1])*dy)/l,0,1),px=lx-s[i]-dx*u,py=ly-s[i+1]-dy*u,d=Math.hypot(px,py);if(d<r&&d>1e-4)f(px/d,py/d,r-d)}}}},
  // walls push back on a body; returns the hardest change of speed
  hitWalls(b){const q=CAR[b.ty],r=q.l/2+.3;let j=0;for(const[ax,ay]of this.corner(b.x,b.y,r+22)){const t=this.tile(ax,ay);if(!t||!t.seg)continue;const lx=b.x-t.x,ly=b.y-t.y,k=v=>clamp(v/25|0,0,39);for(let cy=k(ly-r);cy<=k(ly+r);cy++)for(let cx=k(lx-r);cx<=k(lx+r);cx++){const c=cy*40+cx;for(let z=t.sc[c];z<t.sc[c+1];z++){const i=t.sl[z]*4,s=t.seg,x0=s[i],y0=s[i+1],dx=s[i+2]-x0,dy=s[i+3]-y0,l=Math.hypot(dx,dy);if(l<.05)continue;const h=sat(b.x,b.y,b.a,q.l/2,q.w,t.x+x0+dx/2,t.y+y0+dy/2,Math.atan2(dy,dx),l/2,.05);if(h)j=Math.max(j,collide(b,null,h,true,.12,.35))}}}return j},
  decks(x,y){const o=[];for(const t of tiles.values())if(t)for(const d of t.decks)if(x>d.bb[0]&&x<d.bb[2]&&y>d.bb[1]&&y<d.bb[3])o.push(d);return o},
  corner(x,y,r){const[X,Y,,,T]=meta.grid,u=(x-X)%T,v=(y-Y)%T;if(u>r&&v>r&&u<T-r&&v<T-r)return this.tile(x,y)?[[x,y]]:[];const s=new Map();for(const a of[-r,r])for(const b of[-r,r]){const t=this.tile(x+a,y+b);if(t)s.set(t,[x+a,y+b])}return s.values()},
  parked(x,y,r,f){for(const[ax,ay]of this.corner(x,y,r)){const t=this.tile(ax,ay);if(!t||!t.cars)continue;const c=t.cars;for(let j=0;j<16;j++){const X=t.x+(j&3)*250,Y=t.y+(j>>2)*250;if(x<X-r||x>X+250+r||y<Y-r||y>Y+250+r)continue;for(let i=t.co[j];i<t.co[j+1];i++){const px=c[i*6]+t.x,py=c[i*6+1]+t.y;if(Math.abs(px-x)<r&&Math.abs(py-y)<r)f(t,i,{x:px,y:py,z:c[i*6+2],a:c[i*6+3],ty:c[i*6+4],c:paintOf(c[i*6+5]),v:0,vx:0,vy:0,om:0,dyn:0,roll:0,pitch:0})}}}}};
// ---------- loading
const get=async(u,b)=>{const r=await fetch('data/'+u);if(!r.ok)throw new Error(u+' '+r.status);return b?r.blob():r.text()};
const pic=async u=>{const b=await get(u,true),i=new Image();i.src=URL.createObjectURL(b);await i.decode();return i};
// coloured light on the ground round the buildings in data/extra.json: [x, y, reach, r, g, b]
let glows=[];
let prog=0;const bar=(n,t)=>{prog=Math.max(prog,n);go.lastChild.style.width=prog*100+'%';if(t)go.firstChild.textContent=t};
(async()=>{
  try{
    bar(.05);const[m,roads,tx,mp,tr,rc,ro]=await Promise.all([get('meta.json').then(t=>(bar(.12),JSON.parse(t))),get('roads.json').then(t=>(bar(.35),t)),pic('tex.webp').then(t=>(bar(.45),t)),pic('map.webp').then(t=>(bar(.5),t)),get('transit.json').then(JSON.parse),get('race.json').then(JSON.parse),pic('rough.webp')]);
    meta=m;mapImg=mp;{const c=document.createElement('canvas');c.width=ro.width;c.height=ro.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(ro,0,0);const a=x.getImageData(0,0,ro.width,ro.height).data,d=new Uint16Array(ro.width*ro.height);for(let i=0;i<d.length;i++)d[i]=a[i*4]<<8|a[i*4+1];RG={d,nx:ro.width,ny:ro.height,s:31.25};Gfx.origin(m.grid[0],m.grid[1])}
    Gfx.textures(tx);Gfx.backdrop(mp);const pal=m.pal.map(h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)));
    const extra=await get('extra.json').then(JSON.parse).catch(e=>(console.warn('extra',e.message),[]));
    glows=extra.flatMap(h=>{const l=Math.hypot(...h.u),a=h.u[0]/l,b=h.u[1]/l,s=h.flip?-1:1;return(h.glow||[]).map(([u,v,r,...c])=>[h.origin[0]+a*u-b*s*v,h.origin[1]+b*u+a*s*v,r,...c])});
    // one self-contained worker script, so it runs the same wherever the page is hosted
    const src=await Promise.all(['common.js','earcut.js','extra.js','worker.js'].map(u=>fetch(u).then(r=>r.text()))),code=URL.createObjectURL(new Blob([src[0]+'\n'+src[1]+'\n;'+src[2]+'\n;'+src[3].replace(/^importScripts.*$/m,'')],{type:'text/javascript'}));
    const CY_=await get('cycle.json').then(JSON.parse).catch(e=>(console.warn('cycle',e.message),null));
    const HM_=await get('homes.json').then(JSON.parse).catch(e=>(console.warn('homes',e.message),null));
    for(let i=0;i<2;i++){const w=new Worker(code);w.busy=0;w.onerror=e=>console.error('worker',e.message);w.onmessage=({data})=>got(w,data);w.postMessage({rough:RG});w.postMessage({extra});if(HM_)w.postMessage({homes:HM_});w.postMessage({roads,cyc:CY_,pal,grid:m.grid});workers.push(w)}
    await new Promise(r=>setTimeout(r));const R=parseRoads(roads,CY_);bar(.62);await new Promise(r=>setTimeout(r));
    city=new City(R,m.grid);bar(.7);tunnels(R);pl=new Player(city,world);bus=new Transit(tr,city);
    pl.place(rc.legs[0].s[0]-60,rc.legs[0].s[1]-40);lanes();city.prepare(against);spots();
    bar(.72,'Building the streets');window.OSLO={hud,mapDraw,act,st,city,pl,bus,world,tiles,meta,Gfx,frame,tick,cam,inp,touch,hooks,say,begin,save,race:rc,MARK,docks,restock};Race(window.OSLO);requestAnimationFrame(loop);
  }catch(e){console.error(e);fail('The city data did not load. Reload to retry.')}
})();
// a coarse index of every tram and bus path
const way=new Map();
function lanes(){for(const l of bus.L){if(l.m==='T')continue;for(let s=0;s<l.c[l.c.length-1];s+=3){const p=bus.pt(l,s),k=Math.floor(p.x/12)+','+Math.floor(p.y/12);let a=way.get(k);if(!a)way.set(k,a=[]);a.push(p.x,p.y,p.a,l.M.ty)}}}
// does a tram or bus come the other way here?
function against(x,y,a){for(let i=-1;i<2;i++)for(let j=-1;j<2;j++){const w=way.get((Math.floor(x/12)+i)+','+(Math.floor(y/12)+j));if(w)for(let q=0;q<w.length;q+=4)if(Math.cos(w[q+2]-a)<-.8&&Math.hypot(w[q]-x,w[q+1]-y)<2.3)return true}return false}
function inWay(x,y,a,ty){for(let i=-1;i<2;i++)for(let j=-1;j<2;j++){const w=way.get((Math.floor(x/12)+i)+','+(Math.floor(y/12)+j));if(w)for(let q=0;q<w.length;q+=4)if(sat(x,y,a,CAR[ty].l/2,CAR[ty].w,w[q],w[q+1],w[q+2],3,CAR[w[q+3]].w+.3))return true}return false}
function tunnels(R){
  const v=[],I=[],u=[];const f=new Float32Array(9),U=new Uint32Array(f.buffer),put=(x,y,a,b,hw,c)=>{f[0]=x;f[1]=y;f[2]=0;f[3]=a;f[4]=b;f[5]=0;f[6]=hw;U[7]=127<<16;U[8]=c;for(let i=0;i<9;i++)u.push(U===0?0:f[i]);bits.push(U[7],U[8])},bits=[];
  let n=0;const lay=(e,hw,c)=>{const p=e.p,k=e.c.length;for(let i=1;i<k;i++){const ax=p[i*3-3],ay=p[i*3-2],bx=p[i*3],by=p[i*3+1],l=Math.hypot(bx-ax,by-ay);if(l<.05)continue;const dx=(bx-ax)/l,dy=(by-ay)/l;for(const[x,y,s]of[[ax-dx*.4,ay-dy*.4,e.c[i-1]],[bx+dx*.4,by+dy*.4,e.c[i]]])for(const z of[1,-1])put(x-dy*hw*z,y+dx*hw*z,hw*z,s,hw,c);I.push(n+1,n+3,n+2,n+1,n+2,n);n+=4}};
  const T=R.E.filter(e=>e.f&4&&e.k<=7);for(const e of T)lay(e,e.w/2+1.1,22<<24);for(const e of T)lay(e,e.w/2,(e.k|(Math.min(15,e.l)|(e.f&1)<<4)<<8|4<<24)>>>0);
  const F=new Float32Array(u),W=new Uint32Array(F.buffer);for(let i=0;i<n;i++){W[i*9+7]=bits[i*2];W[i*9+8]=bits[i*2+1]}Gfx.setTunnels(F,new Uint32Array(I));
}
function got(w,o){
  if(o.dec){landed(o);return}
  w.busy--;const k=o.ti+','+o.tj;if(o.err){pending.delete(k);console.error(k,o.err);tiles.set(k,null);return}
  const[X,Y,,,T]=meta.grid;o.ox=X+o.ti*T;o.oy=Y+o.tj*T;
  // no parked cars where a tram or bus needs the space
  for(let i=0;i<o.cf.length;i+=6){const x=o.cf[i]+o.ox,y=o.cf[i+1]+o.oy;if(inWay(x,y,o.cf[i+3],o.cf[i+4]))o.cf[i]=-1e6}const t=Gfx.upload(o);t.k=k;t.used=st.t;coming.push(t);
}
// new parts of the city and new heights are taken in bit by bit while playing
const coming=[],heights=[];
function intake(){const all=!st.playing||st.gapNow;let n=all?9:1;while(heights.length&&n-->0)settle(heights.shift());
  Gfx.pump(all?4e7:1.6e6);while(coming.length&&!coming[0].W.wait){const t=coming.shift();pending.delete(t.k);tiles.set(t.k,t)}st.jobs=coming.length+heights.length}
// heights and open sky come as pictures of 3 x 3 tiles, unpacked by a worker
const lands=new Map();
function fetchLand(f){if(lands.has(f))return;lands.set(f,1);Promise.all([get('h'+f+'.webp',true),get('s'+f+'.webp',true)]).then(async([hb,sb])=>{if(typeof OffscreenCanvas==='undefined'||st.noOff)return landed({dec:f,o:split(await px(hb),await px(sb))});const w=workers.reduce((a,b)=>b.busy<a.busy?b:a);w.postMessage({dec:f,hb,sb})}).catch(e=>{console.warn(f,e.message);setTimeout(()=>lands.delete(f),3000)})}
const px=async b=>{const i=new Image();i.src=URL.createObjectURL(b);await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(i,0,0);URL.revokeObjectURL(i.src);return[x.getImageData(0,0,i.width,i.height).data,i.width,i.height]};
function landed({dec,o,err}){if(err){console.warn(err);st.noOff=true;lands.delete(dec);return}const[I,J]=dec.split('_').map(Number);
  o.forEach((t,q)=>heights.push({t,i:I*3+t.i,j:J*3+t.j,last:q===o.length-1,dec}))}
function settle({t,i,j,last,dec}){t.used=st.t;land.set(j*32+i,t);for(const w of workers)w.postMessage({land:{i,j,h:t.h,w:t.w}});t.w=null;lk=-1;if(!last)return;
  if(land.size>81){const old=new Map();for(const[k,t]of land){const f=((k&31)/3|0)+'_'+((k>>5)/3|0);old.set(f,Math.max(old.get(f)||0,t.used))}for(const[f]of[...old].sort((a,b)=>a[1]-b[1]).slice(0,old.size-8)){if(f===dec)continue;lands.delete(f);const[I,J]=f.split('_').map(Number);for(let a=0;a<3;a++)for(let b=0;b<3;b++){const i=I*3+a,j=J*3+b;if(land.delete(j*32+i))for(const w of workers)w.postMessage({land:{i,j}})}}lk=-1}}
// tiles come in files of 3 x 3; each file is fetched once
const files=new Map();
function bundle(i,j){const k='b'+(i/3|0)+'_'+(j/3|0)+'.json';if(!files.has(k))files.set(k,get(k).then(t=>new Map(JSON.parse(t))).catch(e=>{files.delete(k);throw e}));return files.get(k).then(m=>m.get(i+'_'+j))}
function stream(cx,cy,r){
  const[X,Y,NX,NY,T]=meta.grid,L=[];for(let j=Math.floor((cy-r-Y)/T);j<=(cy+r-Y)/T;j++)for(let i=Math.floor((cx-r-X)/T);i<=(cx+r-X)/T;i++)if(i>=0&&j>=0&&i<NX&&j<NY)L.push([i,j,Math.hypot(X+(i+.5)*T-cx,Y+(j+.5)*T-cy)]);
  L.sort((a,b)=>a[2]-b[2]);let need=0;const keep=new Set();
  // the terrain comes first: a tile needs its own heights and those of its neighbours
  const F=new Set();for(const[i,j]of L)for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)if(i+a>=0&&j+b>=0&&i+a<NX&&j+b<NY){const k=(j+b)*32+i+a,t=land.get(k);if(t)t.used=st.t;else F.add(((i+a)/3|0)+'_'+((j+b)/3|0))}
  let q=0;for(const f of F)if(q++<3)fetchLand(f);
  up:{const I0=Math.floor((cx-X)/T-1.5),J0=Math.floor((cy-Y)/T-1.5);for(let j=J0;j<J0+4;j++)for(let i=I0;i<I0+4;i++){const t=land.get(j*32+i);if(t&&i>=0&&j>=0&&i<NX&&j<NY&&Gfx.land(i,j,t,!st.playing||st.gapNow)&&st.playing&&!st.gapNow)break up}
  }
  const flat=(i,j)=>{for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)if(i+a>=0&&j+b>=0&&i+a<NX&&j+b<NY&&!land.has((j+b)*32+i+a))return true;return false};
  for(const[i,j]of L){const k=i+','+j;keep.add(k);if(tiles.has(k)){const t=tiles.get(k);if(t)t.used=st.t;continue}need++;if(pending.has(k)||flat(i,j))continue;if(pending.size>=4)continue;pending.set(k,1);
    bundle(i,j).then(text=>{const w=workers.reduce((a,b)=>b.busy<a.busy?b:a);w.busy++;w.postMessage({ti:i,tj:j,text})}).catch(e=>{console.warn(k,e.message);setTimeout(()=>pending.delete(k),3000)})}
  if(tiles.size>20){const old=[...tiles.entries()].filter(([k,t])=>t&&!keep.has(k)).sort((a,b)=>a[1].used-b[1].used);while(tiles.size>17&&old.length){const[k,t]=old.shift();Gfx.drop(t);tiles.delete(k)}}
  return need;
}
// ---------- input
const keys=new Set(),inp={up:0,down:0,left:0,right:0,brake:0},touch={x:0,y:0,b:0,f:0};
const say=(()=>{let h;return(m,ms=2200)=>{const t=$('toast');t.textContent=m;t.style.opacity=1;clearTimeout(h);h=setTimeout(()=>t.style.opacity=0,ms)}})();
const label=(b,t)=>$(b).firstChild.textContent=t;
const ui=()=>{label('bTime',LIGHTS[st.light].n);label('bSnow',st.snow?'Winter':'Summer');label('bView',st.tilt?'Tilted':'Top-down')};ui();
const save=()=>{try{localStorage.setItem('oslo-simulator',JSON.stringify({light:st.light,snow:st.snow,tilt:st.tilt,pos:pl?{x:Math.round(pl.x),y:Math.round(pl.y)}:null}))}catch(e){}};
const act={time(){st.light=(st.light+1)%3;ui();save()},snow(){st.snow=!st.snow;ui();save()},view(){st.tilt=!st.tilt;ui();save()},map(v){st.map=v??!st.map;$('map').classList.toggle('on',st.map);if(st.map){keys.clear();mapOpen()}else{mapDirty=false;hooks.mapClose?.()}},use(){if(hooks.use?.())return;const m=pl.toggle();if(m)say(m)}};
const begin=()=>{if(!st.ready||st.playing)return;st.playing=true;$('start').classList.add('off');document.body.classList.add('play');if(matchMedia('(pointer:coarse)').matches)$('touch').classList.add('on')};
$('bTime').onclick=e=>{act.time();e.currentTarget.blur()};$('bSnow').onclick=e=>{act.snow();e.currentTarget.blur()};$('bView').onclick=e=>{act.view();e.currentTarget.blur()};$('bMap').onclick=$('bMini').onclick=e=>{act.map(true);e.currentTarget.blur()};$('bClose').onclick=()=>act.map(false);
addEventListener('keydown',e=>{if(e.target?.tagName==='INPUT')return;
  if(e.ctrlKey||e.metaKey||e.altKey||!pl)return;const k=e.code;
  if(st.playing&&/^(Arrow|Space)/.test(k))e.preventDefault();if(e.repeat)return;if(hooks.key?.(e))return;
  if(k==='Escape'){if(st.map)act.map(false);return}
  if(k==='KeyM')return act.map();if(k==='KeyT')return act.time();if(k==='KeyN')return act.snow();if(k==='KeyC')return act.view();
  if(!st.playing||st.map)return;if(k==='KeyE'||k==='Enter'||k==='KeyF')return act.use();
  if(k==='Equal'||k==='NumpadAdd')st.zoom=clamp(st.zoom/1.25,.45,16);if(k==='Minus'||k==='NumpadSubtract')st.zoom=clamp(st.zoom*1.25,.45,16);
  keys.add(k)});
addEventListener('keyup',e=>keys.delete(e.code));addEventListener('blur',()=>keys.clear());
const view=$('view'),ptr=new Map();let pinch=0;
view.addEventListener('wheel',e=>{e.preventDefault();st.zoom=clamp(st.zoom*Math.exp(clamp(e.deltaY,-120,120)*.0022),.45,16)},{passive:false});
view.addEventListener('pointerdown',e=>{if(!st.playing)return;view.setPointerCapture(e.pointerId);ptr.set(e.pointerId,[e.clientX,e.clientY]);pinch=0});
view.addEventListener('pointermove',e=>{const p=ptr.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];
  if(ptr.size===2){ptr.set(e.pointerId,[e.clientX,e.clientY]);const[a,b]=[...ptr.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pinch)st.zoom=clamp(st.zoom*pinch/d,.45,16);pinch=d;return}
  if(!st.free&&Math.hypot(dx,dy)<6)return;const s=2*Math.tan(cam.fov/2)*cam.h/innerHeight;if(!st.free)st.free={x:cam.x,y:cam.y};st.free.x-=dx*s;st.free.y+=dy*s;ptr.set(e.pointerId,[e.clientX,e.clientY])});
for(const n of['pointerup','pointercancel'])view.addEventListener(n,e=>{ptr.delete(e.pointerId);pinch=0});
{const s=$('stick'),k=s.firstChild,mv=e=>{const r=s.getBoundingClientRect();let x=(e.clientX-r.left-68)/52,y=(e.clientY-r.top-68)/52;const l=Math.max(1,Math.hypot(x,y));x/=l;y/=l;touch.x=x;touch.y=-y;k.style.transform=`translate(${x*46}px,${y*46}px)`};
s.onpointerdown=e=>{s.setPointerCapture(e.pointerId);mv(e)};s.onpointermove=e=>{if(e.buttons||e.pointerType==='touch')mv(e)};s.onpointerup=s.onpointercancel=()=>{touch.x=touch.y=0;k.style.transform=''};
$('pB').onpointerdown=()=>touch.b=1;$('pB').onpointerup=$('pB').onpointercancel=()=>touch.b=0;$('pE').onclick=()=>act.use();$('pF').onpointerdown=()=>touch.f=1;$('pF').onpointerup=$('pF').onpointercancel=()=>touch.f=0}
function read(){
  const d=(...a)=>a.some(k=>keys.has(k))?1:0;inp.up=d('KeyW','ArrowUp');inp.down=d('KeyS','ArrowDown');inp.left=d('KeyA','ArrowLeft');inp.right=d('KeyD','ArrowRight');inp.brake=d('Space')||touch.b;inp.boost=d('ShiftLeft','ShiftRight')||touch.f;
  if(touch.x||touch.y){
    if(pl.car){const w=Math.atan2(touch.y,touch.x),l=Math.hypot(touch.x,touch.y),df=wrap(w-pl.a);inp.up=l>.25?l*(Math.abs(df)>2.2?.5:1):0;inp.left=clamp(df*1.8,0,1);inp.right=clamp(-df*1.8,0,1)}
    else{inp.up=Math.max(0,touch.y);inp.down=Math.max(0,-touch.y);inp.right=Math.max(0,touch.x);inp.left=Math.max(0,-touch.x)}}
  if(st.free&&(inp.up||inp.down||inp.left||inp.right))st.free=null;
}
// ---------- one step
const cam={x:0,y:0,h:150,r:100,fov:.86,vx:0,vy:0};let obj=new Float32Array(12*6000);
function tick(dt){
  st.t+=dt;read();if(world.waves.length){for(const w of world.waves)w[3]+=dt;world.waves=world.waves.filter(w=>w[3]<4.2)}
  const a=LIGHTS[st.light],k=1-Math.exp(-dt*1.6);for(const n of['sun','sunC','sky','gnd','night','exp','bloom','grade'])st.L[n]=mix(st.L[n],a[n],k);st.L.sun=nz(st.L.sun);
  st.sn+=((st.snow?1:0)-st.sn)*k;if(Math.abs(st.sn-(st.snow?1:0))<.01)st.sn=st.snow?1:0;world.snow=st.sn;st.ti+=((st.tilt?1:0)-st.ti)*(1-Math.exp(-dt*4));
  const here=world.tile(pl.x,pl.y),run=st.playing&&(!st.map||hooks.racing?.());
  if(run){const f=st.hold?0:((pl.wait||pl.ride||pl.busy>0)&&(inp.brake||st.ff)?6:1);st.rate=f;bus.step(dt*f,cam,!!here||!!pl.ride);
    const ev=bus.update(pl,hooks.exit?.());if(ev)hooks.ride?.(ev);if(pl.busy>0)pl.busy=Math.max(0,pl.busy-dt*f);
    // effort: sprinting on foot, bike or board drains, resting refills
    const can=!pl.car||pl.car.ty===8;pl.boost=can&&inp.boost&&pl.puff>.02&&(inp.up||inp.down||inp.left||inp.right)?1:0;pl.puff=clamp(pl.puff+(pl.boost?-dt/11:dt/16),0,1);if(pl.puff<=.02)inp.boost=0;
    if(pl.fresh&&here)pl.settle(dt);
    if(hooks.flying?.());else if(here&&!st.hold&&!pl.fresh&&!pl.wait&&!pl.ride&&!(pl.busy>0))pl.step(dt,inp);else if(!pl.ride)pl.vx=pl.vy=0;
    docks();hooks.tick?.(dt*f,dt)}else bus.step(st.playing?0:dt,cam,!!here);
  const v=Math.hypot(pl.vx,pl.vy),base=pl.tun?48:st.playing?(pl.ride?105:pl.wait?60:pl.car?(light(pl.car)?50+v*1.7:62+v*1.5):44):118;
  st.h+=(base-st.h)*(1-Math.exp(-dt*(st.playing?1.5:.4)));cam.h=clamp(st.h*st.zoom,20,1150);
  const tx=st.free?st.free.x:pl.x+pl.vx*.55,ty=st.free?st.free.y:pl.y+pl.vy*.55,far=Math.hypot(tx-cam.x,ty-cam.y)>600,q=st.free||far||pl.jump?1:1-Math.exp(-dt*7);pl.jump=false;cam.x+=(tx-cam.x)*q;cam.y+=(ty-cam.y)*q;if(pl.shake>.03&&!matchMedia('(prefers-reduced-motion:reduce)').matches){cam.x+=(Math.random()-.5)*pl.shake*.9;cam.y+=(Math.random()-.5)*pl.shake*.9}
  {const t=pl.tun?0:Math.max(hgt(cam.x,cam.y),hgt(pl.x,pl.y)*.5+hgt(cam.x,cam.y)*.5)+(st.free?0:Math.min(pl.z,8));st.zc=st.zc===undefined||far?t:st.zc+(t-st.zc)*(1-Math.exp(-dt*4))}
  const av=st.air=hooks.air?.(dt)||null;if(av){cam.x=av.x;cam.y=av.y;cam.h=av.h;st.zc=av.zc;st.free=null}
  const hh=Math.tan(cam.fov/2)*cam.h,asp=innerWidth/innerHeight;cam.hx=hh*asp;cam.hy=hh;cam.r=Math.hypot(hh,hh*asp);
  st.gapNow=!here;intake();
  const need=st.need=av?stream(cam.x+Math.cos(av.yaw)*hh*.5,cam.y+Math.sin(av.yaw)*hh*.5,Math.max(cam.hx,cam.hy)*1.35+220):stream(cam.x,cam.y,Math.max(cam.hx,cam.hy)*(st.tilt?1.7:1.05)+260);
  if(!st.ready){const L=[...tiles.values()].filter(Boolean).length;bar(.72+.28*Math.min(1,L/Math.max(1,L+need)));if(need===0||L>=4){st.ready=true;go.disabled=false;go.firstChild.textContent='Explore freely';go.lastChild.style.width='0';hooks.ready?.()}}
  if((!st.map||hooks.racing?.())&&here)city.step(dt,pl,cam,[...tiles.values()].filter(Boolean));
}
const dock=new Map(),kicks=[];let dockT=0;
// shared e-scooters stand along the pavements of the inner city
function spots(){for(const e of city.R.E)if(e.s>1&&e.k>=3&&e.k<=6&&e.L>35&&!(e.f&12)&&!e.up){const x=e.p[0],y=e.p[1],d=Math.hypot(x+300,y-1200),n=e.L/70;for(let i=0;i<n;i++)if(rnd(e.i*13+i*7)<(d<3200?.17:d<6500?.07:.02)){const s=e.L*(.2+.6*rnd(e.i*5+i)),sd=rnd(e.i+i*3)<.5?1:-1,q=city.at(e,s),o=(e.w/2+e.s-.5)*sd;kicks.push([q.x-q.dy*o,q.y+q.dx*o,Math.atan2(q.dy,q.dx),1+(rnd(e.i*3+i)*3|0)])}}bus.kicks=kicks}
// every bike, scooter and parked car back where it was
function restock(){city.idle=[];dock.clear();dockT=0;for(const[t,i,x]of city.taken)t.cars[i*6]=x;city.taken=[]}
function docks(){if((dockT-=.016)>0)return;dockT=.4;
  for(const[i,b]of kicks.entries()){const id='k'+i,d=Math.max(Math.abs(b[0]-pl.x),Math.abs(b[1]-pl.y));if(d<300&&!dock.has(id)&&world.tile(b[0],b[1])){const L=[];if(world.mat(b[0],b[1])!==200&&!inWay(b[0],b[1],b[2],8))for(let k=0;k<b[3];k++){const c={ty:9,c:rnd(i)<.5?[.02,.35,.20]:[.75,.20,.02],x:b[0]+Math.cos(b[2])*k*.62,y:b[1]+Math.sin(b[2])*k*.62,z:0,a:b[2]+1.35+rnd(i+k)*.3,v:0,vx:0,vy:0,om:0,dyn:0,roll:.1,pitch:0,br:0};city.idle.push(c);L.push(c)}dock.set(id,L)}else if(d>620&&dock.has(id)){const L=dock.get(id);city.idle=city.idle.filter(c=>!L.includes(c));dock.delete(id)}}
  for(const[i,b]of bus.bikes.entries()){const d=Math.max(Math.abs(b[0]-pl.x),Math.abs(b[1]-pl.y));if(d<320&&!dock.has(i)&&world.tile(b[0],b[1])){const n=city.near(b[0],b[1],40,e=>e.k<9),q=n?city.at(n.e,n.s):{dx:1,dy:0},L=[];
    // the rack stands beside the carriageway, never on it
    let o=0;const free=v=>[-2,0,2].every(k=>{const m=world.mat(b[0]+q.dx*k-q.dy*v,b[1]+q.dy*k+q.dx*v);return m!==201&&m!==204&&m!==200&&m!==203&&m!==9})&&!inWay(b[0]-q.dy*v,b[1]+q.dx*v,0,8);for(const v of[0,1.5,-1.5,3,-3,4.5,-4.5,6,-6,8,-8,10,-10])if(free(v)){o=v;break}
    for(let k=0;k<6;k++){const c={ty:8,c:[.06,.26,.50],x:b[0]+q.dx*(k-2.5)*.75-q.dy*o,y:b[1]+q.dy*(k-2.5)*.75+q.dx*o,z:0,a:Math.atan2(q.dx,-q.dy),v:0,vx:0,vy:0,om:0,dyn:0,roll:.08,pitch:0,br:0};city.idle.push(c);L.push(c)}dock.set(i,L)}
  else if(d>620&&dock.has(i)){const L=dock.get(i);city.idle=city.idle.filter(c=>!L.includes(c)||c===pl.car);dock.delete(i)}}}
function frame(dt=.016){
  // in the air the picture is wide and full: keep the number of pixels within reason
  const s=st.air?Math.min(st.q,Math.sqrt(2.1e6/(innerWidth*innerHeight))):st.q,w=Math.max(320,Math.round(innerWidth*s)),h=Math.max(240,Math.round(innerHeight*s));Gfx.size(w,h);
  const cx=cam.x,cy=cam.y,mx=st.air?Math.max(cam.hx,cam.hy)*2.2:cam.hx*(st.tilt?1.7:1)+16,my=st.air?mx:cam.hy*(st.tilt?2:1)+16,see=(x,y)=>Math.abs(x-cx)<mx&&Math.abs(y-cy)<my;
  const B=Array.from({length:17},()=>[]),P=[],li=[],nt=pl.tun?1:st.L.night;
  const add=(ty,x,y,z,a,c,w,roll=0,pitch=0,ghost=0,pv=.35)=>{if(ghost>=4)z+=hgt(x,y)+4.7-ghost;else if(ty<10&&z<.25){const d=Math.max(.5,CAR[ty].b/2),e=CAR[ty].w,ca=Math.cos(a),sa=Math.sin(a),f=hgt(x+ca*d,y+sa*d),b=hgt(x-ca*d,y-sa*d),l=hgt(x-sa*e,y+ca*e),q=hgt(x+sa*e,y-ca*e);z+=(f+b)/2;pitch+=clamp(Math.atan((f-b)/2/d),-.4,.4);if(ty<8)roll+=clamp(Math.atan((l-q)/2/e),-.3,.3)}else z+=hgt(x,y);B[ty].push(x-cx,y-cy,z,a,c[0],c[1],c[2],w,roll,pitch,ghost,pv)},man=(x,y,z,a,c,ph,roll=0,ghost=0,pv=0)=>P.push(x-cx,y-cy,z+hgt(x,y)-(ghost>=4?ghost-4.7:0),a,c[0],c[1],c[2],ph,roll,0,ghost,pv);
  const beams=(x,y,a,ty,br)=>{if(nt<.05)return;const q=CAR[ty],f=Math.cos(a),g=Math.sin(a),l=q.l/2-.2;li.push(x-cx+f*l,y-cy+g*l,26,a,1.5*nt,1.38*nt,1.12*nt,1);li.push(x-cx-f*l,y-cy-g*l,br?6:3.6,0,(br?1.5:.5)*nt,.03,.02,0)};
  for(const c of city.traffic)if(!!(c.e.f&4)===pl.tun&&see(c.x,c.y)){add(c.ty,c.x,c.y,c.z,c.a,c.c,c.br,c.roll,(c.pitch||0)+(c.dyn>0?0:c.pz||0),c.out<1?2+c.out:0);beams(c.x,c.y,c.a,c.ty,c.br)}
  for(const c of city.gone)if(see(c.x,c.y)&&!pl.tun)add(c.ty,c.x,c.y,c.z,c.a,c.c,-1,c.roll||0,c.pitch||0,2+c.out);
  for(const c of city.sunk)if(see(c.x,c.y)&&!pl.tun)add(c.ty,c.x,c.y,0,c.a,c.c,-1,c.roll||0,c.pitch||0,4+c.d,c.ty>=8?0:.35);
  for(const c of city.idle)if(see(c.x,c.y)&&!pl.tun)add(c.ty,c.x,c.y,c.z+(c.lie?.12:0),c.a,c.c,-1,c.roll||0,c.pitch||0,0,c.ty>=8?0:.35);
  if(!pl.tun)for(const c of city.trams)if(c.mods)c.mods.forEach((m,i)=>{if(!m.tun&&see(m.x,m.y)){add(c.ty,m.x,m.y,m.z+.02,m.a,c.c[i],0);if(!i)beams(m.x,m.y,m.a,c.ty,0);if(nt>.05)li.push(m.x-cx,m.y-cy,7,0,.45*nt,.40*nt,.28*nt,0)}});
  if(!pl.tun)for(const c of city.svc)c.mods.forEach((m,i)=>{const mine=pl.ride&&pl.ride.l===c.l&&pl.ride.k===c.k;if((!m.tun||mine)&&see(m.x,m.y)){add(c.ty,m.x,m.y,m.z+.02,m.a,c.c,0);if(!i&&!m.tun)beams(m.x,m.y,m.a,c.ty,0);if(nt>.05||m.tun)li.push(m.x-cx,m.y-cy,m.tun?16:7,0,.45*nt,.40*nt,.28*nt,0)}});
  if(!pl.tun&&cam.h<(st.air?330:620))for(const t of tiles.values())if(t){const c=t.cars;for(let j=0;j<16;j++){const X=t.x+(j&3)*250-cx,Y=t.y+(j>>2)*250-cy;if(X>mx||X+250<-mx||Y>my||Y+250<-my)continue;for(let i=t.co[j];i<t.co[j+1];i++){const x=c[i*6]+t.x,y=c[i*6+1]+t.y;if(see(x,y))add(c[i*6+4],x,y,c[i*6+2],c[i*6+3],paintOf(c[i*6+5]),-1)}}}
  for(const p of city.peds)if(see(p.x,p.y)&&!pl.tun)man(p.x,p.y,p.z+Math.abs(p.roll)*.12,p.a,p.c,p.ph,p.roll);
  // a person on foot, bike or board
  const who=(m,x,y,z,a,c,ph,col,roll=0,ghost=0)=>{if(m===1){add(8,x,y,z,a,col||[.06,.26,.50],0,roll,0,ghost,0);man(x-Math.cos(a)*.12,y-Math.sin(a)*.12,z+.28,a,c,ph,roll,ghost,-.28);if(nt>.05)li.push(x-cx+Math.cos(a),y-cy+Math.sin(a),11,a,.7*nt,.68*nt,.6*nt,1)}
    else if(m===2){add(9,x,y,z,a,col||[.02,.35,.20],0,roll,0,ghost,0);man(x-Math.cos(a)*.08,y-Math.sin(a)*.08,z+.18,a,c,.35,roll,ghost,-.18);if(nt>.05)li.push(x-cx+Math.cos(a),y-cy+Math.sin(a),9,a,.6*nt,.58*nt,.5*nt,1)}else man(x,y,z+Math.abs(roll)*.12,a,c,ph,roll,ghost)};
  if(!pl.tun&&cam.h<420)for(const[i,g]of city.sig.entries())if(Math.abs(g.x-cx)<mx+70&&Math.abs(g.y-cy)<my+70)for(const v of g.I)if(see(v.x,v.y)){const u=city.lamp(i,v.ph),c=[[.03,.95,.18],[1,.55,.02],[1,.03,.02]][u];add(13,v.x,v.y,v.z,v.a,c,1,0,0,0,0);li.push(v.x-cx,v.y-cy,5,0,c[0]*(.12+.6*nt),c[1]*(.12+.6*nt),c[2]*(.12+.6*nt),0)}
  if(nt>.05&&!pl.tun)for(const[x,y,r,...c]of glows)if(see(x,y))li.push(x-cx,y-cy,r,0,c[0]*nt,c[1]*nt,c[2]*nt,0);
  hooks.frame?.({add,who,beams,li,see,cx,cy});const ME=[.85,.22,.02],un=pl.wet?4+pl.wet.d:0;
  if(!pl.ride&&!(pl.busy>0)&&!st.air){if(light(pl.car)){who(pl.car.ty-7,pl.x,pl.y,pl.z,pl.a,ME,pl.ph,pl.car.c,pl.roll,un)}else if(pl.car){add(pl.car.ty,pl.x,pl.y,pl.z,pl.a,pl.car.c,pl.car.br,pl.roll,pl.pitch,un);if(un<5)beams(pl.x,pl.y,pl.a,pl.car.ty,pl.car.br)}else{man(pl.x,pl.y,pl.z+Math.abs(pl.roll)*.12,pl.a,ME,pl.ph,pl.roll,un);if(nt>.05&&un<5)li.push(pl.x-cx,pl.y-cy,9,0,.55*nt,.5*nt,.4*nt,0)}}
  let n=0;const groups=[];B.push(P);const tot=B.reduce((a,b)=>a+b.length,0);if(tot>obj.length)obj=new Float32Array(tot*2);B.forEach((b,i)=>{obj.set(b,n);groups.push([i<17?i:'ped',n/12,b.length/12]);n+=b.length});
  // skid marks are kept relative to a fixed corner so they stay precise
  let sk=[];if(pl.skids.length){sk=new Float32Array(pl.skids);const ox=world.sx=Math.round(cx/500)*500,oy=world.sy=Math.round(cy/500)*500;for(let i=0;i<sk.length;i+=3){sk[i]=pl.skids[i]-ox;sk[i+1]=pl.skids[i+1]-oy}}
  const[gx,gy,gw,gh,gt]=meta.grid;Gfx.render({gap:st.need>0,box:[gx,gy,gx+gw*gt,gy+gh*gt],cx,cy,h:cam.h,fov:cam.fov,tilt:st.air?.62:st.ti*.62,yaw:st.air?st.air.yaw:undefined,low:st.air?st.air.low:undefined,tiles:[...tiles.values()].filter(Boolean),L:st.sn>0?{...st.L,exp:st.L.exp*(1-.10*st.sn),sunC:st.L.sunC.map(v=>v*(1-.38*st.sn*st.L.night)),sky:st.L.sky.map(v=>v*(1-.42*st.sn*st.L.night))}:st.L,obj:obj.subarray(0,Math.max(12,n)),groups,lights:new Float32Array(li),waves:new Float32Array(world.waves.flatMap(w=>[w[0]-cx,w[1]-cy,w[2],w[3],w[4],w[5],0,0])),snow:st.sn,time:st.t,tunnel:pl.tun,skids:sk,sx:world.sx||0,sy:world.sy||0,zc:st.zc||0,me:[pl.x-cx,pl.y-cy,pl.z+1+hgt(pl.x,pl.y),st.playing&&!(st.air&&pl.z>90)&&!pl.ride&&!st.free?1:0],dark:pl.busy>0?.5:pl.ride&&pl.under?.62:0,still:matchMedia('(prefers-reduced-motion:reduce)').matches});
}
// ---------- street name, speed, minimap
const mc=$('mini').firstChild,mx=mc.getContext('2d');let hudT=0,lastName='';
const RC=['#ffc65c','#ffc65c','#fff6e0','#fff6e0','#f4efe4','#e6e1d8','#e6e1d8','#c9c4ba','#e8dcc6','#e6e1d8','#b5a888','#2f7fc4','#3a3a40','#e0702c'];
function hud(){
  const sp=Math.round(Math.hypot(pl.vx,pl.vy)*3.6);$('speed').firstChild.textContent=sp;$('speed').children[1].textContent='km/h · '+(pl.ride?pl.ride.l.M.n.toLowerCase()+' '+pl.ride.l.r:pl.car?CAR[pl.car.ty].n.toLowerCase():'on foot');$('puff').style.display=!pl.ride&&(!pl.car||pl.car.ty===8)?'block':'none';$('puff').firstChild.style.width=pl.puff*100+'%';hooks.hud?.();
  const px=st.free?st.free.x:pl.x,py=st.free?st.free.y:pl.y,n=(!st.free&&pl.on&&pl.on.e.n?{e:pl.on.e}:city.near(px,py,45,e=>e.n>0&&e.k<=8&&!!(e.f&4)===pl.tun)),nm=n?meta.names[n.e.n]:'';
  let a=null,bd=1e9;for(const p of meta.places){const d=Math.hypot(p[1]-px,p[2]-py)/(p[3]===3?1.35:p[3]===2?1.1:1);if(d<bd){bd=d;a=p[0]}}
  let lm=null,ld=170;for(const m of MARK){const d=Math.hypot(m[1]-px,m[2]-py);if(d<ld){ld=d;lm=m[0]}}
  const key=nm+a+lm+pl.tun;if(key!==lastName){lastName=key;$('street').textContent=nm||a||'Oslo';$('area').textContent=[lm,nm&&a!==lm?a:null,pl.tun?'in the tunnel':null].filter(Boolean).join(' · ')}
  // minimap: 380 px across covers about 560 m
  const S=st.air?.2:.68,W=380,[X0,Y0,NX,NY,T]=meta.grid,Y1=Y0+NY*T;mx.fillStyle='#3d7391';mx.fillRect(0,0,W,W);const R=W/2/S;mx.imageSmoothingQuality='high';
  mx.globalAlpha=.9;mx.drawImage(mapImg,(px-R-X0)/4,(Y1-py-R)/4,2*R/4,2*R/4,0,0,W,W);mx.globalAlpha=1;mx.lineCap='round';mx.lineJoin='round';
  const seen=new Set(),L=[];if(!st.air)city.scan(px,py,R+20,e=>{if(seen.has(e.i)||e.k===7&&e.f&64||!!(e.f&4)!==pl.tun||e.k===12)return;seen.add(e.i);L.push(e)});L.sort((a,b)=>(a.k>10?-a.k:b.k)-(b.k>10?-b.k:a.k)||b.k-a.k);
  for(const pass of[0,1])for(const e of L){if(e.k>10&&!pass)continue;mx.strokeStyle=pass?RC[e.k]:'rgba(30,34,40,.55)';mx.lineWidth=(e.k>10?1.6:Math.max(3,e.w*S*1.15))+(pass?0:2.4);mx.beginPath();for(let i=0;i<e.p.length;i+=3){const x=W/2+(e.p[i]-px)*S,y=W/2-(e.p[i+1]-py)*S;i?mx.lineTo(x,y):mx.moveTo(x,y)}mx.stroke()}
  hooks.mini?.(mx,x=>W/2+(x-px)*S,y=>W/2-(y-py)*S);
  const ax=W/2+clamp((pl.x-px)*S,-150,150),ay=W/2-clamp((pl.y-py)*S,-150,150);mx.save();mx.translate(ax,ay);mx.rotate(-pl.a);mx.fillStyle='#e8332a';mx.strokeStyle='#fff';mx.lineWidth=3;mx.beginPath();mx.moveTo(15,0);mx.lineTo(-10,9);mx.lineTo(-5,0);mx.lineTo(-10,-9);mx.closePath();mx.stroke();mx.fill();mx.restore();
}
// ---------- city map
const bc=$('map').firstChild,bx=bc.getContext('2d'),M={x:0,y:0,s:.12};let mapDirty=false,mp=null;
function mapOpen(){M.x=pl.x;M.y=pl.y;M.s=Math.max(.13,innerWidth/7000);hooks.mapOpen?.($('map').querySelector('.hint'),M);mapDirty=true}
function mapDraw(){
  const d=Math.min(2,devicePixelRatio||1),W=innerWidth,H=innerHeight;if(bc.width!==Math.round(W*d)||bc.height!==Math.round(H*d)){bc.width=Math.round(W*d);bc.height=Math.round(H*d)}
  const[X0,Y0,NX,NY,T]=meta.grid,X=x=>W/2+(x-M.x)*M.s,Y=y=>H/2-(y-M.y)*M.s;bx.setTransform(d,0,0,d,0,0);bx.fillStyle='#2c5468';bx.fillRect(0,0,W,H);bx.imageSmoothingQuality='high';bx.drawImage(mapImg,X(X0),Y(Y0+NY*T),NX*T*M.s,NY*T*M.s);
  bx.font='700 15px Overpass,sans-serif';bx.textBaseline='middle';const used=[];hooks.map?.(bx,X,Y,M.s,used);
  if(!hooks.racing?.())for(const[n,x,y]of MARK){const px=X(x),py=Y(y);if(px<-80||py<-20||px>W+80||py>H+20)continue;const w=bx.measureText(n).width+18,b=[px-8,py-14,w+16,28];bx.fillStyle='#ffd23c';bx.strokeStyle='#16181c';bx.lineWidth=2;bx.beginPath();bx.arc(px,py,6,0,7);bx.fill();bx.stroke();if(used.some(u=>u[0]<b[0]+b[2]&&b[0]<u[0]+u[2]&&u[1]<b[1]+b[3]&&b[1]<u[1]+u[3]))continue;used.push(b);bx.fillStyle='rgba(14,18,24,.86)';bx.beginPath();bx.roundRect(px+11,py-13,w,26,5);bx.fill();bx.fillStyle='#fff';bx.fillText(n,px+20,py+1.5)}
  bx.save();bx.translate(X(pl.x),Y(pl.y));bx.rotate(-pl.a);bx.fillStyle='#e8332a';bx.strokeStyle='#fff';bx.lineWidth=3;bx.beginPath();bx.moveTo(15,0);bx.lineTo(-10,9);bx.lineTo(-5,0);bx.lineTo(-10,-9);bx.closePath();bx.stroke();bx.fill();bx.restore();
}
const zoomAt=(x,y,f)=>{const wx=M.x+(x-innerWidth/2)/M.s,wy=M.y-(y-innerHeight/2)/M.s;M.s=clamp(M.s*f,.05,1.6);M.x=wx-(x-innerWidth/2)/M.s;M.y=wy+(y-innerHeight/2)/M.s;mapDirty=true};
bc.addEventListener('wheel',e=>{e.preventDefault();zoomAt(e.clientX,e.clientY,Math.exp(-clamp(e.deltaY,-120,120)*.003))},{passive:false});
const mpt=new Map();let grab=false;let mm=0,md=0;
bc.onpointerdown=e=>{bc.setPointerCapture(e.pointerId);if(!mpt.size&&hooks.grab?.(M.x+(e.clientX-innerWidth/2)/M.s,M.y-(e.clientY-innerHeight/2)/M.s,M.s)){grab=true;mm=0;mpt.set(e.pointerId,[e.clientX,e.clientY]);return}mpt.set(e.pointerId,[e.clientX,e.clientY]);if(mpt.size===1)mm=0;md=0};
bc.onpointermove=e=>{const p=mpt.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];mpt.set(e.pointerId,[e.clientX,e.clientY]);mm+=Math.hypot(dx,dy);if(grab){if(mm>5)hooks.drag(M.x+(e.clientX-innerWidth/2)/M.s,M.y-(e.clientY-innerHeight/2)/M.s);return}if(mpt.size===2){const[a,b]=[...mpt.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(md)zoomAt((a[0]+b[0])/2,(a[1]+b[1])/2,d/md);md=d;mm=99}else{M.x-=dx/M.s;M.y+=dy/M.s;mapDirty=true}};
bc.onpointerup=e=>{mpt.delete(e.pointerId);if(grab){grab=false;hooks.drop(mm<=5);return}if(mm>7)return;if(hooks.racing?.()){hooks.point(M.x+(e.clientX-innerWidth/2)/M.s,M.y-(e.clientY-innerHeight/2)/M.s,M.s);return}let x=M.x+(e.clientX-innerWidth/2)/M.s,y=M.y-(e.clientY-innerHeight/2)/M.s,n=null;for(const m of MARK)if(Math.abs((m[1]-x)*M.s-60)<78&&Math.abs((m[2]-y)*M.s)<15||Math.hypot(m[1]-x,m[2]-y)*M.s<16)n=m;if(n)[,x,y]=n;const[X0,Y0,NX,NY,T]=meta.grid;if(x<X0||y<Y0||x>X0+NX*T||y>Y0+NY*T)return;travel(x,y,n&&n[0]);hooks.free?.();begin()};
bc.onpointercancel=e=>{mpt.delete(e.pointerId);grab=false};
function travel(x,y,n){pl.place(x,y);city.clear();st.free=null;if(n)say(n);act.map(false);save()}
// ---------- loop with adaptive resolution
let last=0,slow=0,fast=0,ups=0,avg=16;const Q0=st.q;
function loop(t){
  requestAnimationFrame(loop);const ms=last?t-last:16;last=t;if(document.hidden)return;const dt=Math.min(.05,ms/1000);
  tick(dt);if(st.map){if(mapDirty||true)mapDraw();return}frame(dt);
  hudT-=dt;if(hudT<=0){hudT=.1;hud()}
  avg+=(Math.min(ms,100)-avg)*.05;const lim=st.air?20.5:24;if(avg>lim){fast=0;if((slow+=dt)>(st.air?.8:1.5)&&st.q>.6){if(st.air)st.q=Math.min(st.q,Math.sqrt(2.1e6/(innerWidth*innerHeight)));st.q=Math.max(.6,st.q*.85);slow=0;avg=17}}else{slow=Math.max(0,slow-dt*.5);if(avg<17.6&&st.q<Q0&&ups<3&&(fast+=dt)>9){st.q=Math.min(Q0,st.q*1.15);fast=0;ups++}}
}
setInterval(()=>{if(pl&&st.playing&&!st.air)save()},5000);
}
