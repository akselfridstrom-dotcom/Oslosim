// Builds the geometry of one 1 km map tile away from the main thread.
importScripts('common.js','earcut.js','extra.js');
const cut=typeof earcut==='function'?earcut:earcut.default;
let R,PAL,G,byTile={};
// ---------- terrain: Kartverket heights, 512 steps per 1 km tile. Tiles arrive one by one; a rough grid covers the rest
const SP=1000/512,HM=new Map();let RG=null,lt=null,lk='';
const raw=(d,n,a,b)=>{const i=a|0,j=b|0,u=a-i,v=b-j,k=j*n+i;return((d[k]*(1-u)+d[k+1]*u)*(1-v)+(d[k+n]*(1-u)+d[k+n+1]*u)*v)/25-20};
function hgt(x,y){const X=Math.min(G[2]*1000-.01,Math.max(0,x-G[0])),Y=Math.min(G[3]*1000-.01,Math.max(0,y-G[1])),i=X/1000|0,j=Y/1000|0,k=j*32+i;if(k!==lk){lk=k;lt=HM.get(k)}if(lt)return raw(lt.h,513,Math.min(511.999,(X-i*1000)/SP),Math.min(511.999,(Y-j*1000)/SP));return raw(RG.d,RG.nx,Math.min(RG.nx-1.001,X/RG.s),Math.min(RG.ny-1.001,Y/RG.s))}
const hnrm=(x,y)=>{const gx=(hgt(x+2.5,y)-hgt(x-2.5,y))/5,gy=(hgt(x,y+2.5)-hgt(x,y-2.5))/5,l=Math.hypot(gx,gy,1);return nrm(-gx/l,-gy/l,1/l)};
// the ground as a mesh of right triangles, fine where it bends and coarse where it is even. One block per tile, equal in every worker.
const BN=512,BS=1000,TOL=.10,blocks=new Map();
function block(bi,bj){
  const key=bi+','+bj;let b=blocks.get(key);if(b)return b;const n=BN+1,x0=G[0]+bi*BS,y0=G[1]+bj*BS,h=new Float32Array(n*n),er=new Float32Array(n*n),t=HM.get(bj*32+bi),w=t&&t.w;if(t)for(let i=0;i<n*n;i++)h[i]=t.h[i]/25-20;else for(let j=0;j<n;j++)for(let i=0;i<n;i++)h[j*n+i]=hgt(x0+i*SP,y0+j*SP);
  const nt=BN*BN*2-2,np=nt-BN*BN;
  for(let i=nt-1;i>=0;i--){let id=i+2,ax=0,ay=0,bx=0,by=0,cx=0,cy=0;if(id&1)bx=by=cx=BN;else ax=ay=cy=BN;while((id>>=1)>1){const mx=(ax+bx)>>1,my=(ay+by)>>1;if(id&1){bx=ax;by=ay;ax=cx;ay=cy}else{ax=bx;ay=by;bx=cx;by=cy}cx=mx;cy=my}
    const mx=(ax+bx)>>1,my=(ay+by)>>1,m=my*n+mx;let e=Math.abs((h[ay*n+ax]+h[by*n+bx])/2-h[m]);if(w&&!w[m])e*=.25;if(mx===0||my===0||mx===BN||my===BN)e=9;er[m]=Math.max(er[m],e);
    if(i<np){const l=((ay+cy)>>1)*n+((ax+cx)>>1),q=((by+cy)>>1)*n+((bx+cx)>>1);er[m]=Math.max(er[m],er[l],er[q])}}
  b={x0,y0,h,er,n};blocks.set(key,b);if(blocks.size>24)blocks.delete(blocks.keys().next().value);return b}
// cut a convex polygon (7 numbers a corner) by a line; keeps the left side
function half(P,ax,ay,dx,dy){const o=[];const n=P.length;if(!n)return o;let q=n-7,sq=dx*(P[q+1]-ay)-dy*(P[q]-ax);for(let i=0;i<n;i+=7){const sp=dx*(P[i+1]-ay)-dy*(P[i]-ax);if((sp>=0)!==(sq>=0)){const t=sq/(sq-sp);for(let k=0;k<7;k++)o.push(P[q+k]+(P[i+k]-P[q+k])*t)}if(sp>=0)for(let k=0;k<7;k++)o.push(P[i+k]);q=i;sq=sp}return o}
// which 125 m cell a point of a tile is in; 16 x 16 cells reach 500 m outside
const cellAt=(x,y)=>Math.max(0,Math.min(15,Math.floor((y+500)/125)))*16+Math.max(0,Math.min(15,Math.floor((x+500)/125)));
// lay flat triangles on the terrain: same planes for every layer, so nothing pokes through
function drape(M,I,N,ox,oy,dz){
  const f=M.f,u=M.u,out=Array.from({length:256},()=>[]);let cur=null;
  // no piece crosses a 125 m line, so each belongs to one cell and the order of painting is kept inside it
  const cell=(x,y)=>out[cellAt(x-ox,y-oy)];
  const leaf=(b,P,ax,ay,bx,by,cx,cy,col,z)=>{cur=cell((ax+bx+cx)*SP/3+b.x0,(ay+by+cy)*SP/3+b.y0);const n=b.n,ha=b.h[ay*n+ax],hb=b.h[by*n+bx],hc=b.h[cy*n+cx],X0=ax*SP,Y0=ay*SP,ux=bx*SP-X0,uy=by*SP-Y0,vx=cx*SP-X0,vy=cy*SP-Y0,D=ux*vy-uy*vx,p=((hb-ha)*vy-(hc-ha)*uy)/D,q=(ux*(hc-ha)-vx*(hb-ha))/D;let v0=-1,v1=-1;
    for(let i=0;i<P.length;i+=7){const x=P[i],y=P[i+1],w=N.w(x+b.x0-ox,y+b.y0-oy,ha+p*(x-X0)+q*(y-Y0)+P[i+2]+z,P[i+3],P[i+4],P[i+5],P[i+6],col,x+b.x0,y+b.y0);if(i===0)v0=w;else if(i>7&&v0!==v1&&v1!==w&&w!==v0)cur.push(v0,v1,w);v1=w}};
  const rec=(b,P,ax,ay,bx,by,cx,cy,col,z)=>{const mx=(ax+bx)>>1,my=(ay+by)>>1;
    if(Math.abs(ax-cx)+Math.abs(ay-cy)>1&&(b.er[my*b.n+mx]>TOL||Math.abs(ax-cx)+Math.abs(ay-cy)>64)){const dx=mx-cx,dy=my-cy,s=dx*(ay-cy)-dy*(ax-cx)>0?1:-1,L=half(P,cx*SP,cy*SP,dx*s,dy*s),R=half(P,cx*SP,cy*SP,-dx*s,-dy*s);if(L.length>14)rec(b,L,cx,cy,ax,ay,mx,my,col,z);if(R.length>14)rec(b,R,bx,by,cx,cy,mx,my,col,z)}
    else leaf(b,P,ax,ay,bx,by,cx,cy,col,z)};
  for(let i=0;i<I.length;i+=3){
    const a=I[i]*9,b=I[i+1]*9,c=I[i+2]*9,col=u[a+8],T=[];let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(const k of[a,b,c]){const x=f[k]+ox,y=f[k+1]+oy;T.push(x,y,f[k+2],f[k+3],f[k+4],f[k+5],f[k+6]);x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}
    const w=(T[7]-T[0])*(T[15]-T[1])-(T[8]-T[1])*(T[14]-T[0]);if(Math.abs(w)<1e-7)continue;if(w<0)for(let k=0;k<7;k++){const q=T[7+k];T[7+k]=T[14+k];T[14+k]=q}
    const z=typeof dz==='function'?dz(I[i]):dz;
    for(let bj=Math.floor((y0-G[1])/BS);bj<=Math.floor((y1-G[1]-1e-6)/BS);bj++)for(let bi=Math.floor((x0-G[0])/BS);bi<=Math.floor((x1-G[0]-1e-6)/BS);bi++){
      const B_=block(bi,bj);let P=T.slice();for(let k=0;k<P.length;k+=7){P[k]-=B_.x0;P[k+1]-=B_.y0}
      if(x0<B_.x0)P=half(P,0,0,0,-1);if(x1>B_.x0+BS)P=half(P,BS,0,0,1);if(y0<B_.y0)P=half(P,0,0,1,0);if(y1>B_.y0+BS)P=half(P,0,BS,-1,0);if(P.length<15)continue;
      const L=half(P,0,0,1,1),R=half(P,0,0,-1,-1);if(R.length>14)rec(B_,R,0,0,BN,BN,BN,0,col,z);if(L.length>14)rec(B_,L,BN,BN,0,0,0,BN,col,z)}
  }
  return out}
