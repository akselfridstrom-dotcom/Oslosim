// Buildings drawn by hand, from data/extra.json. Runs in the tile workers, after worker.js has read the ordinary buildings.
// Each has its own axes: u along the street, v away from it, z above `level` (metres above sea). `u` in the file is the direction of the u axis.
let EXTRA=[];
const extraAxes=h=>{const l=Math.hypot(h.u[0],h.u[1]),a=h.u[0]/l,b=h.u[1]/l,s=h.flip?-1:1;return{a,b,s,at:(u,v)=>[h.origin[0]+a*u-b*s*v,h.origin[1]+b*u+a*s*v]}};
// is this ordinary building replaced by one of ours? Coordinates inside the tile
const replaced=(ring,ox,oy)=>EXTRA.some(h=>(h.hide||[]).some(([x,y])=>inRing(ring,x-ox,y-oy)));
const lotOf=(h,ox,oy)=>{const X=extraAxes(h);return h.lot.flatMap(([u,v])=>{const p=X.at(u,v);return[p[0]-ox,p[1]-oy]})};
const MATS={plain:23,stone:30,leaf:29,metal:31,neon:40,gold:41,pool:42,disco:43};

function drawExtra(h,{ox,oy,M,I,B,K,HG,seg,ras,rf,cars}){
  const X=extraAxes(h),L=h.level,P=(u,v)=>{const p=X.at(u,v);return[p[0]-ox,p[1]-oy]};
  const hex=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)),col=(c,m)=>rgbm(...hex(c||'#ffffff'),MATS[m]??MATS.plain);
  const dir=(u,v,z=0)=>nrm(X.a*u-X.b*X.s*v,X.b*u+X.a*X.s*v,z);
  const rect=([u0,v0,u1,v1])=>[[u0,v0],[u1,v0],[u1,v1],[u0,v1]],flat=q=>q.flatMap(p=>P(...p));
  const solid=q=>q.forEach((p,i)=>seg.push(...P(...p),...P(...q[(i+1)%q.length])));
  const bx=(u0,v0,u1,v1,z0,z1,c,t)=>box(B,K,...P((u0+u1)/2,(v0+v1)/2),X.a,X.b,Math.abs(u1-u0)/2,Math.abs(v1-v0)/2,z0,z1,c,t);
  // points of a line; {arc:[cu,cv,r,from,to]} in degrees stands for a run of points
  const line=q=>q.flatMap(p=>{if(!p.arc)return[p];const[x,y,r,a,b]=p.arc,n=Math.max(3,Math.ceil(Math.abs(b-a)/12));return Array.from({length:n+1},(_,i)=>{const t=(a+(b-a)*i/n)*Math.PI/180;return[x+Math.cos(t)*r,y+Math.sin(t)*r]})});
  // a round body: rings of [radius, z]
  const lathe=(u,v,rings,c,ru=1,rv=1,n=20)=>{for(let k=1;k<rings.length;k++){const[r0,z0]=rings[k-1],[r1,z1]=rings[k],l=Math.hypot(r0-r1,z1-z0)||1,nz=(r0-r1)/l,nh=(z1-z0)/l;
    for(let i=0;i<n;i++){const q=[i,i+1].map(j=>[Math.cos(j/n*2*Math.PI),Math.sin(j/n*2*Math.PI)]),V=([x,y],r,z)=>B.v(...P(u+x*r*ru,v+y*r*rv),z,x*r,y*r+z,0,1,dir(x*nh,y*nh,nz),c);quad(K,V(q[0],r0,z0),V(q[1],r0,z0),V(q[1],r1,z1),V(q[0],r1,z1))}}};
  const parts={
    // a storey with a facade in one of the city's own styles, see bld in gfx.js
    storey({r,z,wall,style=3,seed=.1,roof}){const q=rect(r),[z0,z1]=z,H=z1-z0,w=rgbm(...hex(wall),style),N=[[0,-1],[1,0],[0,1],[-1,0]];
      q.forEach((a,i)=>{const b=q[(i+1)%4],l=Math.hypot(b[0]-a[0],b[1]-a[1]),n=dir(...N[i]),V=(p,u,v)=>B.v(...P(...p),L+z0+v,u,v,-1-seed,H,n,w);quad(K,V(a,0,0),V(b,l,0),V(b,l,H),V(a,0,H))});
      quad(K,...q.map(p=>B.v(...P(...p),L+z1,p[0],p[1],0,1,UP,col(roof,'stone'))));fill(rf,[flat(q)],1);if(z0<2.5){solid(q);fill(ras,[flat(q)],200)}},
    box({r,z,c,m,top,hard}){bx(...r,L+z[0],L+z[1],col(c,m),top&&col(top,m));if(hard)solid(rect(r))},
    // a strip round the edge of a rectangle
    frame({r:[u0,v0,u1,v1],z,w,c,m}){const k=col(c,m),a=L+z[0],b=L+z[1];bx(u0-w,v0-w,u1+w,v0,a,b,k);bx(u0-w,v1,u1+w,v1+w,a,b,k);bx(u0-w,v0,u0,v1,a,b,k);bx(u1,v0,u1+w,v1,a,b,k)},
    round({at:[u,v],rings,c,m,stretch=[1,1],hard}){lathe(u,v,rings.map(([r,z])=>[r,L+z]),col(c,m),...stretch);if(hard){const r=Math.max(...rings.map(q=>q[0]));solid(Array.from({length:8},(_,i)=>[u+Math.cos(i*Math.PI/4)*r,v+Math.sin(i*Math.PI/4)*r]))}},
    ball({at:[u,v],r:[a,b,d],z,c,m}){lathe(u,v,Array.from({length:9},(_,i)=>{const t=(i/8-.5)*Math.PI;return[Math.cos(t),L+z+Math.sin(t)*d]}),col(c,m),a,b,16)},
    // a painted line: flat at height z, or standing on a wall at depth `wall`, where the points are [u, z]
    stroke({path,w,z=0,wall,face=-1,c,m}){const q=line(path),k=col(c,m),n=wall===undefined?UP:dir(0,face),V=(a,b)=>wall===undefined?B.v(...P(a,b),L+z,a,b,0,1,n,k):B.v(...P(a,wall),L+b,a,b,0,1,n,k);let p0,p1;
      q.forEach((p,i)=>{const a=q[Math.max(0,i-1)],b=q[Math.min(q.length-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,x=-(b[1]-a[1])/l*w/2,y=(b[0]-a[0])/l*w/2,s=V(p[0]+x,p[1]+y),t=V(p[0]-x,p[1]-y);if(i)quad(K,p0,s,t,p1);p0=s;p1=t})},
    // garden wall that follows the ground, with a cap
    fence({path,h:H=1.6,w=.3,c,cap}){for(let i=1;i<path.length;i++){const[a,b]=[path[i-1],path[i]],l=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.ceil(l/3),al=Math.abs(b[0]-a[0])>Math.abs(b[1]-a[1]),e=w/2;
      for(let k=0;k<n;k++){const p=[0,1].map(j=>[a[0]+(b[0]-a[0])*(k+j)/n,a[1]+(b[1]-a[1])*(k+j)/n]),g=p.map(q=>HG(...P(...q))),top=Math.max(...g)+H,u0=Math.min(p[0][0],p[1][0])-(al?0:e),u1=Math.max(p[0][0],p[1][0])+(al?0:e),v0=Math.min(p[0][1],p[1][1])-(al?e:0),v1=Math.max(p[0][1],p[1][1])+(al?e:0);
        bx(u0,v0,u1,v1,Math.min(...g)-.5,top,col(c));bx(u0-.06,v0-.06,u1+.06,v1+.06,top,top+.1,col(cap,'gold'))}
      seg.push(...P(...a),...P(...b))}},
    palm({at:[u,v],h:H=7,z}){const g=z===undefined?HG(...P(u,v)):L+z,s=rnd(u*37+v*101|0),t=s*6.28,lean=.5+s*.6,c=k=>[u+Math.cos(t)*lean*k*k,v+Math.sin(t)*lean*k*k],n=6;
      for(let k=0;k<n;k++){const[a,b]=c((k+.5)/n),r=.24-.09*k/n;lathe(a,b,[[r,g+H*k/n-.1],[r*1.18,g+H*(k+1)/n]],col('#8a6a48','leaf'),1,1,7)}
      const[cu,cv]=c(1),N=11;for(let i=0;i<N;i++){const a=t+i/N*6.283,R=2.5+.5*rnd(i*7+u*3|0),dx=Math.cos(a),dy=Math.sin(a),k=col(i%2?'#3f7a2c':'#57953a','leaf');let p;
        for(let j=0;j<=5;j++){const f=j/5,r=R*f,zz=g+H+.75*Math.sin(f*2.2)-1.5*f*f,w=.42*Math.sin(Math.min(1,f*1.15+.12)*Math.PI)+.03,q=[B.v(...P(cu+dx*r-dy*w,cv+dy*r+dx*w),zz-.12,r,w,0,1,UP,k),B.v(...P(cu+dx*r,cv+dy*r),zz+.06,r,0,0,1,UP,k),B.v(...P(cu+dx*r+dy*w,cv+dy*r-dx*w),zz-.12,r,-w,0,1,UP,k)];if(p){quad(K,p[0],q[0],q[1],p[1]);quad(K,p[1],q[1],q[2],p[2])}p=q}}},
    // paving laid on the ground itself
    paving({r}){quad(I[1],...rect(r).map(p=>M.v(...P(...p),0,0,0,0,0,UP,rgbm(0,0,0,3))))},
    // a parked car anyone can take; paint is a number in SHOW in sim.js
    car({at,to,type=0,paint}){const[x,y]=P(...at),q=P(at[0]+to[0],at[1]+to[1]);cars.push([x,y,0,Math.atan2(q[1]-y,q[0]-x),type,1+paint+.5])},
  };
  for(const p of h.parts)parts[p.t](p);
}
