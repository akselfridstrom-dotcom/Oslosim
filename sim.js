// The moving city. Every vehicle is a solid body with mass; traffic follows exact lane paths, keeps distance and gives way.
const TAU=Math.PI*2,clamp=(v,a,b)=>v<a?a:v>b?b:v,wrap=a=>{a%=TAU;return a>Math.PI?a-TAU:a<-Math.PI?a+TAU:a},hyp=Math.hypot;
const PAINT=[[.72,.73,.74],[.72,.73,.74],[.022,.024,.028],[.022,.024,.028],[.10,.11,.12],[.36,.38,.40],[.36,.38,.40],[.025,.05,.13],[.34,.03,.025],[.05,.10,.09],[.42,.36,.26],[.09,.16,.30],[.50,.22,.03]];
// show cars: gold, hot pink, purple, lime, turquoise
const SHOW=[[.83,.50,.07],[.90,.03,.32],[.23,.02,.62],[.30,.80,.03],[.02,.55,.62]],paintOf=v=>v<1?PAINT[v*PAINT.length|0]:SHOW[(v|0)-1];
// l length, w half width, v top speed m/s, a acceleration, m mass kg, b wheelbase
const CAR=[{l:4.5,w:.92,v:47,a:6.2,m:1500,b:2.7,n:'Sedan'},{l:4.6,w:.96,v:44,a:5.8,m:1900,b:2.8,n:'SUV'},{l:5.3,w:1,v:38,a:4.4,m:2300,b:3.3,n:'Van'},{l:4.5,w:.92,v:48,a:6.4,m:1550,b:2.7,n:'Taxi'},{l:12.1,w:1.27,v:27,a:2,m:14000,b:6,n:'City bus'},{l:7.7,w:1.25,v:15,a:1,m:12000,b:6,n:'Tram'},{l:17.7,w:1.5,v:20,a:1,m:30000,b:12,n:'Train'},{l:9.3,w:1.25,v:30,a:2.6,m:9000,b:5.4,n:'Lorry'},
  {l:1.75,w:.32,v:8.6,a:2.8,m:95,b:1.1,n:'City bike',s:[12,4]},{l:1.2,w:.28,v:5.8,a:2.6,m:100,b:.9,n:'E-scooter'}];
const light=c=>!!c&&c.ty>=8,inertia=q=>q.m*(q.l*q.l+4*q.w*q.w)/12;
// ---------- contact between two oriented boxes: normal from B to A, depth, contact point
const HIT={nx:0,ny:0,d:0,x:0,y:0};
function sat(ax,ay,aa,al,aw,bx,by,ba,bl,bw){
  const dx=ax-bx,dy=ay-by,R=al+aw+bl+bw;if(dx>R||dx<-R||dy>R||dy<-R)return null;
  const ca=Math.cos(aa),sa=Math.sin(aa),cb=Math.cos(ba),sb=Math.sin(ba);let m=1e9;
  for(let k=0;k<4;k++){const nx=k===0?ca:k===1?-sa:k===2?cb:-sb,ny=k===0?sa:k===1?ca:k===2?sb:cb,t=dx*nx+dy*ny,o=al*Math.abs(nx*ca+ny*sa)+aw*Math.abs(-nx*sa+ny*ca)+bl*Math.abs(nx*cb+ny*sb)+bw*Math.abs(-nx*sb+ny*cb)-Math.abs(t);if(o<=0)return null;if(o<m){m=o;const s=t<0?-1:1;HIT.nx=nx*s;HIT.ny=ny*s}}
  let X=0,Y=0,n=0;for(let i=0;i<4;i++){const u=i<2?1:-1,v=i%2?1:-1;
    let x=ax+ca*al*u-sa*aw*v,y=ay+sa*al*u+ca*aw*v,p=(x-bx)*cb+(y-by)*sb,q=-(x-bx)*sb+(y-by)*cb;if(Math.abs(p)<=bl+.01&&Math.abs(q)<=bw+.01){X+=x;Y+=y;n++}
    x=bx+cb*bl*u-sb*bw*v;y=by+sb*bl*u+cb*bw*v;p=(x-ax)*ca+(y-ay)*sa;q=-(x-ax)*sa+(y-ay)*ca;if(Math.abs(p)<=al+.01&&Math.abs(q)<=aw+.01){X+=x;Y+=y;n++}}
  HIT.d=m;HIT.x=n?X/n:(ax+bx)/2;HIT.y=n?Y/n:(ay+by)/2;return HIT}
const touch2=(A,B)=>{const p=CAR[A.ty],q=CAR[B.ty];return sat(A.x,A.y,A.a,p.l/2,p.w,B.x,B.y,B.a,q.l/2,q.w)};
// push apart and exchange momentum; returns the change of speed felt by A
function collide(A,B,h,fixB,e=.18,mu=.4){
  const p=CAR[A.ty],q=B?CAR[B.ty]:null,ia=1/p.m,ja=1/inertia(p),ib=fixB?0:1/q.m,jb=fixB?0:1/inertia(q),{nx,ny,d}=h,s=d/(ia+ib)*1.001;
  A.x+=nx*s*ia;A.y+=ny*s*ia;if(ib){B.x-=nx*s*ib;B.y-=ny*s*ib}
  const rx=h.x-A.x,ry=h.y-A.y,qx=B?h.x-B.x:0,qy=B?h.y-B.y:0,bo=B?B.om||0:0,vx=A.vx-A.om*ry-(B?B.vx-bo*qy:0),vy=A.vy+A.om*rx-(B?B.vy+bo*qx:0),vn=vx*nx+vy*ny;if(vn>=0)return 0;
  const c=rx*ny-ry*nx,g=qx*ny-qy*nx,j=-(1+e)*vn/(ia+ib+c*c*ja+g*g*jb);A.vx+=nx*j*ia;A.vy+=ny*j*ia;A.om+=c*j*ja;if(ib){B.vx-=nx*j*ib;B.vy-=ny*j*ib;B.om=bo-g*j*jb}
  const tx=-ny,ty=nx,vt=vx*tx+vy*ty,ct=rx*ty-ry*tx,gt=qx*ty-qy*tx,f=clamp(-vt/(ia+ib+ct*ct*ja+gt*gt*jb),-mu*j,mu*j);A.vx+=tx*f*ia;A.vy+=ty*f*ia;A.om+=ct*f*ja;if(ib){B.vx-=tx*f*ib;B.vy-=ty*f*ib;B.om-=gt*f*jb}
  return j*ia}