const P=new Uint32Array(1);
const nrm=(x,y,z)=>((x*127)&255|((y*127)&255)<<8|((z*127)&255)<<16)>>>0;
const UP=nrm(0,0,1);
const rgbm=(r,g,b,m)=>(r|g<<8|b<<16|m<<24)>>>0;
class Mesh{
  constructor(n){this.f=new Float32Array(n*9);this.u=new Uint32Array(this.f.buffer);this.n=0}
  v(x,y,z,a,b,c,d,n,col){
    let i=this.n*9;
    if(i+9>this.f.length){const f=new Float32Array(this.f.length*2);f.set(this.f);this.f=f;this.u=new Uint32Array(f.buffer)}
    const f=this.f;f[i]=x;f[i+1]=y;f[i+2]=z;f[i+3]=a;f[i+4]=b;f[i+5]=c;f[i+6]=d;this.u[i+7]=n;this.u[i+8]=col;return this.n++;
  }
  out(){return this.f.slice(0,this.n*9)}
  // the same corner used by several triangles is stored once
  w(x,y,z,a,b,c,d,col,gx,gy){
    const q=1024;x=Math.round(x*q)/q;y=Math.round(y*q)/q;z=Math.round(z*q)/q;a=Math.round(a*256)/256;b=Math.round(b*256)/256;c=Math.round(c*256)/256;d=Math.round(d*256)/256;
    if(!this.t||this.n*2>this.t.length)this.grow();
    let h=(Math.imul(x*q|0,73856093)^Math.imul(y*q|0,19349663)^Math.imul(col,83492791)^Math.imul(z*q|0,2654435761)^(b*256|0))&this.m;const f=this.f,u=this.u,t=this.t;
    for(;;h=h+1&this.m){const k=t[h];if(k<0)break;const i=k*9;if(f[i]===x&&f[i+1]===y&&f[i+2]===z&&u[i+8]===col&&f[i+3]===a&&f[i+4]===b&&f[i+5]===Math.fround(c)&&f[i+6]===Math.fround(d))return k}
    const k=this.v(x,y,z,a,b,c,d,hnrm(gx,gy),col);t[h]=k;return k}
  grow(){const s=this.t?this.t.length*2:1<<19;this.t=new Int32Array(s).fill(-1);this.m=s-1;const f=this.f,u=this.u,q=1024;for(let k=0;k<this.n;k++){const i=k*9;let h=(Math.imul(f[i]*q|0,73856093)^Math.imul(f[i+1]*q|0,19349663)^Math.imul(u[i+8],83492791)^Math.imul(f[i+2]*q|0,2654435761)^(f[i+4]*256|0))&this.m;while(this.t[h]>=0)h=h+1&this.m;this.t[h]=k}}
}
const quad=(I,a,b,c,d)=>I.push(a,b,c,a,c,d);
// a flat band along a polyline. P = [x,y,z,...]; uv = across, distance from start, distance to end, half width
function band(M,I,P,hw,col,ra=0,rb=0,dz=0,cap=true,off=0){
  const n=P.length/3;let L=0;const S=[0];
  for(let i=1;i<n;i++){L+=Math.hypot(P[i*3]-P[i*3-3],P[i*3+1]-P[i*3-2]);S.push(L)}
  if(L<.05)return;
  let p0=-1,p1=-1;
  for(let i=0;i<n;i++){
    let ax=0,ay=0,bx=0,by=0,l;
    if(i){ax=P[i*3]-P[i*3-3];ay=P[i*3+1]-P[i*3-2];l=Math.hypot(ax,ay)||1;ax/=l;ay/=l}
    if(i<n-1){bx=P[i*3+3]-P[i*3];by=P[i*3+4]-P[i*3+1];l=Math.hypot(bx,by)||1;bx/=l;by/=l}
    if(!i){ax=bx;ay=by}if(i===n-1){bx=ax;by=ay}
    let mx=-(ay+by),my=ax+bx;l=Math.hypot(mx,my);if(l<.2){mx=-ay;my=ax}else{mx/=l;my/=l}
    const k=Math.min(1.8,1/Math.max(.3,mx*-ay+my*ax)),X=P[i*3],Y=P[i*3+1],Z=P[i*3+2]+dz;
    const s=S[i]-ra,r=L-S[i]-rb,h=hw*k,o=off*k;
    const q0=M.v(X+mx*(h+o),Y+my*(h+o),Z,hw,s,r,hw,UP,col),q1=M.v(X-mx*(h-o),Y-my*(h-o),Z,-hw,s,r,hw,UP,col);
    if(i)quad(I,p1,q1,q0,p0);p0=q0;p1=q1;
    if(cap&&(i===0||i===n-1)){
      const sg=i?1:-1,a0=Math.atan2(sg*ay,sg*ax)-Math.PI/2,c=M.v(X,Y,Z,0,-99,-99,hw,UP,col);let pv=-1;
      for(let q=0;q<=6;q++){const a=a0+q*Math.PI/6,w=M.v(X+Math.cos(a)*hw,Y+Math.sin(a)*hw,Z,hw*(q<3?-1:1)*(Math.abs(q-3)/3),-99,-99,hw,UP,col);if(q)I.push(c,pv,w);pv=w}
    }
  }
}
// vertical sides (and optional parapet) of a raised deck
function sides(M,I,P,hw,solid,rail_,col,hb,free){
  const n=P.length/3;
  for(let i=1;i<n;i++){
    const ax=P[i*3-3],ay=P[i*3-2],az=P[i*3-1],bx=P[i*3],by=P[i*3+1],bz=P[i*3+2];let dx=bx-ax,dy=by-ay;const l=Math.hypot(dx,dy);const ga=hb?hb[i-1]:0,gb=hb?hb[i]:0;if(l<.05||az+bz-ga-gb<.3)continue;dx/=l;dy/=l;
    for(const s of[1,-1]){const rail=rail_&&(!free||free((ax+bx)/2-dy*s*(hw+1.6),(ay+by)/2+dx*s*(hw+1.6),(az+bz)/2));
      const nx=-dy*s,ny=dx*s,N=nrm(nx,ny,0),N2=nrm(-nx,-ny,0),X=nx*hw,Y=ny*hw,x=nx*(hw-.28),y=ny*(hw-.28),r=rail?.75:0;
      const lo=(z,g)=>solid?g-.4:Math.max(g-.4,z-1.1);
      let q=[M.v(ax+X,ay+Y,lo(az,ga),0,0,0,0,N,col),M.v(bx+X,by+Y,lo(bz,gb),l,0,0,0,N,col),M.v(bx+X,by+Y,bz+r,l,1,0,0,N,col),M.v(ax+X,ay+Y,az+r,0,1,0,0,N,col)];
      s>0?quad(I,q[1],q[0],q[3],q[2]):quad(I,...q);
      if(rail){
        q=[M.v(ax+X,ay+Y,az+r,0,0,0,0,UP,col),M.v(bx+X,by+Y,bz+r,l,0,0,0,UP,col),M.v(bx+x,by+y,bz+r,l,.3,0,0,UP,col),M.v(ax+x,ay+y,az+r,0,.3,0,0,UP,col)];quad(I,...q);
        q=[M.v(ax+x,ay+y,az,0,0,0,0,N2,col),M.v(bx+x,by+y,bz,l,0,0,0,N2,col),M.v(bx+x,by+y,bz+r,l,1,0,0,N2,col),M.v(ax+x,ay+y,az+r,0,1,0,0,N2,col)];quad(I,...q);
      }
    }
  }
}
const inRing=(r,x,y)=>{let c=false;for(let i=0,n=r.length,j=n-2;i<n;j=i,i+=2){if((r[i+1]>y)!==(r[j+1]>y)&&x<(r[j]-r[i])*(y-r[i+1])/(r[j+1]-r[i+1])+r[i])c=!c}return c};
const area=r=>{let a=0;for(let i=0,n=r.length,j=n-2;i<n;j=i,i+=2)a+=r[j]*r[i+1]-r[i]*r[j+1];return a/2};
const N2=500; // surface raster, 2 m cells
function fill(ras,rings,m){
  let lo=1e9,hi=-1e9;for(let i=1;i<rings[0].length;i+=2){lo=Math.min(lo,rings[0][i]);hi=Math.max(hi,rings[0][i])}
  for(let y=Math.max(0,Math.floor(lo/2));y<=Math.min(N2-1,Math.floor(hi/2));y++){
    const Y=y*2+1,X=[];
    for(const r of rings)for(let i=0,n=r.length,j=n-2;i<n;j=i,i+=2)if((r[i+1]>Y)!==(r[j+1]>Y))X.push((r[j]-r[i])*(Y-r[i+1])/(r[j+1]-r[i+1])+r[i]);
    X.sort((a,b)=>a-b);
    for(let q=0;q+1<X.length;q+=2){const a=Math.max(0,Math.ceil(X[q]/2-.5)),b=Math.min(N2-1,Math.floor(X[q+1]/2-.5));for(let x=a;x<=b;x++)ras[y*N2+x]=m}
  }
}
function box(M,I,cx,cy,ux,uy,hl,hw,z0,z1,c,ct){
  const vx=-uy,vy=ux,p=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>[cx+ux*hl*a+vx*hw*b,cy+uy*hl*a+vy*hw*b]);
  for(let i=0;i<4;i++){const a=p[i],b=p[(i+1)%4],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,N=nrm((b[1]-a[1])/l,-(b[0]-a[0])/l,0);quad(I,M.v(a[0],a[1],z0,0,0,0,1,N,c),M.v(b[0],b[1],z0,l,0,0,1,N,c),M.v(b[0],b[1],z1,l,z1-z0,0,1,N,c),M.v(a[0],a[1],z1,0,z1-z0,0,1,N,c))}
  quad(I,...p.map(q=>M.v(q[0],q[1],z1,q[0],q[1],0,1,UP,ct??c)));
}
// Houses that people have described themselves. The parts are given in the house's own axes and take the place of the measured shape
let HOMES=[];
const NE=new Map(),CP=new Map(); // streets at each junction, bike paths by tile
const home=(o,ti,tj,ox,oy)=>{if(!HOMES.some(h=>h.t===ti+'_'+tj))return null;let x=0,y=0;const n=o.length/2;for(let i=0;i<n;i++){x+=o[i*2]/n;y+=o[i*2+1]/n}return HOMES.find(h=>h.t===ti+'_'+tj&&Math.hypot(h.c[0]-ox-x,h.c[1]-oy-y)<.6)||null};
// other pieces of a building that a recipe takes the place of
const gone=(o,ox,oy)=>{let x=0,y=0;const n=o.length/2;for(let i=0;i<n;i++){x+=o[i*2]/n;y+=o[i*2+1]/n}return HOMES.some(h=>h.gone&&h.gone.some(c=>Math.hypot(c[0]-ox-x,c[1]-oy-y)<.6))};
// a measured building that keeps its roof: new colours, and the walls along the lines in `cut` make way for a front made from photos
function adapt(B,K,h,n0,k0,ox,oy){const u=B.u,f=B.f,hx=c=>{const v=parseInt(c.slice(1),16);return(v>>16|(v>>8&255)<<8|(v&255)<<16)>>>0},w=hx(h.keep[0]),r=hx(h.keep[1]);
  const near=i=>h.cut.some(([a,b,c,d])=>{const x=f[i*9]+ox-a,y=f[i*9+1]+oy-b,X=c-a,Y=d-b,l=Math.hypot(X,Y),t=(x*X+y*Y)/l;return t>-.4&&t<l+.4&&Math.abs(x*Y-y*X)/l<.4});
  let n=k0;for(let i=k0;i<K.length;i+=3){const a=K[i],b=K[i+1],c=K[i+2];const m=u[a*9+8]>>>24;if((m<9||m===23||m===31)&&near(a)&&near(b)&&near(c))continue;K[n++]=a;K[n++]=b;K[n++]=c}K.length=n;
  for(let i=n0;i<B.n;i++){const k=i*9+8,m=u[k]>>>24;if(m<9)u[k]=(m<<24|w)>>>0;else if(m>=20&&m<=22||m===30)u[k]=(m<<24|r)>>>0}}
function custom(M,I,h,ox,oy,G){
  let a=h.a*Math.PI/180,c=Math.cos(a),s=Math.sin(a),x0=h.o[0]-ox,y0=h.o[1]-oy;const X=(u,v)=>x0+u*c-v*s,Y=(u,v)=>y0+u*s+v*c,col=h.pal.map(p=>[1,3,5].map(i=>parseInt(p.slice(i,i+2),16)));
  const face=(q,k,m)=>{const e=[1,2].map(i=>q[i].map((v,j)=>v-q[0][j]));let n=[e[0][1]*e[1][2]-e[0][2]*e[1][1],e[0][2]*e[1][0]-e[0][0]*e[1][2],e[0][0]*e[1][1]-e[0][1]*e[1][0]];const l=Math.hypot(...n)||1;n=n.map(v=>v/l);
    // texture runs along the level line of the face and up its slope
    const g=Math.hypot(n[0],n[1]),t=g>.05?[-n[1]/g,n[0]/g]:[1,0],up=Math.max(.2,g),z0=q[0][2],N=nrm(n[0]*c-n[1]*s,n[0]*s+n[1]*c,n[2]),C=rgbm(...col[k],m),b=M.n;
    for(const p of q){const u=p[0]*t[0]+p[1]*t[1],v=g>.05?(p[2]-z0)/up:-p[0]*t[1]+p[1]*t[0];M.v(X(p[0],p[1]),Y(p[0],p[1]),p[2],m===24?.8:u,m===24?.8:v+(m===21?.4:0),.5,0,N,C)}
    for(let i=2;i<q.length;i++)I.push(b,b+i-1,b+i)};
  const low=h.low??51.5;
  // a cone or tube between two points, with n sides and, for a fluted column, every other corner drawn in by `g`
  const tube=(k,m,a,b,ra,rb,n,g=0,sq=1)=>{const d=b.map((v,i)=>v-a[i]),l=Math.hypot(...d)||1,w=d.map(v=>v/l),e=Math.abs(w[2])>.9?[1,0,0]:[0,0,1];let x=[e[1]*w[2]-e[2]*w[1],e[2]*w[0]-e[0]*w[2],e[0]*w[1]-e[1]*w[0]];const q=Math.hypot(...x);x=x.map(v=>v/q);const y=[w[1]*x[2]-w[2]*x[1],w[2]*x[0]-w[0]*x[2],w[0]*x[1]-w[1]*x[0]];
    const P=(o,r,i)=>{const t=i/n*2*Math.PI,s=r*(g&&i&1?1-g:1),c1=Math.cos(t)*s,s1=Math.sin(t)*s*sq;return o.map((v,j)=>v+x[j]*c1+y[j]*s1)};
    for(let i=0;i<n;i++)rb<.004?face([P(a,ra,i),P(a,ra,i+1),P(b,rb,i)],k,m):ra<.004?face([P(a,ra,i),P(b,rb,i+1),P(b,rb,i)],k,m):face([P(a,ra,i),P(a,ra,i+1),P(b,rb,i+1),P(b,rb,i)],k,m)};
  const run=L=>{for(const p of L){const[k,m]=p;
    // the same group of parts in several places: [u,v,turn] for each
    if(k==='I'){for(const[u,v,t]of p[1]){const S=[a,c,s,x0,y0],x=X(u,v),y=Y(u,v);x0=x;y0=y;a+=t*Math.PI/180;c=Math.cos(a);s=Math.sin(a);run(p[2]);[a,c,s,x0,y0]=S}continue}
    if(k==='G'){const[,mt,c,q]=p,b=G.M.n,C=rgbm(...col[c],mt);for(const[u,v]of q)G.M.v(X(u,v),Y(u,v),0,u,v,0,0,UP,C);for(let i=2;i<q.length;i++)G.I[2].push(b,b+i-1,b+i);continue}
    if(k==='S'){const q=p[1];q.forEach((a,i)=>{const b=q[(i+1)%q.length];G.seg.push(X(...a),Y(...a),X(...b),Y(...b))});continue}
    if(k==='C'){tube(p[1],p[2],...p.slice(3));continue}
    if(k==='L'){const[,c,mt,u,v,R,n,sq]=p;for(let i=1;i<R.length;i++)tube(c,mt,[u,v,R[i-1][1]],[u,v,R[i][1]+(R[i][1]===R[i-1][1]?.001:0)],R[i-1][0],R[i][0],n,0,sq);continue}
    if(Array.isArray(p[2])){face(p[2],k,m);continue}
    const[,,u0,u1,v0,v1,z0,z1]=p;
    face([[u0,v0,z0],[u1,v0,z0],[u1,v0,z1],[u0,v0,z1]],k,m);face([[u1,v0,z0],[u1,v1,z0],[u1,v1,z1],[u1,v0,z1]],k,m);face([[u1,v1,z0],[u0,v1,z0],[u0,v1,z1],[u1,v1,z1]],k,m);face([[u0,v1,z0],[u0,v0,z0],[u0,v0,z1],[u0,v1,z1]],k,m);face([[u0,v0,z1],[u1,v0,z1],[u1,v1,z1],[u0,v1,z1]],k,m);if(z0>low)face([[u0,v1,z0],[u1,v1,z0],[u1,v0,z0],[u0,v0,z0]],k,m)}};
  run(h.parts);
}
function build(ti,tj,text){
  const [X0,Y0,,,TS]=G,ox=X0+ti*TS,oy=Y0+tj*TS,sd=(ti*73856093^tj*19349663)|0;let rs=sd;const rand=()=>rnd(rs++);
  const r=new Reader(b64(text));
  const M=new Mesh(30000),I=[[],[],[],[]],J=[[],[],[]],ras=new Uint8Array(N2*N2).fill(1),rf=new Uint8Array(N2*N2); // rf: under a roof, whatever is on the ground

  const pt=()=>{r.p();return[r.x/10,r.y/10]};
  const ring=()=>{const n=r.u(),a=[];for(let i=0;i<n;i++){r.p();a.push(r.x/10,r.y/10)}return a};
  // ---- ground
  quad(I[0],...[[0,0],[1000,0],[1000,1000],[0,1000]].map(q=>M.v(q[0],q[1],0,0,0,0,0,UP,rgbm(0,0,0,1))));
  const water=[],parks=[],WI=[],WS=[];let gn=0;const HG=(x,y)=>hgt(x+ox,y+oy);
  for(let n=r.u();n--;){
    const m=r.c(),lv=m===9?r.u():0,rings=[];for(let q=r.u();q--;)rings.push(ring());rings.lv=lv?(lv-1000)/100:null;
    if(rings[0].length<6)continue;
    const fl=[],ho=[];for(const q of rings){if(q!==rings[0])ho.push(fl.length/2);for(const v of q)fl.push(v)}
    const t=cut(fl,ho),b=M.n,col=rgbm(rand()*255|0,0,0,m),z=++gn*.0002+.001;
    if(m===9){const fx=rings.lv!==null;for(let i=0;i<fl.length;i+=2)M.v(fl[i],fl[i+1],fx?rings.lv:.26,0,0,0,0,UP,col);for(const i of t)(fx?WI:I[0]).push(b+i)}
    else{for(let i=0;i<fl.length;i+=2)M.v(fl[i],fl[i+1],z,0,0,0,0,UP,col);for(const i of t)I[0].push(b+i)}
    fill(ras,rings,m);
    if(m===9)water.push(rings);if(m===16)parks.push(rings[0]);
  }
  const quay=[],noq=HOMES.flatMap(h=>h.t===ti+'_'+tj&&h.quay||[]),shore=(x,y)=>noq.some(([a,b,r])=>Math.hypot(a-ox-x,b-oy-y)<r);for(const rings of water)rings.forEach((q,h)=>{
    const wl=rings.lv,SI=wl===null?I[3]:WS,sz=wl===null?.3:wl+.012;
    const s=(area(q)>0?1:-1)*(h?-1:1),n=q.length;
    for(let i=0,j=n-2;i<n;j=i,i+=2){
      const ax=q[j],ay=q[j+1],bx=q[i],by=q[i+1],E=v=>v<.15||v>999.85;
      if((E(ax)&&Math.abs(ax-bx)<.1)||(E(ay)&&Math.abs(ay-by)<.1))continue;
      const l=Math.hypot(bx-ax,by-ay);if(l<.3)continue;const nx=-(by-ay)/l*s*3.2,ny=(bx-ax)/l*s*3.2,c=rgbm(0,0,0,33);
      if(wl!==null){const ex=-nx/3.2,ey=-ny/3.2,top=(x,y)=>Math.max(HG(x+ex*1.4,y+ey*1.4),HG(x+ex*2.8,y+ey*2.8)),ta=top(ax,ay),tb=top(bx,by);if(Math.max(ta,tb)-wl>.7)quay.push([ax,ay,bx,by,ex,ey,ta,tb,wl,l])}
      quad(SI,M.v(ax,ay,sz,0,0,0,0,UP,c),M.v(bx,by,sz,0,l,0,0,UP,c),M.v(bx+nx,by+ny,sz,1,l,0,0,UP,c),M.v(ax+nx,ay+ny,sz,1,0,0,0,UP,c));
    }
  });
  // ---- buildings
  const B=new Mesh(60000),K=[],seg=[];const pal=(i,m)=>{const c=PAL[i];return rgbm(c[0],c[1],c[2],m)};
  // granite quays: a wall down to the water and a flat edge on top
  // no stone edge on top where a street or a bridge comes out over the water
  const RS=[];for(let q=ti-1;q<=ti+1;q++)for(let w=tj-1;w<=tj+1;w++)for(const i of byTile[q+','+w]||[]){const e=R.E[i];if(e.f&4||e.k>12)continue;const p=e.p,h=e.w/2+(e.s||0)+1.2;for(let k=3;k<p.length;k+=3)RS.push(p[k-3]-ox,p[k-2]-oy,p[k]-ox,p[k+1]-oy,h)}
  const DK=[];for(let q=ti-1;q<=ti+1;q++)for(let w=tj-1;w<=tj+1;w++)for(const i of byTile[q+','+w]||[]){const e=R.E[i];if(!e.up||e.k>12)continue;const p=e.p;for(let k=3;k<p.length;k+=3)DK.push([p[k-3]-ox,p[k-2]-oy,p[k]-ox,p[k+1]-oy,e.w/2+(e.s||0)+.4,p[k-1]+hgt(p[k-3],p[k-2]),p[k+2]+hgt(p[k],p[k+1]),i])}
  // is there no other deck at the same height right beside this one?
  const edgeOf=self=>(x,y,z)=>!DK.some(([ax,ay,bx,by,h,za,zb,i])=>{if(i===self)return false;const dx=bx-ax,dy=by-ay,t=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy||1)));return Math.hypot(x-ax-dx*t,y-ay-dy*t)<h&&Math.abs(za+(zb-za)*t-z)<1.6});
  const onRoad=(x,y)=>{for(let i=0;i<RS.length;i+=5){const h=RS[i+4],ax=RS[i],ay=RS[i+1],dx=RS[i+2]-ax,dy=RS[i+3]-ay;if(Math.min(ax,ax+dx)-h>x||Math.max(ax,ax+dx)+h<x||Math.min(ay,ay+dy)-h>y||Math.max(ay,ay+dy)+h<y)continue;const t=Math.max(0,Math.min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy||1)));if(Math.hypot(x-ax-dx*t,y-ay-dy*t)<h)return true}return false};
  const Q2=[];for(const[ax,ay,bx,by,ex,ey,ta,tb,wl,l]of quay){const n=Math.max(1,Math.ceil(l/3));for(let i=0;i<n;i++){const a=i/n,b=(i+1)/n,m=(v,w,t)=>v+(w-v)*t;Q2.push([m(ax,bx,a),m(ay,by,a),m(ax,bx,b),m(ay,by,b),ex,ey,m(ta,tb,a),m(ta,tb,b),wl,l/n])}}
  for(const[ax,ay,bx,by,ex,ey,ta,tb,wl,l]of Q2){if(noq.length&&shore((ax+bx)/2,(ay+by)/2))continue;const cov=onRoad((ax+bx)/2+ex*1.2,(ay+by)/2+ey*1.2);const c=rgbm(150,146,138,28),N=nrm(-ex,-ey,0),e=2.6,cp=rgbm(0,0,0,22);
    quad(K,B.v(bx,by,wl-.5,0,-.5,0,1,N,c),B.v(ax,ay,wl-.5,l,-.5,0,1,N,c),B.v(ax,ay,ta,l,ta-wl,0,1,N,c),B.v(bx,by,tb,0,tb-wl,0,1,N,c));
    if(!cov)quad(J[0],M.v(ax,ay,ta+.03,0,0,0,0,UP,cp),M.v(bx,by,tb+.03,0,l,0,0,UP,cp),M.v(bx+ex*e,by+ey*e,tb+.03,e,l,0,0,UP,cp),M.v(ax+ex*e,ay+ey*e,ta+.03,e,0,0,0,UP,cp))}
  r.reset();
  const trees=[],lamps=[],cars=[];
  // a building whose roof was measured from the air: exact planes, steps, dormers and towers
  function measured(st,wi,ri,mh,rings){
    const dir=r.c()/250*Math.PI/2,lat=r.c(),o=rings[0],seed=rand(),wc=pal(wi,st),lx=Math.cos(dir),ly=Math.sin(dir),c=PAL[ri],warm=c[0]>c[2]*1.35,light=c[0]>225,Z=()=>r.u()/20-30;
    let g=0,lo=1e9;for(let i=0;i<o.length;i+=2){const h=HG(o[i],o[i+1]);g+=h/(o.length/2);lo=Math.min(lo,h)}const base=mh>.3?g+mh:lo-.6;
    fill(rf,rings,1);if(mh<3)fill(ras,rings,200);if(mh<2.5)for(const q of rings)for(let i=0,k=q.length;i<k;i+=2)seg.push(q[i],q[i+1],q[(i+2)%k],q[(i+3)%k]);
    const tile=pal(ri,warm?20:seed<.35?20:21),flat=pal(ri,light?30:22),plain=pal(wi,23);let run=0;
    // whole facade lines, so that window bays are spaced evenly between two corners
    const bw=st===1?2.4:st===4?4.2:st===5?4.6:2.05+.75*(seed*13%1),classic=st===1||st===2||st===4||st===5||st===6,EG=[];
    for(const q of rings){const k=q.length/2,L=[];for(let i=0;i<k;i++){const j=(i+1)%k,dx=q[j*2]-q[i*2],dy=q[j*2+1]-q[i*2+1],l=Math.hypot(dx,dy)||1e-6;L.push({x:q[i*2],y:q[i*2+1],dx:dx/l,dy:dy/l,l,n:0,r:0})}
      const o=[];for(const e of L){const p=o[o.length-1];if(p&&p.dx*e.dx+p.dy*e.dy>.9995){p.l+=e.l}else o.push(e)}let r0=0;o.forEach((e,i)=>{e.r=r0;r0+=e.l;const a=o[(i+o.length-1)%o.length].l,b=o[(i+1)%o.length].l;e.n=e.l<2.4&&(a<6||b<6)?-1:Math.max(0,Math.floor((e.l-.3)/bw));EG.push(e)})}
    const wall=(ax,ay,bx,by,z0a,z0b,za,zb,col,out)=>{const l=Math.hypot(bx-ax,by-ay);if(l<.03)return;const dx=(bx-ax)/l,dy=(by-ay)/l,N=nrm(dy,-dx,0);let E=null,bd=.7;
      for(const e of EG){if(Math.abs(e.dx*dx+e.dy*dy)<.985)continue;const px=(ax+bx)/2-e.x,py=(ay+by)/2-e.y,t=px*e.dx+py*e.dy,d=Math.abs(-px*e.dy+py*e.dx)+Math.max(0,-t,t-e.l);if(d<bd){bd=d;E=e}}
      let u0,sd;if(E){const f=E.dx*dx+E.dy*dy>0,t=(ax-E.x)*dx+(ay-E.y)*dy;const s=f?t:t+E.l;if(E.n<0){u0=(f?E.r:-E.r-E.l)+s;sd=-1-seed}else{u0=(E.n*bw-E.l)/2+s;sd=E.n+seed}}else{const n=Math.max(0,Math.floor((l-.3)/bw));u0=(n*bw-l)/2;sd=n+seed}
      quad(K,B.v(ax,ay,z0a,u0,z0a-g,sd,za-g,N,col),B.v(bx,by,z0b,u0+l,z0b-g,sd,zb-g,N,col),B.v(bx,by,zb,u0+l,zb-g,sd,zb-g,N,col),B.v(ax,ay,za,u0,za-g,sd,za-g,N,col));
      if(out&&l>.12&&Math.max(za,zb)-base>2.6){ // cornice or parapet trim
        const cl=classic&&Math.min(za,zb)-g>5.5,o=cl?.34:.05,i=cl?.22:.38,h=cl?.42:.22,x0=ax-dx*(cl?.3:.0),y0=ay-dy*(cl?.3:0),x1=bx+dx*(cl?.3:0),y1=by+dy*(cl?.3:0),zA=za+.07,zB=zb+.07,ex=dy,ey=-dx,c=cl?trim:cap;
        quad(K,B.v(x0+ex*o,y0+ey*o,zA,0,0,0,0,UP,cap),B.v(x1+ex*o,y1+ey*o,zB,l,0,0,0,UP,cap),B.v(x1-ex*i,y1-ey*i,zB,l,1,0,0,UP,cap),B.v(x0-ex*i,y0-ey*i,zA,0,1,0,0,UP,cap));
        quad(K,B.v(x0+ex*o,y0+ey*o,zA-h,0,9,0,0,N,c),B.v(x1+ex*o,y1+ey*o,zB-h,l,9,0,0,N,c),B.v(x1+ex*o,y1+ey*o,zB,l,9,0,0,N,c),B.v(x0+ex*o,y0+ey*o,zA,0,9,0,0,N,c));
        if(!cl){const M=nrm(-dy,dx,0);quad(K,B.v(x1-ex*i,y1-ey*i,zB-.4,0,9,0,0,M,c),B.v(x0-ex*i,y0-ey*i,zA-.4,l,9,0,0,M,c),B.v(x0-ex*i,y0-ey*i,zA,l,9,0,0,M,c),B.v(x1-ex*i,y1-ey*i,zB,0,9,0,0,M,c))}}};
    const wq=PAL[wi],mxc=(a,b,t)=>a+(b-a)*t|0,trim=rgbm(mxc(wq[0],214,.45),mxc(wq[1],206,.45),mxc(wq[2],192,.45),31),cap=warm&&seed<.5?rgbm(96,72,62,31):light?rgbm(214,214,208,31):seed<.6?rgbm(118,120,120,31):rgbm(150,150,146,31);let steep=0,allA=0;
    if(lat){const pf=[];for(let i=0;i<6;i++)pf.push(Z());let cx=0,cy=0;const k=o.length/2;for(let i=0;i<k;i++){cx+=o[i*2]/k;cy+=o[i*2+1]/k}
      const F=[1,.9,.7,.5,.3,0],sl=Math.abs(pf[0]-pf[5])>.6,rm=sl?tile:flat;
      for(let i=0;i<k;i++){const ax=o[i*2],ay=o[i*2+1],bx=o[(i*2+2)%(k*2)],by=o[(i*2+3)%(k*2)],l=Math.hypot(bx-ax,by-ay)||.01,ux=(by-ay)/l,uy=-(bx-ax)/l,d=Math.abs((cx-ax)*ux+(cy-ay)*uy)||1;wall(ax,ay,bx,by,base,base,pf[0],pf[0],wc,1);
        for(let s=0;s<5;s++){const gr=(pf[s+1]-pf[s])/((F[s]-F[s+1])*d),q=Math.hypot(gr,1),N=nrm(ux*gr/q,uy*gr/q,1/q),V=(x,y,f,z,u,v)=>B.v(cx+(x-cx)*f,cy+(y-cy)*f,z,u,v,seed,1,N,rm);quad(K,V(ax,ay,F[s],pf[s],0,(1-F[s])*d),V(bx,by,F[s],pf[s],l,(1-F[s])*d),V(bx,by,F[s+1],pf[s+1],l,(1-F[s+1])*d),V(ax,ay,F[s+1],pf[s+1],0,(1-F[s+1])*d))}}
    }else{
      const P=[];for(let n=r.u();n--;){const a=r.z()/1000,b=r.z()/1000,c=r.z()/100,l=Math.hypot(a,b,1);P.push({a,b,c,N:nrm(-a/l,-b/l,1/l),s:Math.hypot(a,b)})}
      const at=(p,x,y)=>p.a*x+p.b*y+p.c;
      for(let n=r.u();n--;){const p=P[r.u()],fl=[],ho=[];for(let q=r.u(),h=0;q--;h++){if(h)ho.push(fl.length/2);for(let k=r.u();k--;){r.p();fl.push(r.x/10,r.y/10)}}
        const ar=Math.abs(area(fl.slice(0,(ho[0]??fl.length/2)*2)));allA+=ar;if(p.s>.27&&p.s<3)steep+=ar;const slope=p.s>.09,rm=slope?tile:flat,ux=slope?-p.b/p.s:lx,uy=slope?p.a/p.s:ly,sc=slope?Math.hypot(p.s,1):1,b=B.n;let v0=1e9;if(slope)for(let i=0;i<fl.length;i+=2)v0=Math.min(v0,(fl[i]*p.a+fl[i+1]*p.b)/p.s*sc);
        for(let i=0;i<fl.length;i+=2){const x=fl[i],y=fl[i+1];B.v(x,y,at(p,x,y),x*ux+y*uy,slope?(x*p.a+y*p.b)/p.s*sc-v0:-x*uy+y*ux,seed,slope?1:0,p.N,rm)}for(const t of cut(fl,ho))K.push(b+t)}
      for(let n=r.u();n--;){r.p();const ax=r.x/10,ay=r.y/10;r.p();const bx=r.x/10,by=r.y/10,p=P[r.u()-1],w=r.u(),q=w?P[w-1]:null,za=at(p,ax,ay),zb=at(p,bx,by);
        if(!q)wall(ax,ay,bx,by,base,base,za,zb,wc,1);
        else{const qa=at(q,ax,ay),qb=at(q,bx,by);if(Math.max(za-qa,zb-qb)>.06){const tall=Math.max(za-qa,zb-qb)>2.4;wall(ax,ay,bx,by,Math.min(qa,za),Math.min(qb,zb),za,zb,tall?wc:plain)}if(Math.max(qa-za,qb-zb)>.06){const tall=Math.max(qa-za,qb-zb)>2.4;wall(bx,by,ax,ay,Math.min(qb,zb),Math.min(qa,za),qb,qa,tall?wc:plain)}}}
    }
    // dormers, lift houses, chimneys
    for(let n=r.u();n--;){r.p();const x=r.x/10,y=r.y/10,hl=r.u()/10,hw=r.u()/10,z=Z(),z0=Z(),a=hl*hw*4;const h=z-z0;if(h<.3)continue;const old=steep>allA*.3;if(light&&!old&&a<30)continue;if(!old&&a<16)box(B,K,x,y,lx,ly,hl,hw,z0,z,rgbm(150,152,152,31),rgbm(136,139,140,32));else box(B,K,x,y,lx,ly,hl,hw,z0,z,a<4?rgbm(142,96,78,26):plain,a<4?rgbm(70,66,64,23):a<14&&!light?tile:flat)}
  }
  const fromFlat=(b0,rings)=>{const o=rings[0];let g=0,lo=1e9;for(let i=0;i<o.length;i+=2){const h=HG(o[i],o[i+1]);g+=h/(o.length/2);lo=Math.min(lo,h)}const f=B.f;for(let i=b0;i<B.n;i++){const k=i*9;if(f[k+2]<.01){if(f[k+4]===f[k+2])f[k+4]=lo-.6-g;f[k+2]=lo-.6}else f[k+2]+=g}};
  // a building that is replaced is read like the others and then taken away again, so everything after it stays the same
  let undo=null;const takeBack=()=>{if(!undo)return;B.n=undo.b;K.length=undo.k;seg.length=undo.s;ras.set(undo.ras);rf.set(undo.rf);undo=null};
  for(let n=r.u();n--;){
    takeBack();const st=r.c(),roof=r.c(),wi=r.c(),ri=r.c(),e=r.u()/10,mh=r.u()/10,rh=r.u()/10,rings=[];
    for(let q=r.u();q--;)rings.push(ring());
    if(EXTRA.length&&replaced(rings[0],ox,oy)||gone(rings[0],ox,oy))undo={b:B.n,k:K.length,s:seg.length,ras:ras.slice(),rf:rf.slice()};
    let sk=[],faces=[],dir=255;
    if(roof===5){const h=home(rings[0],ti,tj,ox,oy),n0=B.n,k0=K.length;measured(st,wi,ri,mh,rings);if(h){if(h.keep)adapt(B,K,h,n0,k0,ox,oy);else{B.n=n0;K.length=k0}if(h.parts)custom(B,K,h,ox,oy,{M,I,seg})}continue}
    if(roof===1){for(let q=r.u();q--;){r.p();sk.push([r.x/10,r.y/10,r.u()/10])}let tot=0;for(const q of rings)tot+=q.length/2;for(let i=0;i<tot;i++){const c=r.u(),f=[];for(let q=c>>1;q--;)f.push(r.u());faces.push([f,c&1])}}
    else if(roof===2)dir=r.c();
    const o=rings[0],ar=Math.abs(area(o)),seed=rand(),wc=pal(wi,st===7?0:st),canopy=st===7;
    fill(rf,rings,1);if(mh<3){fill(ras,rings,canopy?202:200)}
    let zt=()=>e,sx=0,sy=0,s0=0,s1=1,sNorm=UP;
    let lx=1,ly=0,lb=0;for(let i=0,k=o.length,j=k-2;i<k;j=i,i+=2){const dx=o[i]-o[j],dy=o[i+1]-o[j+1],l=dx*dx+dy*dy;if(l>lb){lb=l;const q=Math.sqrt(l);lx=dx/q;ly=dy/q}}
    if(roof===2){
      if(dir<255){const a=dir*2*Math.PI/180;sx=Math.sin(a);sy=Math.cos(a)}else{sx=-ly;sy=lx}
      s0=1e9;s1=-1e9;for(let i=0;i<o.length;i+=2){const d=o[i]*sx+o[i+1]*sy;s0=Math.min(s0,d);s1=Math.max(s1,d)}
      zt=(x,y)=>e+rh*(1-(x*sx+y*sy-s0)/(s1-s0));const g=rh/(s1-s0),l=Math.hypot(g,1);sNorm=nrm(sx*g/l,sy*g/l,1/l);
    }
    const vb0=B.n;
    // walls, ring by ring
    const par=roof===0&&ar>60&&!canopy&&st!==8&&e-mh>2.6?.45:0;
    let run=0;
    for(const q of rings)for(let i=0,k=q.length;i<k;i+=2){
      const ax=q[i],ay=q[i+1],bx=q[(i+2)%k],by=q[(i+3)%k],l=Math.hypot(bx-ax,by-ay);if(l<.02)continue;
      const za=zt(ax,ay)+par,zb=zt(bx,by)+par,N=nrm((by-ay)/l,-(bx-ax)/l,0),z0=canopy?e-.5:mh;
      if(za-z0>.05||zb-z0>.05)quad(K,B.v(ax,ay,z0,run,z0,-1-seed,e,N,wc),B.v(bx,by,z0,run+l,z0,-1-seed,e,N,wc),B.v(bx,by,zb,run+l,zb,-1-seed,e,N,wc),B.v(ax,ay,za,run,za,-1-seed,e,N,wc));
      run+=l;if(mh<2.5&&!canopy&&e>1)seg.push(ax,ay,bx,by);
    }
    const c=PAL[ri],warm=c[0]>c[2]*1.35;
    if(roof===1){
      const rm=pal(ri,warm?20:seed<.45?20:21),V=[];for(const q of rings)for(let i=0;i<q.length;i+=2)V.push([q[i],q[i+1],0]);
      let b0=0,f=0;
      for(const q of rings){const k=q.length/2;for(let i=0;i<k;i++,f++){
        const a=V[b0+i],b=V[b0+(i+1)%k],[ix,gb]=faces[f],l=Math.hypot(b[0]-a[0],b[1]-a[1])||.01,dx=(b[0]-a[0])/l,dy=(b[1]-a[1])/l;
        if(gb){const t=sk[ix[0]],N=nrm(dy,-dx,0),u=(t[0]-a[0])*dx+(t[1]-a[1])*dy;K.push(B.v(a[0],a[1],e,0,e,seed,e,N,wc),B.v(b[0],b[1],e,l,e,seed,e,N,wc),B.v(t[0],t[1],e+t[2],u,e+t[2],seed,e,N,wc));continue}
        const F=[[a[0],a[1],0],[b[0],b[1],0],...ix.map(z=>sk[z])];let md=.01,mz=0;
        for(const t of F){const d=-(t[0]-a[0])*dy+(t[1]-a[1])*dx;if(d>md){md=d;mz=t[2]}}
        const s=Math.hypot(md,mz),N=nrm(dy*mz/s,-dx*mz/s,md/s),sc=s/md;
        const id=F.map(t=>B.v(t[0],t[1],e+t[2],(t[0]-a[0])*dx+(t[1]-a[1])*dy,(-(t[0]-a[0])*dy+(t[1]-a[1])*dx)*sc,seed,sk.length?1:0,N,rm));
        if(id.length===3)K.push(...id);else{const fl=[];for(const t of F)fl.push(t[0],t[1]);for(const z of cut(fl))K.push(id[z])}
      }b0+=k}
      if(ar>55&&sk.length&&st<6){ // chimneys on the ridge
        const nch=ar>260?2+(seed*4|0):1;for(let q=0;q<nch;q++){const t=sk[(seed*977+q*3|0)%sk.length];if(t[2]<rh*.6)continue;box(B,K,t[0]+(seed-.5),t[1]+(seed-.5),lx,ly,ar>260?.9:.45,.4,e+t[2]-.8,e+t[2]+(ar>260?1.5:1),rgbm(142,96,78,26),rgbm(70,66,64,23))}
      }
    }else if(roof===2){
      const fl=[],ho=[];for(const q of rings){if(q!==o)ho.push(fl.length/2);for(const v of q)fl.push(v)}
      const b=B.n,mm=c[0]>225?30:22;for(let i=0;i<fl.length;i+=2)B.v(fl[i],fl[i+1],zt(fl[i],fl[i+1]),fl[i]*lx+fl[i+1]*ly,-fl[i]*ly+fl[i+1]*lx,seed,0,sNorm,pal(ri,mm));for(const t of cut(fl,ho))K.push(b+t);
    }else if(roof===3||roof===4){
      let cx=0,cy=0;const k=o.length/2;for(let i=0;i<k;i++){cx+=o[i*2]/k;cy+=o[i*2+1]/k}
      const st=roof===3?1:5,rm=pal(ri,21);
      for(let i=0;i<k;i++){const ax=o[i*2],ay=o[i*2+1],bx=o[(i*2+2)%(k*2)],by=o[(i*2+3)%(k*2)],l=Math.hypot(bx-ax,by-ay)||.01,ux=(by-ay)/l,uy=-(bx-ax)/l,d=Math.abs((cx-ax)*ux+(cy-ay)*uy)||1;
        for(let s=0;s<st;s++){const A=s/st*Math.PI/2,Z=(s+1)/st*Math.PI/2,f0=roof===3?1:Math.cos(A),f1=roof===3?0:Math.cos(Z),h0=roof===3?0:Math.sin(A)*rh,h1=roof===3?rh:Math.sin(Z)*rh,g=(h1-h0)/((f0-f1)*d+.001),q=Math.hypot(g,1),N=nrm(ux*g/q,uy*g/q,1/q),V=(x,y,f,z,u,v)=>B.v(cx+(x-cx)*f,cy+(y-cy)*f,e+z,u,v,seed,1,N,rm);
          quad(K,V(ax,ay,f0,h0,0,h0),V(bx,by,f0,h0,l,h0),V(bx,by,f1,h1,l,h1),V(ax,ay,f1,h1,0,h1))}}
    }else{
      const mm=st===8?24:c[0]>225?30:22,rm=pal(ri,mm);let q0=rings;
      if(par){ // parapet with an inset roof deck
        const ins=rings.map(q=>{const k=q.length,z=[];for(let i=0;i<k;i+=2){const ax=q[(i-2+k)%k],ay=q[(i-1+k)%k],bx=q[i],by=q[i+1],cx=q[(i+2)%k],cy=q[(i+3)%k];let ux=bx-ax,uy=by-ay,vx=cx-bx,vy=cy-by,l=Math.hypot(ux,uy)||1;ux/=l;uy/=l;l=Math.hypot(vx,vy)||1;vx/=l;vy/=l;let nx=-(uy+vy),ny=ux+vx;l=Math.hypot(nx,ny);if(l<.3){z.push(bx,by);continue}nx/=l;ny/=l;const d=.35/Math.max(.45,nx*-uy+ny*ux);z.push(bx+nx*d,by+ny*d)}return z});
        rings.forEach((q,w)=>{const p=ins[w],k=q.length,cc=pal(wi,23);for(let i=0;i<k;i+=2){const j=(i+2)%k,l=Math.hypot(q[j]-q[i],q[j+1]-q[i+1])||.01,N=nrm(-(q[j+1]-q[i+1])/l,(q[j]-q[i])/l,0),z=e+par;
          quad(K,B.v(q[i],q[i+1],z,q[i],q[i+1],0,1,UP,cc),B.v(q[j],q[j+1],z,q[j],q[j+1],0,1,UP,cc),B.v(p[j],p[j+1],z,p[j],p[j+1],0,1,UP,cc),B.v(p[i],p[i+1],z,p[i],p[i+1],0,1,UP,cc));
          quad(K,B.v(p[j],p[j+1],e,l,0,0,1,N,cc),B.v(p[i],p[i+1],e,0,0,0,1,N,cc),B.v(p[i],p[i+1],z,0,par,0,1,N,cc),B.v(p[j],p[j+1],z,l,par,0,1,N,cc))}});
        q0=ins;
      }
      const fl=[],ho=[];for(const q of q0){if(q!==q0[0])ho.push(fl.length/2);for(const v of q)fl.push(v)}
      const b=B.n;for(let i=0;i<fl.length;i+=2)B.v(fl[i],fl[i+1],e,fl[i]*lx+fl[i+1]*ly,-fl[i]*ly+fl[i+1]*lx,seed,0,UP,rm);for(const t of cut(fl,ho))K.push(b+t);
      if(ar>170&&mm===22&&!canopy&&e-mh>2.6){ // plant rooms, ventilation, skylights
        let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(let i=0;i<o.length;i+=2){x0=Math.min(x0,o[i]);x1=Math.max(x1,o[i]);y0=Math.min(y0,o[i+1]);y1=Math.max(y1,o[i+1])}
        const nb=Math.min(14,2+ar/190|0),done=[];
        for(let q=0,tr=0;q<nb&&tr<nb*5;tr++){
          const big=q===0&&ar>350,hl=big?2.4+rand()*2.4:.6+rand()*1.3,hw=big?1.8+rand()*1.4:.5+rand()*.7,cx=x0+rand()*(x1-x0),cy=y0+rand()*(y1-y0),g=1.4;
          const ok=[[-1,-1],[1,-1],[1,1],[-1,1]].every(([a,b])=>{const X=cx+lx*(hl+g)*a-ly*(hw+g)*b,Y=cy+ly*(hl+g)*a+lx*(hw+g)*b;return inRing(o,X,Y)&&!rings.slice(1).some(h=>inRing(h,X,Y))})&&done.every(d=>Math.hypot(d[0]-cx,d[1]-cy)>d[2]+hl+.8);
          if(!ok)continue;q++;done.push([cx,cy,hl]);const t=rand();
          if(big)box(B,K,cx,cy,lx,ly,hl,hw,e,e+2.6,pal(wi,23),pal(ri,22));
          else if(t<.3)box(B,K,cx,cy,lx,ly,hl*.8,hw*1.1,e,e+.35,rgbm(200,205,205,23),rgbm(110,140,155,24));
          else{box(B,K,cx,cy,lx,ly,hl,hw,e,e+.7+rand()*.8,rgbm(168,172,174,25));if(t>.75)box(B,K,cx+lx*(hl+1),cy+ly*(hl+1),lx,ly,1,.22,e+.2,e+.6,rgbm(186,190,192,25))}
        }
      }
    }
    fromFlat(vb0,rings);
  }
  takeBack();const mine=EXTRA.filter(h=>Math.floor((h.origin[0]-X0)/TS)===ti&&Math.floor((h.origin[1]-Y0)/TS)===tj),own=[];
  for(const h of mine)drawExtra(h,{ox,oy,M,I,B,K,HG,seg,ras,rf,cars:own});
  // ---- paths, walls, fences, streams
  const lift=q=>{const a=Float32Array.from(q),h=[];for(let i=0;i<a.length;i+=3){const g=HG(a[i],a[i+1]);h.push(g);a[i+2]+=g}return[a,h]};
  r.reset();const walkPaths=[],decks=[];
  const pave=(p,hw,code=205)=>{for(let i=3;i<p.length;i+=3){const L=Math.hypot(p[i]-p[i-3],p[i+1]-p[i-2])||.1;for(let s=0;s<=L;s+=1)for(const o of hw>1.5?[-1,0,1]:[0]){const x=p[i-3]+(p[i]-p[i-3])*s/L-(p[i+1]-p[i-2])/L*o*hw*.6,y=p[i-2]+(p[i+1]-p[i-2])*s/L+(p[i]-p[i-3])/L*o*hw*.6,X=x/2|0,Y=y/2|0;if(X>=0&&Y>=0&&X<N2&&Y<N2&&ras[Y*N2+X]<200)ras[Y*N2+X]=code}}};
  for(let n=r.u();n--;){
    const ty=r.c(),w=r.u()/10,fl=r.c(),c=r.u(),p=[];for(let i=0;i<c;i++){r.p();p.push(r.x/10,r.y/10,fl&2?r.u()/10:0)}
    if(ty>=6&&ty<=9){
      const h=[1.1,1.15,1.35,4.5][ty-6],cc=[rgbm(150,146,136,28),rgbm(96,84,70,27),rgbm(70,98,48,29),rgbm(140,134,124,28)][ty-6];
      for(let i=3;i<p.length;i+=3){const dx=p[i]-p[i-3],dy=p[i+1]-p[i-2],l=Math.hypot(dx,dy);if(l<.2||HOMES.some(q=>q.bar&&q.bar.some(z=>Math.hypot(z[0]-ox-p[i]+dx/2,z[1]-oy-p[i+1]+dy/2)<z[2])))continue;const ns=Math.max(1,Math.ceil(l/5));for(let q=0;q<ns;q++){const x0=p[i-3]+dx*q/ns,y0=p[i-2]+dy*q/ns,x1=p[i-3]+dx*(q+1)/ns,y1=p[i-2]+dy*(q+1)/ns,ex=dx/l,ey=dy/l,mx=-ey*w/2,my=ex*w/2,za=HG(x0,y0),zb=HG(x1,y1),N=nrm(-ey,ex,0),N2=nrm(ey,-ex,0),L=l/ns;for(const sg of[1,-1]){const X=mx*sg,Y=my*sg,n_=sg>0?N:N2,a=[x0+X,y0+Y,za,0],b=[x1+X,y1+Y,zb,L],[s_,t_]=sg>0?[b,a]:[a,b];quad(K,B.v(s_[0],s_[1],s_[2]-.5,s_[3],0,0,1,n_,cc),B.v(t_[0],t_[1],t_[2]-.5,t_[3],0,0,1,n_,cc),B.v(t_[0],t_[1],t_[2]+h,t_[3],h,0,1,n_,cc),B.v(s_[0],s_[1],s_[2]+h,s_[3],h,0,1,n_,cc))}quad(K,B.v(x0-mx,y0-my,za+h,x0,y0,0,1,UP,cc),B.v(x1-mx,y1-my,zb+h,x1,y1,0,1,UP,cc),B.v(x1+mx,y1+my,zb+h,x1,y1,0,1,UP,cc),B.v(x0+mx,y0+my,za+h,x0,y0,0,1,UP,cc))}if(ty===9)seg.push(p[i-3],p[i-2],p[i],p[i+1])}
      continue;
    }
    const m=[23,6,24,25,26,9,0,0,0,0,20,3][ty],cc=rgbm(0,0,0,m);
    if(fl&1){let L=0;const S=[0];for(let i=3;i<p.length;i+=3){L+=Math.hypot(p[i]-p[i-3],p[i+1]-p[i-2]);S.push(L)}
      let q=[];const H=L>28?4.9:.35,sl=L>28?Math.max(.12,2*H/L*1.6):.2;for(let s=0;s<=L;s+=Math.min(4,L/2)){let j=1;while(j<S.length-1&&S[j]<s)j++;const t=(s-S[j-1])/((S[j]-S[j-1])||1);q.push(p[j*3-3]+(p[j*3]-p[j*3-3])*t,p[j*3-2]+(p[j*3+1]-p[j*3-2])*t,Math.min(H,s*sl,(L-s)*sl))}
      if(fl&2)q=p;const[qa,hb]=lift(q);band(M,J[0],qa,w/2,cc,0,0,.05,false);sides(M,J[0],qa,w/2,false,Math.max(...q.filter((_,i)=>i%3===2))>1,rgbm(150,146,140,22),hb);walkPaths.push(q);decks.push({w:w/2,p:new Float32Array(q)})}
    else{band(M,I[1],p,w/2,cc,0,0,0,ty<4||ty===5);if(ty<4)walkPaths.push(p);if(ty<5)pave(p,w/2,ty===4?206:205)}
    if(ty===10)for(let i=3;i<p.length;i+=3){const L=Math.hypot(p[i]-p[i-3],p[i+1]-p[i-2]);for(let s=0;s<=L;s+=1){const x=(p[i-3]+(p[i]-p[i-3])*s/L)/2|0,y=(p[i-2]+(p[i+1]-p[i-2])*s/L)/2|0;if(x>=0&&y>=0&&x<N2&&y<N2)ras[y*N2+x]=20}}
  }
  r.reset();for(let n=r.u();n--;){r.p();const c=r.c(),k=c&7;trees.push([r.x/10,r.y/10,c&8?r.u()/20:k?4.4+rand()*2.6:3+rand()*2.4,k])}
  r.reset();for(let n=r.u();n--;){r.p();lamps.push([r.x/10,r.y/10,0,rand()*6.28])}
  const mapped=lamps.length;
  // ---- streets
  const ES=(byTile[ti+','+tj]||[]).map(i=>R.E[i]).sort((a,b)=>(b.k>10?-1:b.k)-(a.k>10?-1:a.k));
  const loc=e=>{const q=new Float32Array(e.p);for(let i=0;i<q.length;i+=3){q[i]-=ox;q[i+1]-=oy}return q};
  const stamp=(q,hw,m)=>{for(let i=3;i<q.length;i+=3){const L=Math.hypot(q[i]-q[i-3],q[i+1]-q[i-2]);for(let s=0;s<=L;s+=1.5){const x=q[i-3]+(q[i]-q[i-3])*s/L,y=q[i-2]+(q[i+1]-q[i-2])*s/L;for(let a=-hw;a<=hw;a+=1.5)for(let b=-hw;b<=hw;b+=1.5){const X=(x+a)/2|0,Y=(y+b)/2|0;if(X>=0&&Y>=0&&X<N2&&Y<N2)ras[Y*N2+X]=m}}}};
  const LQ=[];
  // the red lane runs on through a junction where the street has the right of way
  const through=(e,n)=>R.nf[n]&1||!(R.nr[n]>0)?0:(NE.get(n)||[]).every(f=>f===e||f.n&&f.n===e.n||f.k>e.k)?1:0;
  // paths for bikes only, and red ones: laid under the streets
  for(const[f,w,p]of CP.get(ti+','+tj)||[]){const q=p.map((v,i)=>i%3===0?v-ox:i%3===1?v-oy:v);band(M,I[2],q,w/20,rgbm(f,0,0,36),0,0,0,false)}
  const sign=(q,e,s,o,d,wide)=>{const p=at(e,q,s),c=rgbm(0,0,0,35),x=p[0]-p[4]*o,y=p[1]+p[3]*o;quad(D_,...[[-.75,-.95],[.75,-.95],[.75,3.1],[-.75,3.1]].map(([u,v])=>M.v(x+(p[3]*v+p[4]*u)*d,y+(p[4]*v-p[3]*u)*d,p[2]+DZ,u,v,0,0,UP,c)))};let D_,DZ=0;
  // trees and lamps that stood at the old kerb move out to the new one
  for(const e of ES){if(!(e.bl||e.br)||e.f&4)continue;const q=loc(e),h=e.w/2;let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(let i=0;i<q.length;i+=3){x0=Math.min(x0,q[i]-h);x1=Math.max(x1,q[i]+h);y0=Math.min(y0,q[i+1]-h);y1=Math.max(y1,q[i+1]+h)}
    for(const L of[trees,lamps])for(const t of L){if(t[0]<x0||t[0]>x1||t[1]<y0||t[1]>y1)continue;let b=null;for(let i=3;i<q.length;i+=3){const dx=q[i]-q[i-3],dy=q[i+1]-q[i-2],l=Math.hypot(dx,dy);if(l<.1)continue;const u=((t[0]-q[i-3])*dx+(t[1]-q[i-2])*dy)/l;if(u<0||u>l)continue;const o=((t[1]-q[i-2])*dx-(t[0]-q[i-3])*dy)/l;if(!b||Math.abs(o)<Math.abs(b[0]))b=[o,dx/l,dy/l]}
      if(!b)continue;const w=b[0]>0?e.bl:e.br,o=Math.abs(b[0]);if(!w||o>h+.35||o<h-w-.5)continue;const m=(h+.45-o)*Math.sign(b[0]);t[0]-=b[2]*m;t[1]+=b[1]*m;self.MOVED=(self.MOVED||0)+1}}
  // the bike lanes themselves, under crossings and rails
  const part=(q,c,a,b)=>{const o=[],L=c[c.length-1],n=c.length,P=s=>{let j=1;while(j<n-1&&c[j]<s)j++;const t=(s-c[j-1])/((c[j]-c[j-1])||1);for(let k=0;k<3;k++)o.push(q[j*3-3+k]+(q[j*3+k]-q[j*3-3+k])*t)};P(a);for(let i=1;i<n-1;i++)if(c[i]>a+.1&&c[i]<b-.1)o.push(q[i*3],q[i*3+1],q[i*3+2]);P(b);return o};
  for(const e of ES){if(!(e.bl||e.br)||e.f&4||e.L<1)continue;let q=loc(e);const up=e.up&&q.some((v,i)=>i%3===2&&v>.3),hw=e.w/2,A=through(e,e.a)||R.nr[e.a]<0?0:R.nr[e.a],B=through(e,e.b)||R.nr[e.b]<0?0:R.nr[e.b];if(e.L-A-B<1.5)continue;if(up)q=lift(q)[0];q=part(q,e.c,A,e.L-B);
    for(const l of[1,0]){const w=l?e.bl:e.br;if(!w)continue;const lo=hw-w-.1,hi=hw-(e.s?.16:.05);band(M,up?J[2]:I[3],q,(hi-lo)/2,rgbm(l|(e.cy>>(l?6:7)&1)<<1|(e.cy>>(l?8:9)&1?0:4),0,0,37),0,0,up?.12:0,false,(lo+hi)/2*(l?1:-1))}}
  for(const e of ES){
    if(e.f&4||e.L<.1)continue;
    let q=loc(e);const hw=e.w/2,ra=e.k<7?R.nr[e.a]:0,rb=e.k<7?R.nr[e.b]:0;let up=false;if(e.up)for(let i=2;i<q.length;i+=3)if(q[i]>.3)up=true;
    const W=up?J[0]:I[1],A=up?J[1]:I[2],D=up?J[2]:I[3],d1=up?.06:0,d2=up?.10:(10-Math.min(10,e.k))*.0025+(e.i%12)*.0002,d3=up?.14:0,q0=q;let hb=null;if(up){const v=lift(q);q=v[0];hb=v[1]}
    if(e.k<=10){
      const m=e.f&32||e.k===10?6:e.f&16&&!e.bl&&!e.br?5:e.k===8?3:4,y=e.cy||0,c=rgbm(e.k|(y&7)<<4,Math.min(15,e.l)|(e.f&1)<<4|(y>>3&7)<<5,e.s?1:0,m);
      if(e.s)band(M,W,q,hw+e.s,rgbm(0,0,0,3),ra,rb,d1,!up);
      if(up){sides(M,J[0],q,hw+e.s+.3,!(e.f&2),e.f&2,rgbm(0,0,0,22),hb,edgeOf(e.i));if(!e.s)band(M,W,q,hw+.35,rgbm(0,0,0,22),0,0,d1,false)}
      band(M,A,q,hw,c,ra,rb,d2);
      if(!up)stamp(q,hw+e.s,e.s?204:201);
      if(e.k<7)for(const z of e.cr){
        const i=z*3,a=Math.max(0,i-3),b=Math.min(q.length-3,i+3);let dx=q[b]-q[a],dy=q[b+1]-q[a+1];const l=Math.hypot(dx,dy)||1;dx/=l;dy/=l;
        const s=z===0?2.2:i===q.length-3?-2.2:0,X=q[i]+dx*s*0,Y=q[i+1]+dy*s*0,Z=q[i+2]+d3,c=rgbm(0,0,0,30);
        quad(D,...[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>M.v(X+dx*1.7*u-dy*(hw-.2)*v,Y+dy*1.7*u+dx*(hw-.2)*v,Z,(hw-.2)*v,1.7*u,0,hw,UP,c)));
      }
      if(e.cy){D_=D;DZ=d3;for(const l of[1,0]){const wd=l?e.bl:e.br,sh=e.cy>>(l?12:13)&1;if(!wd&&!sh||e.L<17)continue;
        let d=l&&!(e.f&1)?-1:1;if(e.cy>>(l?10:11)&1)d=e.f&1?-1:-d;const car=e.w-(e.bl||0)-(e.br||0),o=wd?(hw-wd/2)*(l?1:-1):((e.br||0)-(e.bl||0))/2+(e.f&1?0:car/4*(l?1:-1));
        const a=Math.max(ra,0)+3,b=e.L-Math.max(rb,0)-3,n=b-a<9?0:b-a<34?1:Math.ceil((b-a)/(sh?70:48))+1;
        for(let i=0;i<n;i++){const s=n===1?(a+b)/2:a+2+(b-a-4)*i/(n-1);if(n===1&&rnd(e.i*5+l)<.4||e.cr.some(z=>Math.abs(e.c[z]-s)<5))continue;sign(q,e,s,o,d)}}}
      // street lamps along ordinary streets, and parked cars where kerb space allows
      if(e.k<7&&e.L>18){const gap=e.k<2?42:34;for(let s=gap/2,sd=e.i&1?1:-1;s<e.L-4;s+=gap,sd=e.w>9?-sd:sd)LQ.push([e,q0,s,sd*(hw+(e.s?.5:.9))])}
      {const pk=up?0:parkSides(e);
        for(const sd of[1,-1]){if(!(pk&(sd>0?1:2)))continue;
          for(let s=Math.max(ra,0)+6;s<e.L-Math.max(rb,0)-6;s+=5.9){if(rnd(e.i*31+s*13|0)<.36||e.cr.some(z=>Math.abs(e.c[z]-s)<7))continue;const p=at(e,q0,s);cars.push([p[0]-p[4]*sd*(hw-1.05),p[1]+p[3]*sd*(hw-1.05),p[2],Math.atan2(p[4],p[3])+(rand()<.3?Math.PI:0)+(rand()-.5)*.03,rand()<.1?2:rand()<.4?1:0,rand()])}}
      }
    }else{
      if(e.k>11){band(M,W,q,1.9,rgbm(0,0,0,12),0,0,d1);if(up)sides(M,J[0],q,2.1,!(e.f&2),e.f&2,rgbm(0,0,0,22),hb,edgeOf(e.i));band(M,D,q,1.35,rgbm(0,0,0,32),0,0,d3-.02,false);if(!up)stamp(q,1.9,203)}
      else{band(M,D,q,1.1,rgbm(0,0,0,31),0,0,d3,false);if(!up){for(let i=0;i<q.length;i+=3){const X=q[i]/2|0,Y=q[i+1]/2|0;if(X>=0&&Y>=0&&X<N2&&Y<N2&&ras[Y*N2+X]!==201)ras[Y*N2+X]=203}}else if(q0.some((v,i)=>i%3===2&&v>.5))band(M,W,q,1.6,rgbm(0,0,0,22),0,0,.01,false)}
    }
  }
  function at(e,q,s){let j=1;const c=e.c;while(j<c.length-1&&c[j]<s)j++;const t=(s-c[j-1])/((c[j]-c[j-1])||1),a=j*3-3,b=j*3,l=c[j]-c[j-1]||1;return[q[a]+(q[b]-q[a])*t,q[a+1]+(q[b+1]-q[a+1])*t,q[a+2]+(q[b+2]-q[a+2])*t,(q[b]-q[a])/l,(q[b+1]-q[a+1])/l]}
  {const g=new Set();for(let i=0;i<mapped;i++)g.add((lamps[i][0]/30|0)+','+(lamps[i][1]/30|0));
  for(const[e,q,s,o]of LQ){const p=at(e,q,s),x=p[0]-p[4]*o,y=p[1]+p[3]*o;if(g.has((x/30|0)+','+(y/30|0)))continue;const X=x/2|0,Y=y/2|0;if(X>=0&&Y>=0&&X<N2&&Y<N2&&ras[Y*N2+X]===200)continue;lamps.push([x,y,p[2],Math.atan2(-p[3]*o,p[4]*o)])}}
  // ---- parking lots
  for(const o of parks){
    const ar=Math.abs(area(o));if(ar<90)continue;let lx=1,ly=0,lb=0,x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;
    for(let i=0,k=o.length,j=k-2;i<k;j=i,i+=2){const dx=o[i]-o[j],dy=o[i+1]-o[j+1],l=dx*dx+dy*dy;if(l>lb){lb=l;const q=Math.sqrt(l);lx=dx/q;ly=dy/q}}
    for(let i=0;i<o.length;i+=2){const a=o[i]*lx+o[i+1]*ly,b=-o[i]*ly+o[i+1]*lx;x0=Math.min(x0,a);x1=Math.max(x1,a);y0=Math.min(y0,b);y1=Math.max(y1,b)}
    let row=0;for(let b=y0+2.7;b<y1-2.2;b+=row++%2?5.1:10.6)for(let a=x0+1.5;a<x1-1.2;a+=2.6){
      const X=a*lx-b*ly,Y=a*ly+b*lx,ok=[[-1,-2.4],[1,-2.4],[1,2.4],[-1,2.4]].every(([u,v])=>inRing(o,X+lx*u-ly*v,Y+ly*u+lx*v));if(!ok)continue;
      const gx=X/2|0,gy=Y/2|0;if(gx<0||gy<0||gx>=N2||gy>=N2||ras[gy*N2+gx]!==16)continue;
      for(const u of[-1.3,1.3]){const c=rgbm(0,0,0,34);quad(I[3],...[[-.05,-2.4],[.05,-2.4],[.05,2.4],[-.05,2.4]].map(([p,v])=>M.v(X+lx*(u+p)-ly*v,Y+ly*(u+p)+lx*v,0,0,0,0,0,UP,c)))}
      if(rand()<.58)cars.push([X,Y,0,Math.atan2(lx,-ly)+(rand()<.5?Math.PI:0),rand()<.12?2:rand()<.45?1:0,rand()]);
    }
  }
  // ---- woodland and garden planting (not individually mapped in OSM)
  const free=(x,y,d)=>{for(const[a,b]of[[0,0],[d,0],[-d,0],[0,d],[0,-d]]){const X=(x+a)/2|0,Y=(y+b)/2|0;if(X<0||Y<0||X>=N2||Y>=N2)return false;const m=ras[Y*N2+X];if(m>=200||(m>2&&m!==14&&m!==17&&m!==13)||m===undefined)return false}return true};
  const occ=new Set(trees.map(t=>(t[0]/6|0)+','+(t[1]/6|0)));
  for(let y=3;y<1000;y+=6.5)for(let x=3;x<1000;x+=6.5){
    const X=x+(rand()-.5)*5.5,Y=y+(rand()-.5)*5.5,gx=X/2|0,gy=Y/2|0;if(gx<0||gy<0||gx>=N2||gy>=N2)continue;const m=ras[gy*N2+gx],t=rand();
    if(m===2){if(t<.8&&free(X,Y,1.6)&&!occ.has((X/6|0)+','+(Y/6|0))){const c=rnd((X/70|0)*31+(Y/70|0)*77+sd)<(Math.hypot(ox+X+300,oy+Y-1200)<4200?.07:.68)?1:0;trees.push([X,Y,c?3.6+rand()*3.2:3+rand()*2.6,rand()<.15?1-c:c])}}
    else if(m===14){if(t<.45&&free(X,Y,1))trees.push([X,Y,1.2+rand()*1.3,2])}
    else if(m===1){if(t<.17&&free(X,Y,2.6)&&!occ.has((X/6|0)+','+(Y/6|0)))trees.push([X,Y,t<.06?2.4+rand()*2.4:1+rand(),t<.012?1:t<.06?0:2])}
    else if(m===17&&t<.05)trees.push([X,Y,1.5+rand(),2]);
  }
  // sort instances into 4x4 chunks for culling
  const chunk=(L,k)=>{const b=Array.from({length:16},()=>[]);for(const t of L)b[Math.min(3,Math.max(0,t[1]/250|0))*4+Math.min(3,Math.max(0,t[0]/250|0))].push(t);const f=new Float32Array(L.length*k),o=[0];let i=0;for(const c of b){for(const t of c){f.set(t,i);i+=k}o.push(i/k)}return[f,o]};
  for(const t of trees)t[3]+=rand()*.98;
  for(const h of EXTRA){const q=lotOf(h,ox,oy);for(let i=trees.length;i--;)if(inRing(q,trees[i][0],trees[i][1]))trees.splice(i,1)}
  cars.push(...own);
  // trees in 16 x 16 cells, twice: first those that are always drawn, then those left out of a dense wood seen from far above
  const TC=[[],[]].map(()=>Array.from({length:256},()=>[]));{const c=Array.from({length:256},()=>[]);for(const t of trees)c[Math.min(15,Math.max(0,t[1]/62.5|0))*16+Math.min(15,Math.max(0,t[0]/62.5|0))].push(t);c.forEach((L,q)=>{const d=L.length>22;for(const t of L){if(!d)TC[0][q].push(t);else if(rand()<.42){t[3]+=4;TC[0][q].push(t)}else TC[1][q].push(t)}})}
  const tf=new Float32Array(trees.length*4),to=new Uint32Array(514);{let n=0;TC.forEach((C,k)=>{C.forEach((L,q)=>{to[k*257+q]=n;for(const t of L){tf.set(t,n*4);n++}});to[k*257+256]=n})}
  const [cf,co]=chunk(cars,6),[lf,lo]=chunk(lamps,4);
  // where a street or path runs through a building there is an opening as wide as the street
  {const PS=[];for(let q=ti-1;q<=ti+1;q++)for(let w=tj-1;w<=tj+1;w++)for(const i of byTile[q+','+w]||[]){const e=R.E[i];if(e.f&4||e.k>8)continue;const p=e.p,n=p.length,h=e.w/2+.45;for(let k=3;k<n;k+=3){let ax=p[k-3]-ox,ay=p[k-2]-oy,bx=p[k]-ox,by=p[k+1]-oy;const l=Math.hypot(bx-ax,by-ay)||1,ux=(bx-ax)/l,uy=(by-ay)/l;if(k===3){ax-=ux*.8;ay-=uy*.8}if(k===n-3){bx+=ux*.8;by+=uy*.8}if(Math.max(ax,bx)<-5||Math.max(ay,by)<-5||Math.min(ax,bx)>1005||Math.min(ay,by)>1005)continue;PS.push([ax,ay,bx,by,h])}}
    const bk=new Map();PS.forEach((s,i)=>{for(let y=Math.floor(Math.min(s[1],s[3])/25);y<=Math.floor(Math.max(s[1],s[3])/25);y++)for(let x=Math.floor(Math.min(s[0],s[2])/25);x<=Math.floor(Math.max(s[0],s[2])/25);x++){const k=y*1000+x;let a=bk.get(k);if(!a)bk.set(k,a=[]);a.push(i)}});
    const out=[];for(let i=0;i<seg.length;i+=4){const x0=seg[i],y0=seg[i+1],dx=seg[i+2]-x0,dy=seg[i+3]-y0,L=Math.hypot(dx,dy);if(L<.01)continue;let cut=null;const seen=new Set();for(let y=Math.floor(Math.min(y0,y0+dy)/25);y<=Math.floor(Math.max(y0,y0+dy)/25);y++)for(let x=Math.floor(Math.min(x0,x0+dx)/25);x<=Math.floor(Math.max(x0,x0+dx)/25);x++)for(const j of bk.get(y*1000+x)||[]){if(seen.has(j))continue;seen.add(j);const s=PS[j],ex=s[2]-s[0],ey=s[3]-s[1],D=dx*ey-dy*ex,E=Math.hypot(ex,ey);const sn=Math.abs(D)/(L*E||1);if(sn<.3)continue;const u=((s[0]-x0)*ey-(s[1]-y0)*ex)/D,v=((s[0]-x0)*dy-(s[1]-y0)*dx)/D;if(v<0||v>1)continue;const r=s[4]/sn/L;if(u<-r||u>1+r)continue;(cut||(cut=[])).push([u-r,u+r])}
      if(!cut){out.push(seg[i],seg[i+1],seg[i+2],seg[i+3]);continue}cut.sort((a,b)=>a[0]-b[0]);let t=0;for(const[a,b]of cut){if(a>t+.02)out.push(x0+dx*t,y0+dy*t,x0+dx*a,y0+dy*a);t=Math.max(t,b)}if(t<.98)out.push(x0+dx*t,y0+dy*t,x0+dx,y0+dy)}
    seg.length=0;for(const v of out)seg.push(v)}
  // collision segments bucketed in 25 m cells
  const CN=40,cnt=new Uint32Array(CN*CN+1),ns=seg.length/4,each=(i,fn)=>{const a=seg[i*4],b=seg[i*4+1],c=seg[i*4+2],d=seg[i*4+3],k=v=>Math.max(0,Math.min(CN-1,v/25|0));for(let y=k(Math.min(b,d));y<=k(Math.max(b,d));y++)for(let x=k(Math.min(a,c));x<=k(Math.max(a,c));x++)fn(y*CN+x)};
  for(let i=0;i<ns;i++)each(i,c=>cnt[c+1]++);for(let i=0;i<CN*CN;i++)cnt[i+1]+=cnt[i];const li=new Uint32Array(cnt[CN*CN]),ps=cnt.slice();for(let i=0;i<ns;i++)each(i,c=>li[ps[c]++]=i);
  const N=new Mesh(Math.max(4000,M.n*4)),D0=[.0,.05,.085,.125].map((z,k)=>drape(M,I[k],N,ox,oy,z));
  // index lists in 16 x 16 cells of 125 m: [ground, water, 3 paint layers, foam, 3 deck layers], each with 257 offsets
  const cells=(L,V)=>{const o=Array.from({length:256},()=>[]),f=V.f;for(let i=0;i<L.length;i+=3){const a=L[i]*9,b=L[i+1]*9,c=L[i+2]*9,x=(f[a]+f[b]+f[c])/3,y=(f[a+1]+f[b+1]+f[c+1])/3;o[cellAt(x,y)].push(L[i],L[i+1],L[i+2])}return o};
  // open water comes in triangles up to a kilometre long: halve every edge over 64 m, so each piece stays near its own cell.
  // whether an edge is halved depends on that edge alone, so neighbours always meet
  const fine=L=>{const o=[],mid=new Map(),f=()=>M.f,far=(a,b)=>Math.hypot(f()[a*9]-f()[b*9],f()[a*9+1]-f()[b*9+1])>64,m=(a,b)=>{const k=a<b?a*4194304+b:b*4194304+a;let v=mid.get(k);if(v===undefined){const q=f(),i=a*9,j=b*9,h=n=>(q[i+n]+q[j+n])/2;v=M.v(h(0),h(1),h(2),h(3),h(4),h(5),h(6),M.u[i+7],M.u[i+8]);mid.set(k,v)}return v};
    const go=(a,b,c)=>{const x=far(a,b),y=far(b,c),z=far(c,a),n=x+y+z;if(!n){o.push(a,b,c);return}
      if(n===3){const p=m(a,b),q=m(b,c),r=m(c,a);go(a,p,r);go(p,b,q);go(r,q,c);go(p,q,r)}
      else if(n===1){if(x){const p=m(a,b);go(a,p,c);go(p,b,c)}else if(y)go(b,c,a);else go(c,a,b)}
      else if(!z){const p=m(a,b),q=m(b,c);go(p,b,q);go(a,p,q);go(a,q,c)}else if(!x)go(b,c,a);else go(c,a,b)};
    for(let i=0;i<L.length;i+=3)go(L[i],L[i+1],L[i+2]);return o};
  const mv=L=>L.map(i=>{const k=i*9,f=M.f;return N.v(f[k],f[k+1],f[k+2],f[k+3],f[k+4],f[k+5],f[k+6],M.u[k+7],M.u[k+8])}),all=[D0[0],cells(mv(fine(WI)),N),D0[1],D0[2],D0[3],cells(mv(fine(WS)),N),...J.map(L=>cells(mv(L),N))];
  const pack=A=>{let n=0;for(const L of A)for(const c of L)n+=c.length;const gi=new Uint32Array(n),go=new Uint32Array(A.length*257);let i=0;A.forEach((L,k)=>{L.forEach((c,q)=>{go[k*257+q]=i;gi.set(c,i);i+=c.length});go[k*257+256]=i});return[gi,go]};
  const[gi,go]=pack(all),[bi,bo]=pack([cells(K,B)]);
  let hz=0;const bf=B.out();for(let i=0;i<bf.length;i+=27){const z=bf[i+2]-HG(bf[i],bf[i+1]);if(z>hz)hz=z}
  const gf=N.out();const bb=[0,0,1000,1000];for(const f of[gf,bf])for(let i=0;i<f.length;i+=9){if(f[i]<bb[0])bb[0]=f[i];if(f[i]>bb[2])bb[2]=f[i];if(f[i+1]<bb[1])bb[1]=f[i+1];if(f[i+1]>bb[3])bb[3]=f[i+1]}
  const wp=walkPaths.filter(p=>p.length>3).map(p=>new Float32Array(p));
  const rb=new Uint8Array(N2*N2+7>>3);for(let i=0;i<rf.length;i++)if(rf[i])rb[i>>3]|=1<<(i&7);
  // how high the roofs are, in tenths of a metre above -20, for whoever comes from the air
  const top=new Uint16Array(N2*N2);for(let i=0;i<bi.length;i+=3){const a=bi[i]*9,b=bi[i+1]*9,c=bi[i+2]*9,x0=bf[a],y0=bf[a+1],x1=bf[b],y1=bf[b+1],x2=bf[c],y2=bf[c+1],D=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(Math.abs(D)<.02)continue;
    const p=Math.max(0,Math.ceil((Math.min(x0,x1,x2)-1)/2)),q=Math.min(N2-1,Math.floor((Math.max(x0,x1,x2)-1)/2)),u=Math.max(0,Math.ceil((Math.min(y0,y1,y2)-1)/2)),v=Math.min(N2-1,Math.floor((Math.max(y0,y1,y2)-1)/2));
    for(let j=u;j<=v;j++)for(let k=p;k<=q;k++){const X=k*2+1-x0,Y=j*2+1-y0,s=(X*(y2-y0)-(x2-x0)*Y)/D,t=((x1-x0)*Y-X*(y1-y0))/D;if(s<-.01||t<-.01||s+t>1.01)continue;const z=Math.round((bf[a+2]+(bf[b+2]-bf[a+2])*s+(bf[c+2]-bf[a+2])*t+20)*10);if(z>top[j*N2+k])top[j*N2+k]=z}}
  const o={top,rf:rb,ti,tj,gv:gf,gi,go,bv:bf,bi,bo,tf,to,cf,co,lf,lo,seg:new Float32Array(seg),sc:cnt,sl:li,ras,hz,bb,wp,decks};
  postMessage(o,[o.gv.buffer,gi.buffer,o.bv.buffer,o.bi.buffer,tf.buffer,cf.buffer,lf.buffer,o.seg.buffer,cnt.buffer,li.buffer,ras.buffer,rb.buffer,top.buffer]);
}
async function decode(d){try{
  const px=async b=>{const m=await createImageBitmap(b,{colorSpaceConversion:'none',premultiplyAlpha:'none'}),c=new OffscreenCanvas(m.width,m.height),x=c.getContext('2d',{willReadFrequently:true});x.drawImage(m,0,0);return[x.getImageData(0,0,m.width,m.height).data,m.width,m.height]};
  const o=split(await px(d.hb),await px(d.sb));postMessage({dec:d.dec,o},o.flatMap(t=>[t.h.buffer,t.w.buffer,t.s.buffer]))}catch(e){postMessage({dec:d.dec,err:String(e)})}}