// ---------- the exact line a car drives: lane centre on streets, a smooth curve through junctions
class Track{
  constructor(){this.x=[];this.y=[];this.z=[];this.c=[];this.seg=[];this.i=0}
  add(x,y,z){const n=this.x.length;if(n){const d=hyp(x-this.x[n-1],y-this.y[n-1]);if(d<.05)return;this.c.push(this.c[n-1]+d)}else this.c.push(0);this.x.push(x);this.y.push(y);this.z.push(z)}
  get end(){return this.c[this.c.length-1]||0}
  at(s,o){const c=this.c,n=c.length-1;let i=this.i;if(i>n-1||c[i]>s)i=0;while(i<n-1&&c[i+1]<s)i++;this.i=i;const l=c[i+1]-c[i]||1e-6,t=(s-c[i])/l;o.x=this.x[i]+(this.x[i+1]-this.x[i])*t;o.y=this.y[i]+(this.y[i+1]-this.y[i])*t;o.z=rz(this.z[i],this.x[i],this.y[i],this.z[i+1],this.x[i+1],this.y[i+1],clamp(t,0,1));o.h=Math.atan2(this.y[i+1]-this.y[i],this.x[i+1]-this.x[i]);return o}
  // more line behind the start, straight back
  before(d){const h=Math.atan2(this.y[1]-this.y[0],this.x[1]-this.x[0]);this.x.unshift(this.x[0]-Math.cos(h)*d);this.y.unshift(this.y[0]-Math.sin(h)*d);this.z.unshift(this.z[0]);this.c=[0,...this.c.map(v=>v+d)];this.i=0;for(const g of this.seg){g.s+=d;g.t+=d;for(const x of g.x)x.s+=d}}
  trim(s){let k=0;while(k<this.c.length-2&&this.c[k+1]<s-16)k++;if(k<24)return;for(const a of[this.x,this.y,this.z,this.c])a.splice(0,k);this.i=0;while(this.seg.length>1&&this.seg[1].s<s-16)this.seg.shift()}
}
// the terrain, in metres above the sea (main.js fills it in)
const GND={h:()=>0};
// height above the ground right below, on a line that runs straight between two corners whatever the ground does
const rz=(z0,x0,y0,z1,x1,y1,t)=>z0<.05&&z1<.05?0:Math.max(0,(z0+GND.h(x0,y0))*(1-t)+(z1+GND.h(x1,y1))*t-GND.h(x0+(x1-x0)*t,y0+(y1-y0)*t));
// true difference in height between two things
const hd=(a,b)=>{const d=a.z-b.z;return d<1.6&&d>-1.6?Math.abs(d):Math.abs(d+GND.h(a.x,a.y)-GND.h(b.x,b.y))};
const P1={x:0,y:0,z:0,h:0},P2={x:0,y:0,z:0,h:0},NS=44,DS=1.5;
let UID=1;
class City{
  constructor(R,G){
    this.R=R;const[X,Y,NX,NY,TS]=G;this.X=X;this.Y=Y;this.C=50;this.W=NX*TS/50;this.H=NY*TS/50;
    this.adj=Array.from({length:R.nx.length},()=>[]);for(const e of R.E){this.adj[e.a].push(e);if(e.b!==e.a)this.adj[e.b].push(e)}
    let n=0;for(const e of R.E)n+=e.c.length-1;const sE=this.sE=new Uint32Array(n),sI=this.sI=new Uint16Array(n),cnt=new Uint32Array(this.W*this.H+1);
    const each=(e,i,f)=>{const p=e.p,k=(v,o,m)=>clamp((v-o)/50|0,0,m-1),x0=k(Math.min(p[i*3],p[i*3+3]),X,this.W),x1=k(Math.max(p[i*3],p[i*3+3]),X,this.W),y0=k(Math.min(p[i*3+1],p[i*3+4]),Y,this.H),y1=k(Math.max(p[i*3+1],p[i*3+4]),Y,this.H);for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)f(y*this.W+x)};
    n=0;for(const e of R.E)for(let i=0;i<e.c.length-1;i++){sE[n]=e.i;sI[n++]=i;each(e,i,c=>cnt[c+1]++)}
    for(let i=0;i<this.W*this.H;i++)cnt[i+1]+=cnt[i];const li=this.li=new Uint32Array(cnt[this.W*this.H]),q=cnt.slice();for(let s=0;s<n;s++)each(R.E[sE[s]],sI[s],c=>li[q[c]++]=s);this.cnt=cnt;
    this.traffic=[];this.trams=[];this.svc=[];this.peds=[];this.idle=[];this.t=0;this.pt=0;this.threats=[];this.gone=[];this.sunk=[];this.taken=[];this.agents=[];
  }
  // called once the tram and bus lines are known: no car lane runs against a tram or bus on a one-way street
  prepare(against){for(const e of this.R.E)if(e.f&1&&e.k<=6){const n=this.nl(e);let L=null;for(let i=0;i<n;i++){const o=this.lat(e,n,i);let bad=0;for(const t of[.2,.5,.8]){const q=this.lane(e,1,e.L*t,o);if(against(q.x,q.y,Math.atan2(q.dy,q.dx)))bad++}if(bad)L=L||[...Array(n).keys()];if(bad)L=L.filter(v=>v!==i)}if(L)e.ln=L}this.flow();this.signals()}
  nl(e){const[lo,hi]=this.free_(e);return Math.max(1,Math.min(e.l,Math.floor((hi-lo)/2.3)))}
  lat(e,n,i){const[lo,hi]=this.free_(e);return-(lo+(i+.5)*(hi-lo)/n)}
  // streets (per direction) that lead somewhere: traffic never turns into a dead end
  flow(){const E=this.R.E,A=this.go=new Uint8Array(E.length*2),D=new Float32Array(E.length*4);for(const e of E){if(!this.open(e))continue;A[e.i*2]=1;if(!(e.f&1))A[e.i*2+1]=1;const a=this.at(e,0),b=this.at(e,e.L);D.set([a.dx,a.dy,b.dx,b.dy],e.i*4)}
    for(let pass=0;pass<60;pass++){let ch=0;for(const e of E)for(const d of[1,-1]){const k=e.i*2+(d<0?1:0);if(!A[k])continue;const n=d>0?e.b:e.a,o=e.i*4+(d>0?2:0),ux=D[o]*d,uy=D[o+1]*d;let ok=false;for(const f of this.adj[n]){if(f===e)continue;for(const g of[1,-1]){if((g>0?f.a:f.b)!==n||!A[f.i*2+(g<0?1:0)])continue;const q=f.i*4+(g>0?0:2);if((ux*D[q]+uy*D[q+1])*g>=-.5){ok=true;break}}if(ok)break}if(!ok){A[k]=0;ch++}}if(!ch)break}}
  take(t,i){this.taken.push([t,i,t.cars[i*6]]);t.cars[i*6]=-1e6}
  clear(){this.gone=[];this.sunk=[];this.traffic=[];this.trams=[];this.peds=[];this.warm=false}
  // visit road segments within r of a point
  scan(x,y,r,f){
    const E=this.R.E,W=this.W,x0=clamp((x-r-this.X)/50|0,0,W-1),x1=clamp((x+r-this.X)/50|0,0,W-1),y0=clamp((y-r-this.Y)/50|0,0,this.H-1),y1=clamp((y+r-this.Y)/50|0,0,this.H-1);
    for(let cy=y0;cy<=y1;cy++)for(let cx=x0;cx<=x1;cx++){const c=cy*W+cx;for(let q=this.cnt[c];q<this.cnt[c+1];q++){
      const s=this.li[q],e=E[this.sE[s]],i=this.sI[s],p=e.p,ax=p[i*3],ay=p[i*3+1],dx=p[i*3+3]-ax,dy=p[i*3+4]-ay,l2=dx*dx+dy*dy||1e-6,t=clamp(((x-ax)*dx+(y-ay)*dy)/l2,0,1),d=hyp(x-ax-dx*t,y-ay-dy*t);
      if(d<=r)f(e,i,t,d,ax+dx*t,ay+dy*t,e.up?rz(p[i*3+2],ax,ay,p[i*3+5],ax+dx,ay+dy,t):0)}}
  }
  near(x,y,r,ok){let b=null;this.scan(x,y,r,(e,i,t,d,px,py,z)=>{if((!b||d<b.d)&&ok(e))b={e,i,t,d,x:px,y:py,z,s:e.c[i]+(e.c[i+1]-e.c[i])*t}});return b}
  at(e,s){const c=e.c,p=e.p;let i=1;const n=c.length-1;while(i<n&&c[i]<s)i++;const l=c[i]-c[i-1]||1e-6,t=clamp((s-c[i-1])/l,0,1),a=i*3-3,b=i*3;return{x:p[a]+(p[b]-p[a])*t,y:p[a+1]+(p[b+1]-p[a+1])*t,z:e.up===0?0:rz(p[a+2],p[a],p[a+1],p[b+2],p[b],p[b+1],t),dx:(p[b]-p[a])/l,dy:(p[b+1]-p[a+1])/l}}
  lane(e,d,s,o){const q=this.at(e,d>0?s:e.L-s);if(d<0){q.dx=-q.dx;q.dy=-q.dy}if(q.z>.05){const h=q.z+GND.h(q.x,q.y);q.x+=q.dy*o;q.y-=q.dx*o;q.z=Math.max(.06,h-GND.h(q.x,q.y));return q}q.x+=q.dy*o;q.y-=q.dx*o;return q}
  // free carriageway between kerbs or parked cars, measured to the left of the edge's direction
  free_(e){const k=parkSides(e);return[-e.w/2+(e.br?e.br+.1:k&2?2.1:.15),e.w/2-(e.bl?e.bl+.1:k&1?2.1:.15)]}
  // offset to the right of travel for a lane; two-way streets keep right
  off(e,d,ln){if(e.k>10)return 0;const[lo,hi]=this.free_(e);if(e.f&1){const n=this.nl(e);return this.lat(e,n,e.ln&&e.ln.length?e.ln[Math.min(ln,e.ln.length-1)]:Math.min(ln,n-1))*d}
    const m=(lo+hi)/2,h=(hi-lo)/2,n=Math.max(1,Math.min(e.l>>1,Math.floor(h/2.3))),y=d>0?m-(Math.min(ln,n-1)+.5)*h/n:m+(Math.min(ln,n-1)+.5)*h/n;return-y*d}
  // streets wide enough for traffic to use without squeezing past each other
  open(e,ty=0){const[lo,hi]=this.free_(e),w=hi-lo,need=CAR[ty].w*2+.35;return e.k<=6&&!(e.f&64)&&!(e.ln&&!e.ln.length)&&(e.f&1?w>=need:w>=need*2)}
  next(e,d,k0,k1,ty=0){
    const n=d>0?e.b:e.a,q=this.at(e,d>0?e.L:0),ux=q.dx*d,uy=q.dy*d,L=[];let W=0;
    for(const f of this.adj[n]){if(f===e)continue;if(f.k<k0||f.k>k1||(k0<11&&!this.open(f,ty)))continue;
      for(const g of[1,-1]){if((g>0?f.a:f.b)!==n||(g<0&&f.f&1)||(k0<11&&!this.go[f.i*2+(g<0?1:0)]))continue;const r=this.at(f,g>0?0:f.L),c=ux*r.dx*g+uy*r.dy*g;if(c<(k0>10?.55:ty===7?.1:-.5))continue;
        const w=(c>.8?4:1)*(f.k<5?2:1)*(k0>10?c**12:1);L.push([f,g,w,c]);W+=w}}
    if(!L.length&&ty===7){for(const f of this.adj[n])if(f!==e&&f.f&1&&f.a===n&&f.k>=k0&&f.k<=k1&&this.go[f.i*2]&&this.open(f)){const r=this.at(f,0),c=ux*r.dx+uy*r.dy;if(c>-.5)return[f,1,1,c]}return this.next(e,d,k0,k1,0)} // lorries take the narrow slip road rather than stop in the street
    let r=Math.random()*W;for(const o of L)if((r-=o[2])<=0)return o;return L[0]||null;
  }
  // append one street to a track: curve out of the last one, then the lane
  lay(T,e,d,ln,from){
    const R=this.R,na=d>0?e.a:e.b,nb=d>0?e.b:e.a,o=this.off(e,d,ln),cut=n=>Math.min(e.L*.45,R.deg[n]>2?R.nr[n]+.6:1.1),s0=from===undefined?cut(na):from,s1=Math.max(s0+.2,e.L-cut(nb)),S=T.end;
    const pts=[];const put=s=>{const q=this.lane(e,d,s,o);pts.push([q.x,q.y,q.z,q.dx,q.dy])};put(s0);const c=e.c,n=c.length;for(let i=1;i<n-1;i++){const s=d>0?c[i]:e.L-c[n-1-i];if(s>s0+.4&&s<s1-.4){const a=this.lane(e,d,s-.02,o),b=this.lane(e,d,s+.02,o);pts.push([(a.x+b.x)/2,(a.y+b.y)/2,a.z,a.dx,a.dy])}}put(s1);
    const m=T.x.length;if(m>1){const x0=T.x[m-1],y0=T.y[m-1],z0=T.z[m-1],[x1,y1,z1,dx,dy]=pts[0],D=hyp(x1-x0,y1-y0);if(D>.3){const l=hyp(x0-T.x[m-2],y0-T.y[m-2])||1,ux=(x0-T.x[m-2])/l,uy=(y0-T.y[m-2])/l,k=D*.39,N=Math.max(2,Math.ceil(D/1.1));for(let i=1;i<N;i++){const t=i/N,u=1-t,a=u*u*u,b=3*u*u*t,g=3*u*t*t,h=t*t*t;const X=a*x0+b*(x0+ux*k)+g*(x1-dx*k)+h*x1,Y=a*y0+b*(y0+uy*k)+g*(y1-dy*k)+h*y1;T.add(X,Y,z0<.05&&z1<.05?0:Math.max(0,(z0+GND.h(x0,y0))*u+(z1+GND.h(x1,y1))*t-GND.h(X,Y)))}}}
    const q={s:T.end,e,d,v:e.v/3.6,x:[],j:R.deg[nb]>2};for(const p of pts)T.add(p[0],p[1],p[2]);q.t=T.end;
    for(const i of e.cr){const s=d>0?e.c[i]:e.L-e.c[i],w=this.lane(e,d,s,0);q.x.push({s:q.s+Math.max(0,s-s0),x:w.x,y:w.y,r:e.w/2,g:!!this.arm(e,e.c[i])})}
    T.seg.push(q);return S}
  spawnEdge(cx,cy,r0,r1,ok){for(let q=0;q<24;q++){const a=Math.random()*TAU,r=r0+Math.random()*(r1-r0),n=this.near(cx+Math.cos(a)*r,cy+Math.sin(a)*r,45,ok);if(n)return n}return null}
  addCar(cx,cy,r0,r1,tun){
    const t=Math.random(),n=this.spawnEdge(cx,cy,r0,r1,e=>e.L>14&&!!(e.f&4)===tun&&this.open(e));if(!n||Math.random()<(n.e.k>4?.4:0))return;
    const e=n.e;if(!this.go[e.i*2]&&!this.go[e.i*2+1])return;const ty=t<.12?3:t<.2&&e.k<4&&this.open(e,7)?7:t<.32?2:t<.6?1:0,d=!this.go[e.i*2+1]?1:!this.go[e.i*2]?-1:Math.random()<.5?1:-1,ln=(Math.random()*3)|0,s=clamp(d>0?n.s:e.L-n.s,4,Math.max(4,e.L-2)),q=CAR[ty];
    const c={id:UID++,e,d,ln,ty,v:0,acc:0,c:ty===3?[.02,.022,.026]:ty===7?[.45,.46,.47]:PAINT[Math.random()*PAINT.length|0],sp:.88+Math.random()*.22,T:new Track(),s:0,x:0,y:0,z:0,a:0,vx:0,vy:0,om:0,br:0,dyn:0,ex:0,ey:0,ea:0,wait:0,sm:new Float32Array(NS*3),tf:new Uint8Array(NS),n:0,gap:1e9,gv:0,stop:1e9,tun,roll:0,pitch:0};
    const s0=Math.max(.5,s-q.l);this.lay(c.T,e,d,ln,s0);c.s=Math.min(s-s0,c.T.end-.5);this.extend(c);this.pose(c);
    if(hyp(c.x-cx,c.y-cy)<r0*.98)return;for(const b of this.bodies())if(hd(b,c)<2.5&&hyp(b.x-c.x,b.y-c.y)<(CAR[b.ty].l+q.l)/2+5)return;
    c.v=c.v0=e.v/3.6*.55;this.traffic.push(c)}
  extend(c){const T=c.T;let q=T.seg[T.seg.length-1],g=0;while(T.end-c.s<72&&!c.last&&g++<14){const n=this.next(q.e,q.d,0,6,c.ty);if(!n){c.last=true;break}this.lay(T,n[0],n[1],c.ln);q=T.seg[T.seg.length-1]}T.trim(c.s);while(T.seg.length>1&&T.seg[1].s<=c.s)T.seg.shift();q=T.seg[0];c.e=q.e;c.d=q.d;c.tun=!!(q.e.f&4)}
  // both axles stay on the line, so the body sweeps through bends as a real car does
  pose(c){const b=CAR[c.ty].b/2,f=c.T.at(c.s+b,P1),x=f.x,y=f.y,z=f.z,r=c.T.at(c.s-b,P2);c.x=(x+r.x)/2+c.ex;c.y=(y+r.y)/2+c.ey;c.z=(z+r.z)/2;c.a=Math.atan2(y-r.y,x-r.x)+c.ea;c.pz=Math.atan2(z-r.z,b*2);if(c.sh>.01){c.x+=Math.sin(c.a)*c.sh;c.y-=Math.cos(c.a)*c.sh}}
  // how far to the right a car can give way inside its own half of the street
  spare(c){const e=c.e,[lo,hi]=this.free_(e),n=e.f&1?this.nl(e):Math.max(1,Math.min(e.l>>1,Math.floor((hi-lo)/4.6)))*2;return clamp((hi-lo)/n/2-CAR[c.ty].w+.2,0,.75)}
  addTram(cx,cy,r0,r1){
    const n=this.spawnEdge(cx,cy,r0,r1,e=>e.k===12&&!(e.f&68)&&e.L>5);if(!n)return;const e=n.e,d=e.f&1?1:Math.random()<.5?1:-1;for(const o of this.trams)if(hyp(o.x-n.x,o.y-n.y)<260)return;
    this.trams.push({e,d,s:clamp(d>0?n.s:e.L-n.s,.5,e.L),k:12,ty:6,n:4,g:17.9,v:15,trail:[],x:n.x,y:n.y,z:n.z,a:0,c:[0,1,2,3].map(()=>[.02,.12,.09])})}
  // every solid thing on wheels near the camera
  bodies(){return this.B||(this.B=[])}
  gather(pl){const B=this.B=[];for(const c of this.traffic){B.push(c);c.own=c}const f=this.focus;for(const c of this.idle){c.own=c;const r=f?f.r+(c.ty<8?300:70):1e9;if(c.dyn>0||!f||Math.abs(c.x-f.x)<r&&Math.abs(c.y-f.y)<r)B.push(c)}for(const o of this.svc)for(const m of o.mods){m.own=o;m.ty=o.ty;B.push(m)}for(const o of this.trams)if(o.mods)for(const m of o.mods){m.own=o;m.ty=6;m.vx=Math.cos(m.a)*o.v;m.vy=Math.sin(m.a)*o.v;B.push(m)}if(pl.car&&!pl.ride)B.push(pl.body());return B}
  // traffic lights: where OpenStreetMap marks them, and at large crossings of divided roads
  signals(){
    const R=this.R,E=R.E,n=R.nx.length,dg=new Uint8Array(n),up=new Int32Array(n).map((_,i)=>i),f=i=>{while(up[i]!==i)i=up[i]=up[up[i]];return i};this.cl=new Int32Array(n).fill(-1);this.sig=[];this.gate=new Map();
    const use=e=>e.k<=6&&this.open(e)&&!(e.f&4);for(const e of E)if(use(e)&&e.k<=5){dg[e.a]++;dg[e.b]++}
    for(const e of E)if(use(e)&&e.L<34&&(dg[e.a]>2||R.nf[e.a]&1)&&(dg[e.b]>2||R.nf[e.b]&1))up[f(e.a)]=f(e.b);
    const G=new Map();for(let i=0;i<n;i++)if(dg[i]>2||R.nf[i]&1&&dg[i]>1){const r=f(i);let g=G.get(r);if(!g)G.set(r,g={n:[],s:false,x4:false});g.n.push(i);if(R.nf[i]&1)g.s=true;if(dg[i]>3)g.x4=true}
    for(const g of G.values()){if(!(g.s||g.x4&&g.n.length>2)||g.n.length>14)continue;const set=new Set(g.n),I=[];for(const i of g.n)for(const e of this.adj[i])if(use(e))for(const d of[1,-1]){if(d<0&&e.f&1)continue;const to=d>0?e.b:e.a,fr=d>0?e.a:e.b;if(to!==i||set.has(fr))continue;const q=this.at(e,d>0?e.L:0);I.push({e,d,h:Math.atan2(q.dy*d,q.dx*d)})}
      if(I.length<2)continue;const A=I.reduce((a,b)=>b.e.k<a.e.k||b.e.k===a.e.k&&b.e.l>a.e.l?b:a).h;let two=false;for(const v of I){const t=Math.abs(wrap((v.h-A)*2))/2;v.ph=t>Math.PI/4?1:0;if(v.ph)two=true}if(!two)continue;
      const id=this.sig.length;let x=0,y=0;for(const i of g.n){this.cl[i]=id;x+=R.nx[i]/g.n.length;y+=R.ny[i]/g.n.length}const S={x,y,o:rnd(g.n[0])*41,A,I:[]};for(const v of I){const e=v.e,s=Math.max(.5,e.L-Math.min(e.L*.45,R.nr[v.d>0?e.b:e.a]+.6)),q=this.lane(e,v.d,s,e.w/2+.7);S.I.push({x:q.x,y:q.y,z:q.z,a:v.h,ph:v.ph});this.gate.set(e.i*2+(v.d<0?1:0),[id,v.ph])}this.sig.push(S)}}
  // crossings along a tram or bus line, found when the line first shows up
  zones(l){if(l.Z)return l.Z;const R=this.R;if(!this.nodes){this.nodes=new Map();const dg=new Uint8Array(R.nx.length);for(const e of R.E)if(e.k<=5||e.k===9){dg[e.a]++;dg[e.b]++}for(let i=0;i<dg.length;i++)if(dg[i]>2){const k=Math.floor(R.nx[i]/10)*4096+Math.floor(R.ny[i]/10);let a=this.nodes.get(k);if(!a)this.nodes.set(k,a=[]);a.push(i)}}
    const Z=[],L=l.c[l.c.length-1],p={},near=new Map();for(let s=0;s<L;s+=4){const q=l.at(s),X=Math.floor(q.x/10),Y=Math.floor(q.y/10);if(q.u||q.z>2)continue;for(let i=-1;i<2;i++)for(let j=-1;j<2;j++){const w=this.nodes.get((X+i)*4096+Y+j);if(w)for(const n of w){const d=Math.hypot(R.nx[n]-q.x,R.ny[n]-q.y),o=near.get(n);if(d<7&&(!o||o.s<s-60||d<o.d)){if(o&&o.s<s-60)Z.push(o);near.set(n,{d,s,n,h:q.a})}}}}
    const A=[...Z,...near.values()].sort((a,b)=>a.s-b.s),o=[];for(const q of A){const r=Math.max(4,R.nr[q.n])+2.5,id=this.cl[q.n],k=o[o.length-1];if(k&&(q.s-r<k.b+9||id>=0&&id===k.sig)){k.b=Math.max(k.b,q.s+r);if(k.sig<0&&id>=0){k.sig=id;k.h=q.h}}else o.push({a:q.s-r,b:q.s+r,sig:id,h:q.h})}
    for(const z of o)if(z.sig>=0)z.ph=Math.abs(wrap((z.h-this.sig[z.sig].A)*2))/2>Math.PI/4?1:0;return l.Z=o}
  // trams and buses ask for green
  priority(){for(const S of this.sig){if(!S.req)continue;const[ph,at]=S.req;if(this.t-at>1){S.req=null;continue}const t=(this.t+S.o)%41,mine=ph?t>=22&&t<34:t<18,other=ph?t<18:t>=22&&t<34;if(other&&(ph?t:t-22)>8)S.o+=ph?18-t:34-t;else if(mine&&(ph?34-t:18-t)<.4&&(S.held=(S.held||0)+.1)<9)S.o-=.1;else if(!mine)S.held=0}}
  // the light that governs a street right at a signalled crossing: [signal, phase], seen from s metres along it
  arm(e,s){if(!this.cl||e.f&4||e.k>6)return null;const a=this.cl[e.a],b=this.cl[e.b],i=b>=0&&e.L-s<24&&(a<0||e.L-s<=s)?b:a>=0&&s<24?a:-1;if(i<0)return null;const q=this.at(e,s),h=Math.atan2(q.dy,q.dx);return[i,Math.abs(wrap((h-this.sig[i].A)*2))/2>Math.PI/4?1:0]}
  // 0 green, 1 amber, 2 red
  lamp(id,ph,d=0){const t=(this.t+d+this.sig[id].o)%41,u=ph?t-22:t,g=ph?12:18;return u<0?2:u<g?0:u<g+2?1:2}
  // sample the way ahead every 1.5 m
  sample(c){const D=clamp(12+c.v*3.6,18,64),n=Math.min(NS,Math.ceil(D/DS)),m=c.sm;let k=0,g=0,X0=1e9,X1=-1e9,Y0=1e9,Y1=-1e9;for(;k<n;k++){const s=c.s+k*DS;if(c.T){if(s>c.T.end)break;c.T.at(s,P1);m[k*3]=P1.x+c.ex*Math.max(0,1-k/6);m[k*3+1]=P1.y+c.ey*Math.max(0,1-k/6);m[k*3+2]=P1.h;const G=c.T.seg;while(g<G.length-1&&G[g+1].s<=s)g++;c.tf[k]=G[g].e.f&4?1:0}else{const p=c.way(s);m[k*3]=p.x;m[k*3+1]=p.y;m[k*3+2]=p.a;c.tf[k]=p.u?1:0}if(c.sh>.01){m[k*3]+=Math.sin(m[k*3+2])*c.sh;m[k*3+1]-=Math.cos(m[k*3+2])*c.sh}const x=m[k*3],y=m[k*3+1];if(x<X0)X0=x;if(x>X1)X1=x;if(y<Y0)Y0=y;if(y>Y1)Y1=y}c.n=k;c.b0=X0-2;c.b1=X1+2;c.b2=Y0-2;c.b3=Y1+2}
  rank(c){return(c.l?(c.ty===4?60:1000)+(c.wait>7||this.t<(c.push||0)?3000:0):(7-c.e.k)*8-(c.turn?5:0))+(c.box?2000:0)+(c.wait>6+c.id%5&&!c.l?300+(c.box?300:0):0)}
  plan(c,pl){
    const Q=CAR[c.ty],hf=c.l?0:Q.l/2,m=c.sm,n=c.n,D=n*DS,B=this.B;c.gap=1e9;c.gv=0;c.stop=1e9;c.lead=null;c.why='';let hold=false;
    const seen=(b,L,W,x,y,a,vx,vy,own)=>{const F=L+W,bus=(c.ty===4||own.ty===4)&&Math.cos(a-m[2])<-.85;if(x+F<c.b0||x-F>c.b1||y+F<c.b2||y-F>c.b3)return;const tn=b.tun?1:0,mt=c.ty===6; // first point of my path that this body covers
      const ca=Math.cos(a),sa=Math.sin(a),R=Q.w+.28;for(let i=Math.max(0,Math.ceil((hf-.9)/DS));i<n;i++){if(c.tf[i]!==tn&&!mt)continue;const dx=m[i*3]-x,dy=m[i*3+1]-y,u=Math.max(0,Math.abs(dx*ca+dy*sa)-L),v=Math.max(0,Math.abs(-dx*sa+dy*ca)-W);if(u*u+v*v<R*R){if(c.ty===5&&own.ty===5&&own.l&&Math.cos(a-m[i*3+2])<-.9&&v>R-.62)continue;if(c.T&&(own.l&&own.ty!==6||own.me||own.ty===7||c.ty===7)&&Math.cos(a-m[i*3+2])<-.85){const w=this.spare(c);if(w>.05){c.side=w;if(u*u+v*v>(R-w+(c.sh||0)-.02)**2)continue}}if(bus){if(c.ty===4)c.side=.6;if(own.ty===4)own.side=.6;if(u*u+v*v>(R-.62)**2)continue}
        const g=Math.max(0,i*DS-hf-.55),h=m[i*3+2],tail=dx*ca+dy*sa<1.6-L&&Math.cos(h-a)>.96,vl=tail||L<1?Math.max(0,vx*Math.cos(h)+vy*Math.sin(h)):0;if(g+vl*1.6<c.gap+c.gv*1.6){c.gap=g;c.gv=vl;c.lead=own;c.tail=tail}return}}};
    for(const b of B){if(b.own===c||hd(b,c)>2.4||(c.ty===6&&b.ty!==6))continue;const q=CAR[b.ty],r=D+q.l/2+3;if(Math.abs(b.x-c.x)>r||Math.abs(b.y-c.y)>r||(b.ty>=8&&!b.me))continue;
      seen(b,q.l/2,q.w,b.x,b.y,b.a,b.vx||0,b.vy||0,b.own);if(b.me&&hyp(b.vx,b.vy)>2)for(const t of[.5,1])seen(b,q.l/2,q.w,b.x+b.vx*t,b.y+b.vy*t,b.a+b.om*t,b.vx,b.vy,b.own)}
    if(!pl.car&&!pl.ride&&!pl.wait&&!(pl.busy>0)&&hd(pl,c)<2.2&&pl.tun===!!c.tun&&hyp(pl.x-c.x,pl.y-c.y)<D+4)for(const t of[0,.6])seen(pl,.35,.35,pl.x+pl.vx*t,pl.y+pl.vy*t,0,0,0,pl);
    const nudge=c.wait>4||c.v<1.6&&this.t<(c.slow||0);if(c.wait>4)c.slow=this.t+3;if(!c.tun)for(const p of this.peds){if(p.tun||Math.abs(p.x-c.x)>D+3||Math.abs(p.y-c.y)>D+3||hd(p,c)>2)continue;if(nudge&&(p.want||p.st===2)&&!p.on)continue; // waiting at the kerb: creep past
      seen(p,.3,.3,p.x,p.y,0,0,0,p);if(p.on&&hyp(p.vx,p.vy)>.4)seen(p,.3,.3,p.x+p.vx*.9,p.y+p.vy*.9,0,0,0,p)}
    // crossing and merging paths: whoever has right of way goes first
    c.turn=false;for(let i=3;i<Math.min(n,18);i++)if(Math.abs(wrap(m[i*3+2]-m[2]))>.6)c.turn=true;
    const mine=this.rank(c);if(c.wait>(c.l?12:18))c.dare=this.t+5;if(c.l&&c.wait>7)c.push=this.t+5;
    for(const o of this.agents){if(o===c||o.dyn>0||!o.n||(o===c.lead&&c.tail)||o.b0>c.b1||o.b1<c.b0||o.b2>c.b3||o.b3<c.b2||hd(o,c)>2.4||(c.ty===6&&o.ty!==6))continue;
      const q=CAR[o.ty],ho=o.l?0:q.l/2,w=o.sm,R0=Q.w+q.w+.3;let I=-1,J=0;
      for(let i=Math.max(0,Math.floor((hf-1)/DS));i<n&&I<0;i++){const x=m[i*3],y=m[i*3+1];if(x<o.b0||x>o.b1||y<o.b2||y>o.b3)continue;for(let j=Math.max(0,Math.floor((ho-1)/DS));j<o.n;j++){const dx=w[j*3]-x,dy=w[j*3+1]-y;if(dx>4||dx<-4||dy>4||dy<-4)continue;const k=Math.cos(w[j*3+2]-m[i*3+2]),R=k<-.85?R0-(c.ty===4||o.ty===4?.62:c.l||o.l||c.ty===7||o.ty===7?.5:.22):R0;if(dx*dx+dy*dy<R*R&&(c.tf[i]===o.tf[j]||(c.ty===6&&o.ty===6))){I=i;J=j;break}}}
      if(I<0)continue;const dm=I*DS-hf,dt_=J*DS-ho;if(dt_>o.stop+1.2&&dt_>.7&&o.v<4)continue; // it is stopping short of here
      if(o.lead===c&&o.tail&&dt_>dm)continue; // it is following me
      if(c.let===o&&this.t<c.letT){const s=Math.max(0,dm-1.3);if(s<c.stop){c.stop=s;c.by=o}hold=true;continue}if(o.let===c&&this.t<o.letT)continue;
      if(dm<.7&&dt_>=.7||c.go===o&&this.t<c.goT)continue;let lose;
      if(dt_<.7&&dm>=.7)lose=true;else{const t=this.rank(o);if(Math.abs(t-mine)>=3)lose=t>mine;else{const cr=Math.sin(o.sm[J*3+2]-m[I*3+2]);lose=Math.abs(cr)>.3?cr>0:o.id<c.id}
        if(!lose&&o.v>3&&dt_<o.v*o.v/7)lose=true; // it can no longer stop: let it through
        if(lose&&dt_/Math.max(o.v,2.5)>dm/Math.max(c.v,3)+(c.l?2.5+c.l.M.gap*c.l.M.cars/Math.max(c.v,4):4.2))lose=false;if(lose&&o.hold&&o.v<.3&&c.v<.3&&mine<3000===t<3000&&(mine>900)===(t>900)&&(o.wait>c.wait||o.wait===c.wait&&o.id>c.id))lose=false}
      if(lose){const s=Math.max(0,dm-1.3);if(s<c.stop){c.stop=s;c.by=o}hold=true}}
    c.hold=hold;
    // people at a zebra crossing
    if(c.T)for(const g of c.T.seg)for(const z of g.x){const d=z.s-c.s-hf;if(d<1.2||d>D||this.t<(c.zt||0))continue;if(this.peds.some(p=>(p.want&&!z.g&&(p.hd||0)<14||p.on&&hyp(p.vx,p.vy)>.3)&&hyp(p.x-z.x,p.y-z.y)<z.r+2.2)||(!pl.car&&!pl.ride&&hyp(pl.x-z.x,pl.y-z.y)<z.r+1.2)){c.stop=Math.min(c.stop,Math.max(0,d-2.4));c.why='zebra';if(c.wait>6)c.zt=this.t+7}}
    // never wait inside a crossing: stay at its edge until there is room on the far side
    if(c.T){const G=c.T.seg,front=c.s+hf;c.box=false;for(let i=0;i<G.length-1;i++){if(!G[i].j)continue;const a=G[i].t-.4;{const q=this.gate.get(G[i].e.i*2+(G[i].d<0?1:0));if(q&&a-front<D&&a-front>-.8){const u=this.lamp(q[0],q[1]);if(u===2||u===1&&a-front>c.v*c.v/6){c.stop=Math.min(c.stop,Math.max(0,a-front));c.why='red'}}}let k=i+1;while(k<G.length-1&&G[k].t-G[k].s<16&&G[k].j)k++;const b=G[k].s;i=k-1;if(front>a+1.2){if(c.s-hf<b)c.box=true;continue}if(a-front>D)break;
      const room=c.gap<1e8&&c.gv<2.5?front+c.gap:1e9,halt=c.stop<1e8?front+c.stop:1e9;if(this.t<(c.creep||0))break;if((room>a-1&&room<b+(c.wait>25||this.t<(c.dare||0)?1.5:Q.l+1.6))||(!(c.wait>18||this.t<(c.dare||0))&&halt>a&&halt<b+(c.why==='zebra'?Q.l:1))){const s=Math.max(0,a-front);if(s<c.stop){c.stop=s;c.why='box '+(room<1e8?'room '+(room-a).toFixed(1)+'/'+(b-a).toFixed(1):'')+(halt<1e8?'halt '+(halt-a).toFixed(1):'')}}break}}
    else if(c.l&&c.ty!==6){c.box=false;const len=c.l.M.gap*c.l.M.cars,front=c.s;for(const z of this.zones(c.l)){if(front>z.a+1.2){if(front-len<z.b)c.box=true;continue}if(z.a-front>D)break;if(c.w&&c.w.stop)break;
      if(z.sig>=0){const S=this.sig[z.sig];if(z.a-front<45)S.req=[z.ph,this.t];if(this.lamp(z.sig,z.ph)===2||this.lamp(z.sig,z.ph)===1&&z.a-front>c.v*c.v/6)c.stop=Math.min(c.stop,z.a-front+.6)}
      const room=c.gap<1e8&&c.gv<2?front+c.gap:1e9,halt=c.stop<1e8?front+c.stop:1e9;if(!(c.wait>12||this.t<(c.dare||0))&&((room>z.a-1&&room<z.b+Math.min(len,24)+1)||(halt>z.a+.7&&halt<z.b+1)))c.stop=Math.min(c.stop,Math.max(0,z.a-front));break}}
    // speed for the bends ahead
    let v0=c.T?c.T.seg[0].v*c.sp:99;if(c.T){for(let i=1;i<n-1;i++){const k=Math.abs(wrap(m[i*3+5]-m[i*3-1]))/(2*DS);if(k>.012){const v=Math.sqrt(2.7/k);v0=Math.min(v0,Math.sqrt(v*v+2*2*i*DS))}}for(const g of c.T.seg)if(g.s>c.s&&g.s-c.s<D)v0=Math.min(v0,Math.sqrt((g.v*c.sp)**2+4*(g.s-c.s)));if(c.last)c.stop=Math.min(c.stop,Math.max(0,c.T.end-c.s-hf-1))}
    c.v0=Math.max(1.6,v0)}
  // a driver who is stuck nose to nose rolls back a little, if there is room behind
  back(c,dt){c.rev-=dt;const h=c.s-CAR[c.ty].l/2-.6;c.v=0;c.acc=0;c.br=1;if(h>0&&this.room(c,.5)===null){const d=Math.min(1.5*dt,h);c.s-=d;c.went=(c.went||0)+d;c.wait=Math.min(c.wait,5)}else c.wait+=dt;
    this.pose(c);c.vx=c.vy=c.om=0;if(c.rev<=0||c.went>c.far){c.rev=0;c.went=0}}
  // what stands within d metres behind a car
  room(c,d){const s0=c.s,x=c.x,y=c.y,z=c.z,a=c.a,pz=c.pz;c.s-=d;this.pose(c);const g={x:c.x,y:c.y,z:c.z,a:c.a,ty:c.ty};c.s=s0;c.x=x;c.y=y;c.z=z;c.a=a;c.pz=pz;const ca=Math.cos(a),sa=Math.sin(a);
    for(const b of this.B){if(b.own===c||Math.abs(b.x-g.x)>16||Math.abs(b.y-g.y)>16||hd(b,g)>2.4||!!b.tun!==!!c.tun||(b.x-x)*ca+(b.y-y)*sa>1)continue;if(touch2(g,b))return b.own||b}
    for(const p of this.peds)if(Math.abs(p.x-g.x)<5&&Math.abs(p.y-g.y)<5&&(p.x-x)*ca+(p.y-y)*sa<0&&sat(g.x,g.y,g.a,CAR[c.ty].l/2+.3,CAR[c.ty].w+.2,p.x,p.y,0,.3,.3))return p;return null}
  behind(o){const m=o.mods[o.mods.length-1],ca=Math.cos(m.a),sa=Math.sin(m.a),g={x:m.x-ca*1.2,y:m.y-sa*1.2,a:m.a,ty:m.ty,z:m.z,tun:m.tun};return this.B.some(b=>b.own!==o&&Math.abs(b.x-g.x)<16&&Math.abs(b.y-g.y)<16&&hd(b,g)<2.4&&(b.x-m.x)*ca+(b.y-m.y)*sa<2&&touch2(g,b))||this.peds.some(p=>Math.abs(p.x-g.x)<9&&Math.abs(p.y-g.y)<9&&(p.x-m.x)*ca+(p.y-m.y)*sa<0&&sat(g.x,g.y,g.a,CAR[m.ty].l/2+.4,CAR[m.ty].w+.3,p.x,p.y,0,.3,.3))}
  retreat(c,far,n=0){if(c.ty===4){if(c.rev>0||c.off>3||n>0||!c.mods||this.behind(c))return false;c.rev=5;return true}if(!c.T||c.rev>0||c.dyn>0||n>5)return false;if(c.s-CAR[c.ty].l/2<far+1){c.T.before(10);c.s+=10}const b=this.room(c,1.2);if(b!==null){if(!b.T||b.v>.5||!this.retreat(b,far,n+1))return false}c.rev=far/1.5+1.5+n*1.2;c.far=far;c.went=0;return true}
  // who is a standing vehicle waiting for?
  blocker(c){if(c.wait===undefined||!c.sm||c.why==='red'||c.why==='zebra'||c.w&&c.w.stop)return null;if(c.gap<4&&c.gap<=c.stop+1)return c.lead;if(c.stop<2.5)return c.why.startsWith('box')?c.lead||c.by:c.hold?c.by:c.lead;return c.gap<4?c.lead:null}
  // once a second: find knots where everybody waits for somebody else, and let one driver solve each
  unlock(pl,cam){
    // the last way out: a car that has held up a tram or bus for long, with no other solution, is taken off the street
    for(const o of this.svc){if(!(o.wait>24)||o.w&&o.w.stop)continue;let q=this.blocker(o)||(o.hold?o.by:null)||o.lead;for(let i=0;i<6&&q&&q!==pl;i++){if(q.T&&q.v<.4&&(q.wait>8||q.dyn>0||(q.tries||0)>2)){if(!q.quit){q.quit=1;q=null}break}if(q.wait===undefined||q===o)break;q=this.blocker(q)}}
    // after a knock the driver takes a moment, then drives on
    for(const c of this.idle)if(c.on&&this.t>c.on&&!(c.dyn>0)&&c.ty<8){c.on=this.t+3;if(pl.car||hyp(pl.x-c.x,pl.y-c.y)>5)if(this.resume(c,pl))break}
    for(const c of this.agents){if(!(c.wait>7)||c.rev>0||c.dyn>0)continue;const P=[];let q=c,k=-1;while(q&&P.length<24&&(k=P.indexOf(q))<0){P.push(q);q=this.blocker(q)}
      if(c.lead&&c.lead.me&&c.gap<5&&c.wait>5&&c.T&&Math.cos(c.a-pl.a)<.2){const n=c.tries||0;if(this.retreat(c,5+Math.min(5,n*2))){c.tries=n+1;c.let=c.lead;c.letT=this.t+12;c.side=.75}continue}
      if(q&&k>=0){const R=P.slice(k);if(R.some(a=>a.rev>0||a.v>.3)||R.filter(a=>!(a.wait>5)).length>R.length/2)continue;const O=R.filter(a=>a.T||a.ty===4&&a.wait>14).sort((a,b)=>a.wait-b.wait);let ok=false;for(let i=0;i<R.length&&!ok;i++){const a=R[i],o=R[(i+1)%R.length];if(a.hold&&a.by===o&&a.gap>4&&!a.why&&!(a.go===o&&this.t<a.goT+6)){a.go=o;a.goT=this.t+9;ok=true}}if(ok)continue;
        // one that politely stays out of a crossing may be the one in the way: roll up to the next vehicle
        for(const a of R)if(a.T&&a.why.startsWith('box')&&a.gap>1.4&&!(this.t<(a.creep||0)+14)){a.creep=this.t+6;ok=true;break}if(ok)continue;
        for(const a of O){const o=R[(R.indexOf(a)+1)%R.length],far=3+Math.min(o.l?13:6,(a.tries||0)*2);if(this.retreat(a,far)){a.let=o;a.letT=this.t+9+far*2;a.tries=(a.tries||0)+1;ok=true;break}}
        if(!ok&&R.every(a=>a.wait>16)){const a=O.filter(a=>a.T).pop();if(a)a.quit=1}}
      // someone on foot stands in front of a waiting car: step aside. A dropped car drives on
      for(const a of P){const o=a.lead;if(!o||a.gap>14||!(a.wait>5))continue;if(o.st!==undefined&&o.o!==undefined){if(a.gap>3&&(a.wait<9||hyp(o.vx,o.vy)>.5))continue;const x=-Math.sin(a.sm[2]),y=Math.cos(a.sm[2]),sd=(o.x-a.sm[0])*x+(o.y-a.sm[1])*y>=0?1:-1;if(o.st===0||o.st===2){o.fx=x*sd;o.fy=y*sd;o.fv=2.6;o.st=1;o.t=a.gap>3?2:1.2;o.want=false}}
        else if(this.idle.includes(o)&&o.ty<8&&!this.resume(o,pl)&&a.wait>22&&hyp(pl.x-o.x,pl.y-o.y)>(pl.car?6:18)){const i=this.idle.indexOf(o);this.idle.splice(i,1);o.out=1;this.gone.push(o)}
        if(o.st!==undefined&&o.o!==undefined&&a.wait>26&&hyp(pl.x-o.x,pl.y-o.y)>14){const i=this.peds.indexOf(o);if(i>=0)this.peds.splice(i,1)}}}}
  // a car left standing in the carriageway joins the traffic again
  resume(c,pl){if(c.dyn>0||c.ty>=8||hyp(pl.x-c.x,pl.y-c.y)<14&&pl.last===c)return false;let B=null;const seen=new Set();
    this.scan(c.x,c.y,12,e=>{if(seen.has(e)||e.k>6||!this.open(e)||!!(e.f&4)!==!!c.tun)return;seen.add(e);const q=this.near(c.x,c.y,13,f=>f===e);if(!q||Math.abs(q.z-c.z)>2.4)return;for(const d of[1,-1]){if(d<0&&e.f&1||!this.go[e.i*2+(d<0?1:0)])continue;const s=d>0?q.s:e.L-q.s;for(let ln=0;ln<3;ln++){const p=this.lane(e,d,clamp(s,.3,e.L-.3),this.off(e,d,ln)),w=hyp(p.x-c.x,p.y-c.y)+5*Math.abs(wrap(Math.atan2(p.dy,p.dx)-c.a));if(!B||w<B.w-.05)B={w,e,d,s,ln}}}});
    if(!B||B.w>13)return false;const{e,d,s}=B,s0=Math.max(.3,s-6);
    const N={id:UID++,e,d,ln:0,ty:c.ty,v:0,acc:0,c:c.c,sp:1,T:new Track(),s:0,x:0,y:0,z:0,a:0,vx:0,vy:0,om:0,br:0,dyn:0,ex:0,ey:0,ea:0,wait:0,sm:new Float32Array(NS*3),tf:new Uint8Array(NS),n:0,gap:1e9,gv:0,stop:1e9,why:'',tun:!!c.tun,roll:0,pitch:0};
    N.ln=B.ln;this.lay(N.T,e,d,B.ln,Math.min(s0,Math.max(.3,e.L-6)));N.s=clamp(s-s0,.5,Math.max(.6,N.T.end-.5));this.extend(N);this.pose(N);
    N.ex=c.x-N.x;N.ey=c.y-N.y;N.ea=wrap(c.a-N.a);if(Math.abs(N.ea)>1.9)return false;N.x=c.x;N.y=c.y;N.a=c.a;N.z=c.z;const i=this.idle.indexOf(c);if(i>=0)this.idle.splice(i,1);N.v0=5;this.traffic.push(N);return true}
  drive(c,dt){
    if(c.rev>0)return this.back(c,dt);
    const v=c.v,A=2.3,q=(v/c.v0)**4;let a=A*(1-q);const f=(gap,vl,s0,T)=>{const s=s0+Math.max(0,v*T+v*(v-vl)/(2*Math.sqrt(A*3.2)));a=Math.min(a,A*(1-q-(s/Math.max(gap,.05))**2))};
    if(c.gap<1e8)f(c.gap+.01,c.gv,1.5,.95);if(c.stop<1e8)f(c.stop+.01,0,.5,.35);a=clamp(a,-8.5,A);c.acc+=clamp(a-c.acc,-34*dt,9*dt);
    c.v=Math.max(0,v+c.acc*dt);if(c.v<.06&&c.acc<=0)c.v=0;c.gap-=(c.v-c.gv)*dt;c.stop-=c.v*dt;if(c.gap<.12&&c.gv<c.v)c.v=c.gv;c.s+=c.v*dt;c.wait=c.v<.3?c.wait+dt:Math.max(0,c.wait-dt*3);c.br=c.acc<-.7||c.v<.2?1:0;
    this.extend(c);if(c.side||c.sh){c.sh=clamp((c.sh||0)+clamp((c.side||0)-(c.sh||0),-.35*dt,.8*dt*Math.min(1,.25+c.v)),0,.8);c.side=Math.max(0,(c.side||0)-dt*.25)}const k=Math.exp(-dt*2.2);c.ex*=k;c.ey*=k;c.ea*=k;const a0=c.a;this.pose(c);c.om=wrap(c.a-a0)/dt;c.vx=Math.cos(c.a)*c.v;c.vy=Math.sin(c.a)*c.v;this.sway(c,c.acc,c.v*c.om,dt)}
  sway(c,ax,ay,dt){const k=Math.min(1,dt*6),big=c.ty===4||c.ty===7?1.5:1;c.pitch+=(clamp(-ax*.009,-.05,.06)*big-c.pitch)*k;c.roll+=(clamp(-ay*.011,-.075,.075)*big-c.roll)*k}
  lost(c){if(c.tun||c.z>.7||!this.world.deep(c.x,c.y)||this.near(c.x,c.y,9,e=>e.k<=10&&!(e.f&4)&&this.reachOf(e,c)))return false;const v=hyp(c.vx,c.vy);this.sunk.push({ty:c.ty,c:c.c,x:c.x,y:c.y,a:c.a,vx:c.vx,vy:c.vy,om:c.om||0,roll:c.roll||0,pitch:0,t:0,d:0,nb:.6});this.world.wave(c.x,c.y,Math.min(1.4,(c.ty<8?.9:.4)+v*.04));return true}
  reachOf(e,c){const q=this.near(c.x,c.y,9,f=>f===e);return!!q&&q.d<e.w/2+e.s+.3&&Math.abs(q.z-c.z)<1.8}
  // knocked loose: tyres scrub off speed, walls and other vehicles stop it
  slide(c,dt,world){
    const ca=Math.cos(c.a),sa=Math.sin(c.a),q=CAR[c.ty];let f=c.vx*ca+c.vy*sa,l=-c.vx*sa+c.vy*ca;const g=1-.55*world.snow,sc=(v,d)=>Math.abs(v)<d?0:v-Math.sign(v)*d;f=sc(f,(q.m<200?4.5:5)*g*dt);l=sc(l,8*g*dt);c.om=sc(c.om*Math.exp(-1.2*dt),2.2*g*dt);c.vx=ca*f-sa*l;c.vy=sa*f+ca*l;c.v=Math.abs(f);
    c.x+=c.vx*dt;c.y+=c.vy*dt;c.a+=c.om*dt;this.sway(c,-Math.sign(f)*3*(f?1:0),l*3,dt);if(!c.tun&&c.z<2.4&&q.m>200)world.hitWalls(c)}
  touch(c){if(!(c.dyn>0)){c.dyn=.01;if(c.vx===undefined)c.vx=c.vy=c.om=0}c.dyn=Math.max(c.dyn,.6)}
  addPed(cx,cy,r0,r1,tiles){
    const mk=(pts,o,e,sd)=>{const c=[0];let L=0;for(let i=3;i<pts.length;i+=3){L+=hyp(pts[i]-pts[i-3],pts[i+1]-pts[i-2]);c.push(L)}if(L<8)return;const d=Math.random()<.5?1:-1,s=Math.random()*L,q=this.at({c,p:pts},s),x=q.x+q.dy*o,y=q.y-q.dx*o;if(hyp(x-cx,y-cy)<r0||this.world.mat(x,y)===200||this.world.mat(x,y)===9)return;
      this.peds.push({p:{c,p:pts,L},e,sd,d,s,o,x,y,z:q.z,a:Math.atan2(q.dy*d,q.dx*d),vx:0,vy:0,g:1.15+Math.random()*.55,ph:Math.random()*6,c:PAINT[Math.random()*PAINT.length|0].map((v,i)=>v*.8+[.05,.04,.05][i]*Math.random()),st:0,t:0,tk:Math.random()*.2,roll:0,nerve:.8+Math.random()*.5})};
    if(Math.random()<.5){const n=this.spawnEdge(cx,cy,r0,r1,e=>(e.s>0||e.k===8)&&!(e.f&4)&&e.L>12);if(n){const sd=Math.random()<.5?1:-1,e=n.e;mk(e.p,e.k===8?(Math.random()-.5)*e.w*.8:(e.w/2+e.s*.5)*sd,e,sd)}return}
    const t=tiles[Math.random()*tiles.length|0];if(!t||!t.wp.length)return;const w=t.wp[Math.random()*t.wp.length|0],x=w[0]+t.x-cx,y=w[1]+t.y-cy;if(hyp(x,y)>r1)return;const p=new Float32Array(w);for(let i=0;i<p.length;i+=3){p[i]+=t.x;p[i+1]+=t.y}mk(p,(Math.random()-.5)*1.2);
  }
  step(dt,pl,cam,tiles){
    this.t+=dt;const T=this.traffic,view=cam.r,tun=pl.tun,R0=view*1.05,R1=view+130,world=this.world=pl.world;
    this.agents=[...T,...this.svc];this.focus=cam;this.gather(pl);
    const want=cam.h>520?0:Math.min(40,9+view*.15);if(T.length<want)for(let i=0;i<(this.warm?2:70);i++){this.addCar(cam.x,cam.y,this.warm?R0:0,R1,tun);if(T.length!==this.agents.length)this.gather(pl)}
    if(this.trams.length<3&&Math.random()<(this.warm?.05:1))for(let i=0;i<(this.warm?1:8);i++)this.addTram(cam.x,cam.y,this.warm?R0:0,R1+200);
    const wp=cam.h>240||tun?0:50;if(this.peds.length<wp)for(let i=0;i<(this.warm?3:170);i++)this.addPed(cam.x,cam.y,this.warm?Math.min(R0,120):0,Math.min(R1,240),tiles);
    if(tiles.length)this.warm=true;
    // think ten times a second, act every step
    if((this.pt-=dt)<=0){this.pt=.1;this.priority();this.agents=[...T,...this.svc];for(const c of this.agents)if(!(c.dyn>0))this.sample(c);else c.n=0;for(const c of this.agents)if(!(c.dyn>0))this.plan(c,pl);this.watch(pl)}
    if((this.ut=(this.ut||0)-dt)<=0){this.ut=1;this.unlock(pl,cam)}
    for(let i=T.length;i--;){const c=T[i],far=hyp(c.x-cam.x,c.y-cam.y);if(c.quit&&far<=view+12)c.out=(c.out===undefined?1:c.out)-dt/1.4;if(c.out<=0||far>view+230||(far>view+12&&(c.wait>25||c.quit||c.dyn>0&&c.v<.1))){T.splice(i,1);continue}
      if(c.dyn>0){this.slide(c,dt,world);if(this.lost(c))T.splice(i,1);else if(hyp(c.vx,c.vy)<.12&&Math.abs(c.om)<.05&&(c.dyn-=dt)<=0)this.rejoin(c,i)}else{this.drive(c,dt);if(c.last&&c.v<.1&&c.T.end-c.s<CAR[c.ty].l){T.splice(i,1);c.dyn=0;c.T=null;this.idle.push(c)}}}
    for(let i=this.gone.length;i--;){const c=this.gone[i];c.out=(c.out===undefined?1:c.out)-dt/1.4;if(c.out<=0)this.gone.splice(i,1)}
    for(let i=this.idle.length;i--;){const c=this.idle[i];if(c.dyn>0){this.slide(c,dt,world);if(this.lost(c))this.idle.splice(i,1);else if(hyp(c.vx,c.vy)<.05&&Math.abs(c.om)<.05)c.dyn-=dt}}
    for(let i=this.sunk.length;i--;){const c=this.sunk[i],big=c.ty<8,k=Math.exp(-(big?1.9:3.2)*dt);c.t+=dt;c.vx*=k;c.vy*=k;c.om*=k;const x=c.x+c.vx*dt,y=c.y+c.vy*dt;if(world.wet(x,y)>.55){c.x=x;c.y=y}c.a+=c.om*dt;c.d=sunk(c.t,big);if(big)c.pitch+=(-.34-c.pitch)*Math.min(1,dt*1.6);if((c.nb-=dt)<=0&&c.t<3){c.nb=.6;world.wave(c.x,c.y,big?.4:.28)}if(c.t>5)this.sunk.splice(i,1)}
    this.rail(dt,cam,view);this.contacts();this.people(dt,pl,cam,view);
    for(let i=this.idle.length;i--;)if(hyp(this.idle[i].x-cam.x,this.idle[i].y-cam.y)>view+900)this.idle.splice(i,1);
  }
  // back onto the line if it still points the right way, otherwise it stays where it stopped
  rejoin(c,i){let b=1e9,s=c.s;for(let k=-8;k<16;k++){const q=c.T.at(clamp(c.s+k,1,c.T.end-1),P1),d=hyp(q.x-c.x,q.y-c.y);if(d<b){b=d;s=clamp(c.s+k,1,c.T.end-1)}}const X=c.x,Y=c.y,A=c.a;c.T.at(s,P1);if(b<2.4&&Math.abs(wrap(A-P1.h))<.4){c.s=s;c.ex=c.ey=c.ea=0;this.pose(c);c.ex=X-c.x;c.ey=Y-c.y;c.ea=wrap(A-c.a);c.x=X;c.y=Y;c.a=A;c.dyn=0;c.v=0;c.acc=0;c.wait=0}else{this.traffic.splice(i,1);c.dyn=0;c.T=null;c.on=this.t+4+Math.random()*4;this.idle.push(c)}}
  // anything still touching is resolved as a real impact, never by passing through
  contacts(){
    const G=this.gather({car:null}),still=c=>!(c.dyn>0)&&!c.T&&c.own===c,B=[...G.filter(c=>!still(c)),...G.filter(still)],M=G.length-G.filter(still).length;for(let i=0;i<M;i++){const A=B[i],q=CAR[A.ty],movA=A.dyn>0,rail=A.own!==A;for(let j=i+1;j<B.length;j++){const C=B[j],p=CAR[C.ty],R=(q.l+p.l)/2+.6,dx=A.x-C.x,dy=A.y-C.y;if(dx>R||dx<-R||dy>R||dy<-R||A.own===C.own||hd(A,C)>2.2||!!A.tun!==!!C.tun)continue;const railC=C.own!==C;if(rail&&railC)continue;if(!movA&&!(C.dyn>0)&&A.ty>=8&&C.ty>=8)continue;
      if(!movA&&!(C.dyn>0)&&!A.T&&!C.T&&!rail&&!railC)continue;if(!touch2(A,C))continue;
      const vr=hyp((A.vx||0)-(C.vx||0),(A.vy||0)-(C.vy||0));
      // two cars that merely brush while manoeuvring: the one behind stops
      if(!movA&&!(C.dyn>0)&&A.T&&C.T&&vr<2.2){const f=(C.x-A.x)*Math.cos(A.a)+(C.y-A.y)*Math.sin(A.a)>0?A:C;f.v=0;f.acc=0;f.gap=0;const o=f===A?C:A,s=f===A?1:-1,d=Math.min(HIT.d,.03);f.ex+=HIT.nx*s*d;f.ey+=HIT.ny*s*d;f.lead=o;f.tail=false;if(!(f.rev>0)&&(f.rub=(f.rub||0)+1)>40){f.rub=0;if(this.retreat(f,2.5)){f.let=o;f.letT=this.t+8}else if(!(o.rev>0)&&this.retreat(o,2.5)){o.let=f;o.letT=this.t+8}}continue}
      // two that stand against each other ease apart, nobody is knocked loose again
      if(vr<.6&&(rail||railC||hyp(A.vx||0,A.vy||0)<.3&&hyp(C.vx||0,C.vy||0)<.3)){const d=Math.min(HIT.d,.04),ea=(o,k)=>{if(o.T&&!(o.dyn>0)){o.ex+=HIT.nx*k;o.ey+=HIT.ny*k}else{o.x+=HIT.nx*k;o.y+=HIT.ny*k}};if(!rail)ea(A,railC?d:d/2);if(!railC)ea(C,rail?-d:-d/2);continue}
      if(!rail)this.touch(A);if(!railC)this.touch(C);if(A.om===undefined)A.om=0;if(C.om===undefined)C.om=0;
      if(rail){const h={nx:-HIT.nx,ny:-HIT.ny,d:HIT.d,x:HIT.x,y:HIT.y};collide(C,A,h,true)}else collide(A,C,HIT,railC)}}}
  rail(dt,cam,view){for(let i=this.trams.length;i--;){
      const c=this.trams[i];if(hyp(c.x-cam.x,c.y-cam.y)>view+520){this.trams.splice(i,1);continue}
      const nx=c.nx===undefined?(c.nx=this.next(c.e,c.d,12,12)):c.nx;c.s+=c.v*dt;if(c.s>c.e.L){if(!nx){this.trams.splice(i,1);continue}c.s-=c.e.L;c.e=nx[0];c.d=nx[1];c.nx=undefined}
      const p=this.lane(c.e,c.d,c.s,0);c.a=Math.atan2(p.dy,p.dx);c.x=p.x;c.y=p.y;c.z=p.z;c.tun=!!(c.e.f&4);
      if(!c.trail.length){let e=c.e,d=c.d,s=c.s;for(let q=0;q<=c.n*c.g+2;q++){s-=1;while(s<0){const b=this.next(e,-d,12,12);if(!b)break;e=b[0];d=-b[1];s+=e.L}const w=this.lane(e,d,Math.max(0,s),0);c.trail.push([w.x,w.y,w.z,!!(e.f&4)])}}
      const h=c.trail[0];if(hyp(p.x-h[0],p.y-h[1])>=1){c.trail.unshift([p.x,p.y,p.z,c.tun]);c.trail.length=Math.min(c.trail.length,c.n*c.g+6|0)}
      const lead=hyp(p.x-c.trail[0][0],p.y-c.trail[0][1]),g=k=>{const u=Math.max(0,k-lead),a=Math.min(c.trail.length-2,u|0);if(a<0)return[p.x,p.y,p.z,c.tun];const A=k<lead?[p.x,p.y,p.z,c.tun]:c.trail[a],B=c.trail[k<lead?0:a+1],t=clamp(k<lead?k/lead:u-a,0,1);return[A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t,A[2]+(B[2]-A[2])*t,A[3]]};
      c.mods=[];for(let m=0;m<c.n;m++){const a=g(m*c.g+.6),b=g((m+1)*c.g-.6);c.mods.push({x:(a[0]+b[0])/2,y:(a[1]+b[1])/2,z:(a[2]+b[2])/2,a:Math.atan2(a[1]-b[1],a[0]-b[0]),tun:a[3]||b[3]})}}}
  // ---------- people
  // where every moving vehicle will be during the next seconds
  watch(pl){const V=this.threats=[],T=[.35,.7,1.1,1.6,2.2,3],add=(o,v,w,l,fut,me)=>V.push({x:o.x,y:o.y,z:o.z,a:o.a,v,w,l,fut,me,tun:!!o.tun});
    for(const c of this.agents){if(c.v<.8)continue;const q=CAR[c.ty];if(c.dyn>0)add(c,hyp(c.vx,c.vy),q.w,q.l/2,T.map(t=>[c.x+c.vx*t*.7,c.y+c.vy*t*.7,t]));else add(c,c.v,q.w,q.l/2,T.map(t=>{const i=Math.min(c.n-1,Math.round((c.v*t+(c.l?0:q.l/2))/DS));return i<0?[c.x,c.y,t]:[c.sm[i*3],c.sm[i*3+1],t]}))}
    if(pl.car&&!pl.ride){const b=pl,q=CAR[pl.car.ty],v=hyp(b.vx,b.vy);if(v>1.2)add({x:b.x,y:b.y,z:b.z,a:b.a,tun:b.tun},v,q.w,q.l/2,T.map(t=>{const h=Math.atan2(b.vy,b.vx)+clamp(b.om||0,-1.2,1.2)*t*.5;return[b.x+Math.cos(h)*v*t,b.y+Math.sin(h)*v*t,t]}),true)}}
  roadAt(x,y,z){let r=false;this.scan(x,y,9,(e,i,t,d,px,py,pz)=>{if(!r&&e.k<=7&&e.k!==8&&!(e.f&4)&&d<e.w/2-.15&&Math.abs(pz-z)<1.5)r=true;if(!r&&e.k===11&&d<1.7&&!(e.f&4))r=true});return r}
  people(dt,pl,cam,view){
    const V=this.threats,W=this.world,mv=[],idl=[];for(const b of this.B)(b.own===b&&!b.T&&!(b.dyn>0)&&!b.me?idl:mv).push(b);
    for(let i=this.peds.length;i--;){
      const c=this.peds[i];if(hyp(c.x-cam.x,c.y-cam.y)>Math.max(150,Math.min(view+90,300))||cam.h>300){this.peds.splice(i,1);continue}
      c.t-=dt;if(c.st===3){ // dived out of the way: roll, lie still, get up
        const k=Math.exp(-3.2*dt);c.vx*=k;c.vy*=k;c.roll+=((c.t>.7?1.45:0)-c.roll)*Math.min(1,dt*(c.t>.7?14:5));if(c.t<=0){c.st=2;c.t=1.4;c.roll=0}}
      else if((c.tk-=dt)<=0){c.tk=.1; // look around
        let dg=null,best=9;for(const v of V){if(hd(v,c)>2||v.tun||Math.abs(v.x-c.x)>55||Math.abs(v.y-c.y)>55)continue;const fast=v.v>9,mg=v.w+.55+(v.me?.5:0)+(fast?.45:0)+Math.min(.8,v.v*.03);let px=v.x,py=v.y,pt=0;
          for(const[x,y,t]of v.fut){const dx=x-px,dy=y-py,l=dx*dx+dy*dy||1e-6,u=clamp(((c.x-px)*dx+(c.y-py)*dy)/l,0,1),d=hyp(c.x-px-dx*u,c.y-py-dy*u),tt=pt+(t-pt)*u;if(d<mg*c.nerve+.15&&tt<best){best=tt;const L=Math.sqrt(l),sd=(-dy*(c.x-px)+dx*(c.y-py))/L;dg={nx:-dy/L,ny:dx/L,sd,t:tt,v,d,mg}}px=x;py=y;pt=t}}
        if(dg&&(dg.t<2.4||c.on)){let s=Math.abs(dg.sd)<.25?(c.vx*dg.nx+c.vy*dg.ny>=0?1:-1):Math.sign(dg.sd);const ok=k=>{const m=W.mat(c.x+dg.nx*k*2.6,c.y+dg.ny*k*2.6);return m!==200&&m!==9};if(!ok(s)&&ok(-s)&&dg.d<.8)s=-s;const run=dg.t<1?6.4:dg.v.v>9?5.4:3.6;c.fx=dg.nx*s-Math.cos(dg.v.a)*0;c.fy=dg.ny*s;c.fv=run;c.st=1;c.t=.5;
          if(dg.t<.42&&dg.d<dg.mg-.25&&dg.v.v>4){c.st=3;c.t=1.9;c.vx=c.fx*6.8;c.vy=c.fy*6.8;c.a=Math.atan2(c.fy,c.fx)}}
        else if(c.st===1&&c.t<=0){c.st=2;c.t=.8+Math.random()} // safe again: stop and look
        c.on=this.roadAt(c.x,c.y,c.z);c.nb=idl.filter(b=>Math.abs(b.x-c.x)<9&&Math.abs(b.y-c.y)<9)}
      const nb=c.nb&&c.nb.length?mv.concat(c.nb):mv;
      if(c.st===3){}
      else if(c.st===1){const k=Math.min(1,dt*11);c.vx+=(c.fx*c.fv-c.vx)*k;c.vy+=(c.fy*c.fv-c.vy)*k}
      else{
        if(c.st===2&&c.t<=0)c.st=0;let gx=0,gy=0;
        if(c.st===0){const q0=this.at(c.p,clamp(c.s,0,c.p.L)),tx=q0.x+q0.dy*c.o,ty=q0.y-q0.dx*c.o;let dx=tx-c.x,dy=ty-c.y,l=hyp(dx,dy);if(l<1.1){c.jam=0;c.s+=c.d*Math.max(.3,1.3-l);if(c.s<0||c.s>c.p.L)this.turn(c)}else if(l>14)c.s=this.reach(c);if(!c.want&&(c.jam=(c.jam||0)+dt)>3.5){c.jam=0;c.d*=-1;c.s=clamp(c.s+c.d*4,0,c.p.L)}gx=dx/(l||1)*c.g;gy=dy/(l||1)*c.g;
          // before stepping into the road: is anything coming?
          c.want=false;if(!c.on&&l>.05){const ux=dx/l,uy=dy/l;if(this.roadAt(c.x+ux*1.1,c.y+uy*1.1,c.z)){let go=true;
            // at a signalled crossing people wait for the traffic to get red
            if(!c.want){const n=this.near(c.x+ux*2.5,c.y+uy*2.5,9,e=>e.k<=6&&!(e.f&4));c.sg=n?this.arm(n.e,n.s):null}if(c.sg&&(c.hd||0)<50&&(this.lamp(c.sg[0],c.sg[1])<2||this.lamp(c.sg[0],c.sg[1],5)<2))go=false;
            if(go)for(const v of V){if(v.tun||hd(v,c)>2)continue;for(const[x,y,t]of v.fut){const a=(x-c.x)*ux+(y-c.y)*uy,b=Math.abs(-(x-c.x)*uy+(y-c.y)*ux);if(a>-1.5&&a<11&&b<v.w+1.6+(v.l>5?2:0)&&t<a/c.g+((c.hd||0)>9?.9:2.4)){go=false;break}}if(!go)break}if(go&&(c.hd||0)<5)for(const a of this.agents)if(a.wait>7&&!a.l&&Math.abs(a.x-c.x)<13&&Math.abs(a.y-c.y)<13){go=false;break} // let the queue through
            if(!go){gx=gy=0;c.want=true;c.hd=(c.hd||0)+dt}else c.hd=0}}
          else if(c.on){gx*=1.35;gy*=1.35}
          // walk around parked cars and other people
          for(const b of nb){if(Math.abs(b.x-c.x)>14||Math.abs(b.y-c.y)>14||hd(b,c)>2)continue;const q=CAR[b.ty],h=sat(c.x+gx*.5,c.y+gy*.5,0,.45,.45,b.x,b.y,b.a,q.l/2,q.w);if(h){const s=gx*-h.ny+gy*h.nx>=0?1:-1,sp=hyp(b.vx||0,b.vy||0);if(sp>.6){gx=h.nx*1.2;gy=h.ny*1.2}else{gx=(-h.ny*s*.9+h.nx*.45)*c.g;gy=(h.nx*s*.9+h.ny*.45)*c.g}}}}
        const k=Math.min(1,dt*6);c.vx+=(gx-c.vx)*k;c.vy+=(gy-c.vy)*k}
      c.x+=c.vx*dt;c.y+=c.vy*dt;W.walls(c.x,c.y,.3,(nx,ny,d)=>{c.x+=nx*d;c.y+=ny*d});if(W.mat(c.x,c.y)===9&&!c.br&&c.z<.3&&!this.near(c.x,c.y,7,e=>e.k<9)){c.x-=c.vx*dt*1.5;c.y-=c.vy*dt*1.5;c.vx*=-.3;c.vy*=-.3}
      for(const b of nb){const q=CAR[b.ty],r=q.l/2+.6;if(Math.abs(b.x-c.x)>r||Math.abs(b.y-c.y)>r||hd(b,c)>2)continue;const h=sat(c.x,c.y,0,.26,.26,b.x,b.y,b.a,q.l/2,q.w);if(h){c.x+=h.nx*h.d;c.y+=h.ny*h.d;const sp=hyp(b.vx||0,b.vy||0);if(sp>3&&c.st!==3){c.st=3;c.t=1.9;c.vx=h.nx*5+(b.vx||0)*.3;c.vy=h.ny*5+(b.vy||0)*.3}}}
      const sp=hyp(c.vx,c.vy);if(sp>.15&&c.st!==3)c.a+=wrap(Math.atan2(c.vy,c.vx)-c.a)*Math.min(1,dt*10);if(c.st!==3)c.ph+=sp*dt*(sp>3?2.6:4.2);const q=this.at(c.p,clamp(c.s,0,c.p.L));c.z+=((hyp(q.x-c.x,q.y-c.y)<4?q.z:0)-c.z)*Math.min(1,dt*8)}
    for(let i=0;i<this.peds.length;i++)for(let j=i+1;j<this.peds.length;j++){const a=this.peds[i],b=this.peds[j],dx=a.x-b.x,dy=a.y-b.y,d=dx*dx+dy*dy;if(d<.36&&d>1e-6){const l=Math.sqrt(d),k=(.6-l)/2/l;a.x+=dx*k;a.y+=dy*k;b.x-=dx*k;b.y-=dy*k}}}
  // at the end of a pavement: carry on along a neighbouring street, or walk back
  turn(c){if(c.e){const n=c.d>0?c.e.b:c.e.a,L=this.adj[n].filter(f=>f!==c.e&&(f.s>0||f.k===8)&&!(f.f&4)&&f.L>5);if(L.length&&Math.random()<.85){const f=L[Math.random()*L.length|0],d=f.a===n?1:-1;c.sd=(c.d===d?1:-1)*c.sd;c.e=f;c.p={c:f.c,p:f.p,L:f.L};c.d=d;c.s=d>0?0:f.L;c.o=f.k===8?(Math.random()-.5)*f.w*.8:(f.w/2+f.s*.5)*c.sd;return}}c.d*=-1;c.s=clamp(c.s,0,c.p.L)}
  reach(c){let b=1e9,s=c.s;for(let k=0;k<=c.p.L;k+=2){const q=this.at(c.p,k),d=hyp(q.x-c.x,q.y-c.y);if(d<b){b=d;s=k}}return s}
}
// ---------- the player: on foot, on two wheels or at the wheel
const FOOT={k:8,f:0,w:3,s:0,n:0,v:15,a:-1,b:-2,p:[]};
// how far below the surface after t seconds: a splash, a moment afloat, then down
const sunk=(t,big)=>big?.5*(1-Math.exp(-t*5))+.05*Math.sin(t*7)*Math.exp(-t)+Math.max(0,t-.75)**1.4*1.1:.85*(1-Math.exp(-t*8))+.14*Math.sin(t*6)*Math.exp(-t*.8)+Math.max(0,t-1.1)**1.4*.95;
class Player{
  constructor(city,world){this.city=city;this.world=world;this.x=this.y=this.z=0;this.a=0;this.vx=this.vy=this.om=0;this.car=null;this.tun=false;this.ph=0;this.steer=0;this.road=null;this.skids=[];this.wait=this.ride=null;this.busy=0;this.puff=1;this.boost=0;this.roll=this.pitch=0;this.hurt=null;this.down=0;this.shake=0}
  body(){const b=this._b||(this._b={me:true});b.x=this.x;b.y=this.y;b.z=this.z;b.a=this.a;b.vx=this.vx;b.vy=this.vy;b.om=this.om;b.ty=this.car.ty;b.tun=this.tun;b.own=b;return b}
  place(x,y){const ok=e=>e.k<=7&&!(e.f&4),n=this.city.near(x,y,60,e=>e.k<=6&&ok(e)&&e.L>15)||this.city.near(x,y,1500,ok)||this.city.near(x,y,9000,ok);this.reset();this.fresh={x,y,t:0};if(n){const q=this.city.lane(n.e,1,clamp(n.s,4,Math.max(4,n.e.L-4)),n.e.w/2+Math.max(.6,n.e.s*.5));this.x=q.x;this.y=q.y;this.z=q.z;this.a=Math.atan2(q.dy,q.dx);this.road=n.e}else{this.x=x;this.y=y;this.z=0}}
  // a good place to start: open sky, dry ground, no wall close by, and at least 30 m to walk without going under a roof
  airy(x,y,walk=true){
    const W=this.world,m=W.mat(x,y);if(W.roof(x,y)||m===200||m===9||m===203)return false;let h=false;W.walls(x,y,.7,()=>h=true);if(h)return false;if(!walk)return true;
    const q=.7,N=48,S=2*N+1,seen=new Uint8Array(S*S),Q=[N*S+N];seen[Q[0]]=1;
    for(let k=0;k<Q.length;k++){const c=Q[k],i=c%S-N,j=(c/S|0)-N;if(i*i+j*j>43*43)return true;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const n=c+a+b*S;if(seen[n])continue;seen[n]=1;const X=x+(i+a)*q,Y=y+(j+b)*q;if(W.roof(X,Y)||W.deep(X,Y))continue;let hit=false;W.walls(X,Y,.36,()=>hit=true);if(!hit)Q.push(n)}}
    return false}
  // once the streets around are loaded: if the chosen spot is under a roof or walled in, take the nearest open one instead
  settle(dt){
    const W=this.world,f=this.fresh,C=this.city,near=(x,y,r)=>W.ready(x-r,y-r)&&W.ready(x+r,y-r)&&W.ready(x-r,y+r)&&W.ready(x+r,y+r);if(!near(this.x,this.y,40)&&(f.t+=dt)<8)return;
    this.fresh=null;if(this.z>.6||this.airy(this.x,this.y))return;
    for(const R of[160,500]){const L=[],seen=new Set();C.scan(this.x,this.y,R,e=>{if(seen.has(e)||e.f&4||e.k>8)return;seen.add(e);for(let s=2;s<e.L;s+=6)for(const o of[1,-1]){const q=C.lane(e,1,s,o*(e.w/2+Math.max(.6,e.s*.5)));if(q.z<.4)L.push([hyp(q.x-f.x,q.y-f.y)*.5+hyp(q.x-this.x,q.y-this.y),q])}});
      L.sort((a,b)=>a[0]-b[0]);for(const m of[7,0]){let n=0;for(const[,q]of L){if(!near(q.x,q.y,35)||!this.airy(q.x,q.y,false)||m&&[0,1,2,3,4,5,6,7].some(i=>W.roof(q.x+Math.cos(i*.785)*m,q.y+Math.sin(i*.785)*m)))continue;if(this.airy(q.x,q.y)){this.x=q.x;this.y=q.y;this.z=q.z;this.a=Math.atan2(q.dy,q.dx);this.vx=this.vy=0;this.jump=true;return}if(++n>40)break}}}}
  reset(){this.tun=false;this.vx=this.vy=this.om=0;this.wait=this.ride=null;this.busy=0;this.hurt=this.wet=null;this.down=0;this.roll=this.pitch=0;this.car=null;this.on=null;this.steer=0;this.slipT=0;this.fresh=null}
  // an injury: thrown off, sliding, and the race decides what happens next
  injure(why,kmh){if(this.hurt)return;this.hurt={why,kmh:Math.round(kmh)};this.down=.001;this.shake=1;if(this.car&&light(this.car)){this.city.idle.push({...this.car,x:this.x,y:this.y,z:this.z,a:this.a,vx:this.vx*.7,vy:this.vy*.7,om:3*(Math.random()-.5),v:0,dyn:1,roll:1.2,lie:true,pitch:0});this.car=null}}
  // out over deep water, with at least half of the wheels, or the feet, past the edge
  overboard(){
    const W=this.world;if(!W.deep(this.x,this.y))return false;const q=this.car&&!light(this.car)?CAR[this.car.ty]:null,l=q?q.l*.36:.6,w=q?q.w*.8:.6,c=Math.cos(this.a),s=Math.sin(this.a);
    let n=0;for(const[a,b]of[[l,0],[-l,0],[0,w],[0,-w]])if(W.wet(this.x+c*a-s*b,this.y+s*a+c*b)>.5)n++;return n>1}
  // no way back from deep water: the controls are gone, the water brakes hard, and then it closes over the roof
  sink(){
    const c=this.car,v=hyp(this.vx,this.vy);this.wet={t:0,d:0,n:.5};this.boost=0;this.steer=0;
    if(!this.hurt)this.hurt={why:!c?'You fell into deep water and sank':light(c)?'You rode the '+CAR[c.ty].n.toLowerCase()+' into deep water and sank':'You drove into deep water, and the '+CAR[c.ty].n.toLowerCase()+' sank',kmh:0,wet:true};
    this.down=Math.max(this.down,.001);this.shake=Math.max(this.shake,Math.min(1,.25+v/16));this.world.wave(this.x,this.y,Math.min(1.5,(c&&!light(c)?.9:.5)+v*.04))}
  under(dt){
    const w=this.wet,W=this.world,big=this.car&&!light(this.car),k=Math.exp(-(big?1.9:3.2)*dt),t=w.t+=dt;this.down+=dt;this.vx*=k;this.vy*=k;this.om*=k;this.a+=this.om*dt;this.z=Math.max(0,this.z-9*dt);
    const x=this.x+this.vx*dt,y=this.y+this.vy*dt;if(W.wet(x,y)>.55){this.x=x;this.y=y}else this.vx=this.vy=0;
    w.d=sunk(t,big);const e=Math.min(1,dt*1.6);this.pitch+=((big?-.34:0)-this.pitch)*e;this.roll+=((big?.10:0)-this.roll)*e;if(!big&&t<2.6)this.ph+=dt*9;
    if((w.n-=dt)<=0&&t<3.4){w.n=.5;W.wave(this.x+(Math.random()-.5),this.y+(Math.random()-.5),big?.42:.32)}}
  support(){
    let b=null,o=null,H=null;const pz=this.z,tun=this.tun,g0=GND.h(this.x,this.y),rel=(x,y,z)=>z>.05?Math.max(0,z+GND.h(x,y)-g0):z;
    this.city.scan(this.x,this.y,16,(e,i,t,d,x,y,z)=>{z=rel(x,y,z);
      if(e.k>10||(e.f&4?!0:!1)!==tun){if(e.f&4&&!tun&&e.k<8&&d<e.w/2+.5&&(!H||d<H.d))H={e,d,x,y,z};if(tun&&!(e.f&4)&&e.k<8&&d<e.w/2+1&&(!H||d<H.d))H={e,d,x,y,z};return}
      const h=e.w/2+e.s,k=d-h;if(Math.abs(z-pz)<1.8&&k<=.3){const sc=d/h+Math.abs(z-pz)*.6;if(!b||sc<b.sc)b={e,d,x,y,z,h,sc}}
      if(Math.abs(z-pz)<2.2&&(!o||k<o.k))o={e,d,x,y,z,h,k}});
    // footbridges carry anyone who is not in a motor vehicle
    if(!tun&&(!this.car||light(this.car)))for(const D of this.world.decks(this.x,this.y)){const p=D.p;for(let i=3;i<p.length;i+=3){const ax=p[i-3],ay=p[i-2],dx=p[i]-ax,dy=p[i+1]-ay,l=dx*dx+dy*dy||1e-6,t=clamp(((this.x-ax)*dx+(this.y-ay)*dy)/l,0,1),x=ax+dx*t,y=ay+dy*t,z=rel(x,y,rz(p[i-1],ax,ay,p[i+2],p[i],p[i+1],t)),d=hyp(this.x-x,this.y-y),h=D.w+.35;if(Math.abs(z-pz)>1.6)continue;const k=d-h,q={e:FOOT,d,x,y,z,h,k,sc:d/h+Math.abs(z-pz)*.6-(pz>.4?.5:0)};if(k<=.2&&(!b||q.sc<b.sc))b=q;if(z>.4&&(!o||k<o.k))o=q}}
    return{b,o,H}}
  step(dt,inp){
    this.shake*=Math.exp(-4*dt);
    if(this.wet)return this.under(dt);
    if(this.down>0){this.down+=dt;const f=hyp(this.vx,this.vy),k=f>0?Math.max(0,f-6.5*dt)/f:0;this.vx*=k;this.vy*=k;this.x+=this.vx*dt;this.y+=this.vy*dt;this.a+=this.om*dt;this.om*=Math.exp(-3*dt);if(this.car){this.vehicles(CAR[this.car.ty],true);if(!this.tun&&this.z<2.4)this.hitWalls()}else{this.roll+=(1.5-this.roll)*Math.min(1,dt*9);if(!this.tun&&this.z<2.4)this.world.walls(this.x,this.y,.36,(nx,ny,d)=>{this.x+=nx*d;this.y+=ny*d})}if(!this.tun&&this.z<.7&&this.world.mat(this.x,this.y)===9&&!this.support().b&&this.overboard())this.sink();return}
    const g0=GND.h(this.x,this.y),n=this.car&&!light(this.car)?4:2;for(let i=0;i<n&&!this.down;i++)this.car?light(this.car)?this.cycle(dt/n,inp):this.drive(dt/n,inp):this.walk(dt/n,inp);
    if(!this.tun)this.z=Math.max(0,this.z+clamp(g0-GND.h(this.x,this.y),-3,3));
    const{b,o,H}=this.support(),share=(p,q)=>p&&q&&(p.a===q.a||p.a===q.b||p.b===q.a||p.b===q.b);
    if(b){this.road=b.e;this.z+=(b.z-this.z)*Math.min(1,dt*14);this.on=b}
    else if(this.car&&!light(this.car)&&H&&share(H.e,this.road)){this.tun=!this.tun;this.road=H.e;this.on=null;this.z=this.tun?0:H.z}
    else if(o&&(this.tun||this.z>(this.car&&!light(this.car)?1.4:2.8))){const l=o.d||1,k=(o.d-o.h)/l,nx=(this.x-o.x)/l,ny=(this.y-o.y)/l;this.x-=(this.x-o.x)*k;this.y-=(this.y-o.y)*k;const v=this.vx*nx+this.vy*ny;if(v>0)this.knock(-nx,-ny,v,this.tun?'the tunnel wall':'the railing')}
    else{this.z=Math.max(0,this.z-dt*9);this.on=null}
    if(!this.tun&&this.z<1.2&&!this.down){const m=this.world.mat(this.x,this.y);if(m===9&&!b){if(this.z<.7&&this.overboard())this.sink();else if(hyp(this.vx,this.vy)>1&&(this.wk=(this.wk||0)-dt)<=0){this.wk=.28;this.world.wave(this.x,this.y,.26)}}else if(m===206&&light(this.car)&&!b&&hyp(this.vx,this.vy)>4.6)this.injure('You fell on the stairs',hyp(this.vx,this.vy)*3.6)}
  }
  // impact against something that does not move
  knock(nx,ny,v,what){const lt=!this.car||light(this.car);if(v>(lt?4.4:10.5)&&this.car){this.injure('You hit '+what,v*3.6)}this.vx+=nx*v*1.12;this.vy+=ny*v*1.12;this.shake=Math.max(this.shake,Math.min(1,v/12))}
  hitWalls(){const q=CAR[this.car.ty],b={x:this.x,y:this.y,a:this.a,vx:this.vx,vy:this.vy,om:this.om,ty:this.car.ty,z:this.z},j=this.world.hitWalls(b);if(j){this.x=b.x;this.y=b.y;this.vx=b.vx;this.vy=b.vy;this.om=b.om;this.shake=Math.max(this.shake,Math.min(1,j/14));if(j>9.5)this.injure('You crashed into a wall',j*3.6/1.18)}}
  surface(){const m=this.tun||this.on?201:this.world.mat(this.x,this.y),lt=light(this.car);this.free=!lt&&!this.tun&&(m===205||m===206||m===3||(this.on&&this.on.e.k===8));return{m,soft:m<200&&m!==3&&m!==4&&m!==16&&m!==22&&m!==20&&m!==21||(!lt&&(m===205||m===206))}}
  // cars: engine, brakes and four tyres with limited grip
  drive(dt,inp){
    const q=CAR[this.car.ty],ca=Math.cos(this.a),sa=Math.sin(this.a),{soft,m}=this.surface(),sn=this.world.snow,mu=(soft?.62:1.02)*(1-.52*sn),g=9.81,I=inertia(q),L=q.b,lf=L*.5,lr=L*.5;
    let vf=this.vx*ca+this.vy*sa,vl=-this.vx*sa+this.vy*ca;const gas=inp.up-inp.down,V=Math.abs(vf),ped=this.free&&!soft;
    const lim=Math.min(.60,L*mu*g*1.12/(V*V+.1)+.035),want=(inp.left-inp.right)*lim;this.steer+=clamp(want-this.steer,-(want*this.steer<0?5:3)*dt,(want*this.steer<0?5:3)*dt);
    let F=0;if(gas>0)F=vf<-.3?mu*g*.85:q.a*gas*Math.max(0,1-vf/q.v)*(soft?.6:1);else if(gas<0)F=vf>.4?-mu*g*.92:-q.a*.55*Math.max(0,1+vf/8);if(Math.abs(F)>mu*g*.95)F=Math.sign(F)*mu*g*.95;
    {const sl=this.world.slope(this.x,this.y,this.a);if(gas||V>.45)F-=9.81*sl*Math.min(1,V*2+Math.abs(gas))}
    F-=vf*(m===9?2.4:soft?.85:ped?1.1:.045)+vf*V*.0006+(gas?0:Math.sign(vf)*Math.min(.9,V/dt));this.car.br=(gas<0&&vf>.5)||inp.brake?1:0;
    const hb=inp.brake,den=Math.max(V,1.2),s=vf>=0?1:-1,af=Math.atan2(vl+lf*this.om,den)-this.steer*s,ar=Math.atan2(vl-lr*this.om,den),used=Math.min(.9,Math.abs(F)/(mu*g)),lat=Math.sqrt(1-used*used*.75),half=q.m*g/2,ty=(a,k,B)=>-k*half*Math.sin(1.45*Math.atan(B*a));
    let Ff=ty(af,mu*lat,8.5),Fr=ty(ar,mu*lat*(hb?.42:1.09),9.5);if(hb)F-=Math.sign(vf)*Math.min(mu*g*.42,V/dt);
    let om=this.om+(lf*Ff*Math.cos(this.steer)-lr*Fr)/I*dt,l2=vl+((Ff*Math.cos(this.steer)+Fr)/q.m-vf*this.om)*dt,f2=vf+(F-Ff*Math.sin(this.steer)/q.m+vl*this.om)*dt;
    // at walking pace the wheels simply roll where they point
    const k=clamp((V-1.2)/2.6,0,1),ko=vf*Math.tan(this.steer)/L;om=om*k+ko*(1-k);l2=l2*k+(ko*0)*(1-k);om*=1-.25*dt;
    if(!gas&&Math.abs(f2)<.08)f2=0;this.om=om;this.a+=om*dt;const c2=Math.cos(this.a),s2=Math.sin(this.a);this.vx=c2*f2-s2*l2;this.vy=s2*f2+c2*l2;this.x+=this.vx*dt;this.y+=this.vy*dt;
    this.slip=Math.abs(l2);const slide=Math.abs(ar)>.16&&V>5||(hb&&V>5)||(gas<0&&vf>9);if(slide&&!soft&&!this.tun&&this.z<.4){if((this.mk=(this.mk||0)+1)%3===0)this.mark(q,c2,s2)}else this.last=null;
    const w=Math.min(1,dt*7);this.pitch+=(clamp(-F*.0085,-.05,.07)-this.pitch)*w;this.roll+=(clamp(-vf*om*.012,-.09,.09)-this.roll)*w;
    this.vehicles(q);if(!this.down&&!this.tun&&this.z<2.4&&!(this.on&&this.on.e.f&8))this.hitWalls()}
  // bikes and scooters lean into turns, and slip if asked for more than the tyres can give
  cycle(dt,inp){
    const q=CAR[this.car.ty],{soft,m}=this.surface(),sn=this.world.snow,bike=this.car.ty===8,mu=(soft?.5:.95)*(1-.55*sn),push=bike&&this.boost>0,Vm=push?q.s[0]:q.v,ac=push?q.s[1]:q.a;
    let v=this.vx*Math.cos(this.a)+this.vy*Math.sin(this.a);const gas=inp.up-inp.down,V0=Math.abs(v);
    let a=gas>0?ac*(1-Math.max(0,v)/Vm)*(soft?.6:1):gas<0?(v>.3?-5.5*Math.min(1,mu*1.4):v>-1.1?-1.2:0):0;const hard=inp.brake&&v>.2;if(hard)a=-7.5*Math.min(1,mu*1.3);
    {const sl=this.world.slope(this.x,this.y,this.a,1.5);if(gas||V0>.3)a-=9.81*sl*.85}
    a-=v*(m===9?1.5:soft?(bike?.34:.9):.1)+Math.sign(v)*(gas>0?0:.25);if(gas>0&&v>-.3&&v<1.5&&a<.7)a=.7;v+=a*dt;if(!gas&&Math.abs(v)<.12)v=0;
    const V=Math.abs(v),R=q.b/Math.tan(.62),ay=Math.min(V*V/R,9.81*.62*(sn>.5?.62:1)),lim=V>.3?ay/(V*V):1/R,t=(inp.left-inp.right)*Math.min(lim,1/R);this.steer+=clamp(t-this.steer,-(1.6+4/(1+V))*lim*dt*2.2,(1.6+4/(1+V))*lim*dt*2.2);const om=v*this.steer;
    // demand on the tyres: cornering plus hard braking
    const need=hyp(V*om,hard||gas<0&&v>3?a:a*.4)/9.81;this.slipT=need>mu*.98&&V>5.4?this.slipT+dt:Math.max(0,this.slipT-dt*2);if(this.slipT>.3){this.vx=Math.cos(this.a)*v;this.vy=Math.sin(this.a)*v;this.injure(sn>.5?'You slipped on the snow':'You lost grip and fell',V*3.6);return}
    this.om=om;this.a+=om*dt;this.vx=Math.cos(this.a)*v;this.vy=Math.sin(this.a)*v;this.x+=this.vx*dt;this.y+=this.vy*dt;this.roll+=(clamp(-Math.atan(V*om/9.81),-.62,.62)-this.roll)*Math.min(1,dt*9);this.pitch=0;if(bike&&gas>0)this.ph+=Math.min(9,V)*dt*1.5;this.car.br=gas<0||hard?1:0;
    this.vehicles(q);if(this.down||this.tun||this.z>=2.4||(this.on&&this.on.e.f&8))return;
    this.world.walls(this.x+Math.cos(this.a)*.35,this.y+Math.sin(this.a)*.35,.36,(nx,ny,d)=>{this.x+=nx*d;this.y+=ny*d;const u=-(this.vx*nx+this.vy*ny);if(u<=0)return;if(u>5.3){this.injure('You rode into a wall',u*3.6);return}const s=-this.vx*ny+this.vy*nx>=0?1:-1;this.a+=wrap(Math.atan2(nx*s+ny*.15,-ny*s+nx*.15)-this.a)*.3;this.vx+=nx*u;this.vy+=ny*u})}
  mark(q,cx,cy){const P=[1,-1].map(s=>[this.x-cx*q.l*.3-cy*s*q.w*.85,this.y-cy*q.l*.3+cx*s*q.w*.85]);if(this.last)for(const i of[0,1]){const a=this.last[i],b=P[i],l=hyp(b[0]-a[0],b[1]-a[1]);if(l>.02&&l<3){const nx=-(b[1]-a[1])/l*.11,ny=(b[0]-a[0])/l*.11,k=.42;this.skids.push(a[0]+nx,a[1]+ny,k,a[0]-nx,a[1]-ny,k,b[0]-nx,b[1]-ny,k,a[0]+nx,a[1]+ny,k,b[0]-nx,b[1]-ny,k,b[0]+nx,b[1]+ny,k)}}if(this.skids.length>54000)this.skids.splice(0,5400);this.last=P}
  // real contact with every other vehicle
  vehicles(q,out=false){
    const C=this.city,lt=light(this.car),me={x:this.x,y:this.y,a:this.a,vx:this.vx,vy:this.vy,om:lt?0:this.om,ty:this.car.ty},hit=(b,fix)=>{if(this.down&&!out||hd(b,this)>2||!!b.tun!==this.tun)return;const p=CAR[b.ty],R=(q.l+p.l)/2+.5;if(Math.abs(b.x-me.x)>R||Math.abs(b.y-me.y)>R||!touch2(me,b))return;const h={...HIT};if(!fix){C.touch(b);if(b.om===undefined)b.om=0}const j=collide(me,b,h,fix,.15);if(b.ty>=8&&!lt)return;this.shake=Math.max(this.shake,Math.min(1,j/12));
      if(j>(lt?b.ty>=8?6.5:3.4:8.6)){const n={4:'a bus',5:'a tram',6:'a train',7:'a lorry',8:'a bike',9:'a scooter'}[b.ty]||'a car';this.x=me.x;this.y=me.y;this.vx=me.vx;this.vy=me.vy;this.om=me.om;this.injure((lt&&hyp(b.vx||0,b.vy||0)>hyp(this.vx,this.vy)*.8?'You were hit by ':'You crashed into ')+n,j*3.6)}};
    for(const b of C.traffic)hit(b,false);for(const b of C.idle)hit(b,false);for(const o of C.svc)for(const m of o.mods)hit(m,true);for(const o of C.trams)if(o.mods)for(const m of o.mods){m.ty=6;hit(m,true)}
    if(this.z<.5&&!this.tun)this.world.parked(this.x,this.y,q.l/2+3.4,(t,i,b)=>{if(this.down&&!out||!touch2(me,b))return;C.take(t,i);b.vx=b.vy=b.om=0;b.z=this.z;b.dyn=.6;C.idle.push(b);hit(b,false)});
    if(!this.down||out){this.x=me.x;this.y=me.y;this.vx=me.vx;this.vy=me.vy;if(!lt)this.om=me.om}}
  walk(dt,inp){
    const dx=inp.right-inp.left,dy=inp.up-inp.down,l=hyp(dx,dy),v=l>.15?(this.boost>0?5.4:3.1)*Math.min(1,l)*(!this.on&&!this.tun&&this.world.mat(this.x,this.y)===9?.45:1)*clamp(1-1.5*this.world.slope(this.x,this.y,Math.atan2(dy,dx)),.5,1.12):0,k=Math.min(1,dt*(v?9:12));
    this.vx+=((v?dx/l*v:0)-this.vx)*k;this.vy+=((v?dy/l*v:0)-this.vy)*k;if(v)this.a+=wrap(Math.atan2(dy,dx)-this.a)*Math.min(1,dt*12);this.x+=this.vx*dt;this.y+=this.vy*dt;this.ph+=hyp(this.vx,this.vy)*dt*2.9;this.roll+=(0-this.roll)*Math.min(1,dt*8);this.pitch=0;
    if(!this.tun&&this.z<2.4&&!(this.on&&this.on.e.f&8))this.world.walls(this.x,this.y,.36,(nx,ny,d)=>{this.x+=nx*d;this.y+=ny*d});
    const push=b=>{if(hd(b,this)>2||!!b.tun!==this.tun)return;const q=CAR[b.ty],r=q.l/2+.8;if(Math.abs(b.x-this.x)>r||Math.abs(b.y-this.y)>r)return;if(b.ty>=8)return;const h=sat(this.x,this.y,0,.28,.28,b.x,b.y,b.a,q.l/2,q.w);if(!h)return;this.x+=h.nx*h.d;this.y+=h.ny*h.d;const u=((b.vx||0)-this.vx)*h.nx+((b.vy||0)-this.vy)*h.ny,own=-(this.vx*h.nx+this.vy*h.ny);if(u-Math.max(0,own)>2.6){this.vx=(b.vx||0)*.8+h.nx*2;this.vy=(b.vy||0)*.8+h.ny*2;this.om=4;this.injure('You were hit by '+({4:'a bus',5:'a tram',6:'a train',7:'a lorry'}[b.ty]||'a car'),u*3.6)}};
    for(const b of this.city.bodies())if(!b.me)push(b);if(!this.down)this.world.parked(this.x,this.y,3.4,(t,i,b)=>push(b))}
  toggle(){
    const C=this.city;if(this.down)return null;
    if(this.car){if(hyp(this.vx,this.vy)>(light(this.car)?4:3))return'Brake first';const q=CAR[this.car.ty],lt=light(this.car);C.idle.push({...this.car,x:this.x,y:this.y,z:this.z,a:this.a,v:0,vx:0,vy:0,om:0,dyn:0,tun:this.tun,roll:lt?.12:0,pitch:0});const o=q.w+.55;let x=this.x-Math.sin(this.a)*o,y=this.y+Math.cos(this.a)*o;const no=(x,y)=>this.world.mat(x,y)===200||this.world.deep(x,y);if(no(x,y)){x=this.x+Math.sin(this.a)*o;y=this.y-Math.cos(this.a)*o}this.x=x;this.y=y;this.vx=this.vy=this.om=0;this.roll=0;this.car=null;return null}
    let b=null,bd=3.6;const D=c=>{const f=Math.cos(c.a),g=Math.sin(c.a),q=CAR[c.ty],u=clamp((this.x-c.x)*f+(this.y-c.y)*g,-q.l/2,q.l/2);return hyp(this.x-c.x-f*u,this.y-c.y-g*u)-q.w+(c.lie?1:0)};
    for(const c of C.idle){if(this.only&&c.ty<8)continue;const d=D(c);if(d<bd&&hd(c,this)<2&&!!c.tun===this.tun){bd=d;b=[c,()=>C.idle.splice(C.idle.indexOf(c),1)]}}
    if(!this.only)for(const c of C.traffic){const d=D(c);if(d<bd&&c.v<3&&hd(c,this)<2&&!!c.tun===this.tun){bd=d;b=[c,()=>{C.traffic.splice(C.traffic.indexOf(c),1);if(!this.tun){const e=c.e,q=C.near(c.x,c.y,20,z=>z===e);C.peds.push({p:{c:e.c,p:e.p,L:e.L},e,sd:1,d:1,s:q?q.s:0,o:e.w/2+Math.max(.8,e.s*.5),x:c.x-Math.sin(c.a)*1.6,y:c.y+Math.cos(c.a)*1.6,z:c.z,a:c.a,vx:0,vy:0,g:1.8,ph:0,c:[.3,.3,.32],st:0,t:0,tk:0,roll:0,nerve:1})}}]}}
    if(!this.tun&&!this.only)this.world.parked(this.x,this.y,6,(t,i,c)=>{const d=D(c);if(d<bd){bd=d;b=[c,()=>{C.take(t,i)}]}});
    if(!b)return this.only?'No bike or scooter within reach':'No car, bike or scooter within reach';b[1]();const c=b[0];this.car={ty:c.ty,c:c.c,br:0};this.x=c.x;this.y=c.y;this.a=c.a;this.vx=this.vy=this.om=0;this.steer=0;this.roll=0;return CAR[c.ty].n}
}