onmessage=({data:d})=>{
  if(d.rough){RG=d.rough;return}
  if(d.homes){HOMES=d.homes;return}
  if(d.land){const k=d.land.j*32+d.land.i;if(d.land.h)HM.set(k,d.land);else HM.delete(k);blocks.delete(d.land.i+','+d.land.j);lk='';return}
  if(d.dec){decode(d);return} // pictures of heights and sky are unpacked here, away from the page
  if(d.extra){EXTRA=d.extra;return}
  if(d.roads){R=parseRoads(d.roads,d.cyc);NE.clear();for(const e of R.E)if(e.k<7)for(const n of[e.a,e.b]){let a=NE.get(n);if(!a)NE.set(n,a=[]);a.push(e)}
    // the paths are cut into pieces, one for each tile
    CP.clear();if(d.cyc)for(const[f,w,...p]of d.cyc.p){let x=0,y=0,k='',run=null;const P=[];for(let i=0;i<p.length;i+=2){x+=p[i]/10;y+=p[i+1]/10;P.push([x,y])}for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i],t=Math.floor(((a[0]+b[0])/2-d.grid[0])/d.grid[4])+','+Math.floor(((a[1]+b[1])/2-d.grid[1])/d.grid[4]);if(t!==k){k=t;run=[a[0],a[1],0];if(!CP.has(t))CP.set(t,[]);CP.get(t).push([f,w,run])}run.push(b[0],b[1],0)}}
    PAL=d.pal;G=d.grid;for(const e of R.E){const n=e.c.length>>1,m=e.c.length>2?n:0,a=m*3,x=e.c.length>2?e.p[a]:(e.p[0]+e.p[3])/2,y=e.c.length>2?e.p[a+1]:(e.p[1]+e.p[4])/2,k=Math.floor((x-G[0])/G[4])+','+Math.floor((y-G[1])/G[4]);(byTile[k]||(byTile[k]=[])).push(e.i)}return}
  try{build(d.ti,d.tj,d.text)}catch(e){postMessage({ti:d.ti,tj:d.tj,err:String(e&&e.stack||e)})}
};
