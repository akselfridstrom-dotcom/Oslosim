// Real tram, metro and bus lines. Every departure follows from the clock alone, so all racers meet the same timetable.
const MODE={T:{n:'Metro',ty:6,cars:3,gap:17.9,off:-8.9,c:'#ec700c',paint:[.66,.67,.68]},t:{n:'Tram',ty:5,cars:4,gap:7.85,off:-3.9,c:'#0b91ef',paint:[.05,.16,.33]},b:{n:'Bus',ty:4,cars:1,gap:12,off:-6,c:'#e60000',paint:[.42,.012,.02]}};
class Transit{
  constructor(d,city){
    this.city=city;this.t=0;this.D=new Map();this.N=new Map();this.bikes=d.bikes;this.ent=d.ent;
    this.L=d.lines.map((q,i)=>{
      const n=q.p.length/2;let x=new Float32Array(n),y=new Float32Array(n),c=new Float32Array(n),X=0,Y=0;
      for(let k=0;k<n;k++){X+=q.p[k*2];Y+=q.p[k*2+1];x[k]=X/10;y[k]=Y/10;if(k)c[k]=c[k-1]+Math.hypot(x[k]-x[k-1],y[k]-y[k-1])}
      if(q.m==='b')({x,y,c,q}=this.kerb({x,y,c,q}));
      const[v,a,dw,H]=d.pv[q.m],A=[0];let t=0;for(let k=1;k<q.st.length;k++){const D=Math.max(0,q.st[k][0]-q.st[k-1][0]);t+=dw+(D>v*v/a?D/v+v/a:2*Math.sqrt(D/a));A.push(t)}
      const l={i,m:q.m,r:q.r,to:q.to,x,y,c,z:q.z,u:q.u,v,a,dw,H,ph:q.ph,A,st:q.st.map(([s,n])=>({s,n})),M:MODE[q.m]};
      l.at=s=>this.pt(l,s);for(const s of l.st){const p=this.pt(l,s.s);s.x=p.x;s.y=p.y;s.dx=Math.cos(p.a);s.dy=Math.sin(p.a)}
      return l});
    // metro stations are reached through their street entrances
    for(const l of this.L)if(l.m==='T')for(const s of l.st){s.e=this.ent.filter(e=>Math.hypot(e[0]-s.x,e[1]-s.y)<230);if(!s.e.length)s.e=[[s.x,s.y]]}
  }
  // routes are mapped along the middle of the street: move buses into the right-hand lane
  kerb({x,y,c,q}){
    const C=this.city,n=c.length,L=c[n-1],N=Math.max(2,Math.ceil(L/5)),P=[],of=[];let j=0;
    for(let i=0;i<=N;i++){const s=L*i/N;while(j<n-2&&c[j+1]<s)j++;const D=c[j+1]-c[j]||1,t=(s-c[j])/D,dx=(x[j+1]-x[j])/D,dy=(y[j+1]-y[j])/D,px=x[j]+(x[j+1]-x[j])*t,py=y[j]+(y[j+1]-y[j])*t,u=q.u?q.u[t<.5?j:j+1]:'0',z=q.z&&(q.z[j]||q.z[j+1])?rz(q.z[j]/10,x[j],y[j],q.z[j+1]/10,x[j+1],y[j+1],clamp(t,0,1))*10:0;let b=null;
      C.scan(px,py,7,(e,k,w,d,ex,ey)=>{if(e.k>9||e.k===8||!!(e.f&4)!==(u==='1'))return;const p=e.p,l=e.c[k+1]-e.c[k]||1,co=((p[k*3+3]-p[k*3])*dx+(p[k*3+4]-p[k*3+1])*dy)/l;if(e.f&1?co<.85:Math.abs(co)<.85)return;if(!b||d<b.d)b={d,e,r:(ex-px)*dy-(ey-py)*dx}});
      let o=NaN;if(b){const w=b.e.w;o=b.r+(b.e.f&1?b.e.l>1?w/2-w/b.e.l/2:0:Math.max(w/4,Math.min(1.5,w/2-1.35)));o=clamp(o,-4,4)}P.push([px,py,dx,dy,u,z]);of.push(o)}
    const nx=new Float32Array(N+1),ny=new Float32Array(N+1),nc=new Float32Array(N+1);for(let i=0;i<=N;i++){let a=0,w=0;for(let k=-4;k<=4;k++){const v=of[i+k];if(v===v&&v!==undefined){const g=5-Math.abs(k);a+=v*g;w+=g}}a=w?a/w:0;const p=P[i];nx[i]=p[0]+p[3]*a;ny[i]=p[1]-p[2]*a;if(i)nc[i]=nc[i-1]+Math.hypot(nx[i]-nx[i-1],ny[i]-ny[i-1])}
    return{x:nx,y:ny,c:nc,q:{...q,z:q.z?P.map(p=>p[5]):0,u:q.u?P.map(p=>p[4]).join(''):0,st:q.st.map(([s,m])=>{const f=clamp(s/L,0,1)*N,i=Math.min(N-1,f|0);return[nc[i]+(nc[i+1]-nc[i])*(f-i),m]})}}}
  pt(l,s){const c=l.c,n=c.length;let a=0,b=n-1;while(b-a>1){const m=(a+b)>>1;c[m]<=s?a=m:b=m}const D=c[b]-c[a]||1,t=(s-c[a])/D,dx=(l.x[b]-l.x[a])/D,dy=(l.y[b]-l.y[a])/D;return{x:l.x[a]+dx*D*t,y:l.y[a]+dy*D*t,z:l.z&&(l.z[a]||l.z[b])?rz(l.z[a]/10,l.x[a],l.y[a],l.z[b]/10,l.x[b],l.y[b],clamp(t,0,1)):0,a:Math.atan2(dy,dx),u:l.u?l.u[t<.5?a:b]==='1':false}}
  // where a departure is along its line at time t, or null when it is not running
  where(l,k,t=this.t){
    const q=t-l.ph-k*l.H,A=l.A,n=A.length;if(q<0||q>A[n-1]+l.dw)return null;let i=0,j=n-1;while(j-i>1){const m=(i+j)>>1;A[m]<=q?i=m:j=m}if(q>=A[j])i=j;
    const s0=l.st[i].s;if(i===n-1||q-A[i]<l.dw)return{i,s:s0,v:0,stop:true};
    const u=q-A[i]-l.dw,D=l.st[i+1].s-s0,T=A[i+1]-A[i]-l.dw,r=T-u;let s,v;
    if(D>l.v*l.v/l.a){const ta=l.v/l.a;if(u<ta){s=.5*l.a*u*u;v=l.a*u}else if(r<ta){s=D-.5*l.a*r*r;v=l.a*r}else{s=.5*l.a*ta*ta+l.v*(u-ta);v=l.v}}
    else if(u<T/2){s=.5*l.a*u*u;v=l.a*u}else{s=D-.5*l.a*r*r;v=l.a*r}
    return{i,s:s0+s,v,stop:false}}
  mods(l,w,e=0){const M=l.M,o=[];for(let m=0;m<M.cars;m++){const s=w.s-m*M.gap+M.off,h=CAR[M.ty].b/2,p=this.pt(l,s+h),q=this.pt(l,s-h);o.push({x:(p.x+q.x)/2,y:(p.y+q.y)/2,z:(p.z+q.z)/2,a:Math.atan2(p.y-q.y,p.x-q.x),tun:p.u&&q.u,ty:M.ty});if(e){const g=o[m];g.x+=Math.sin(g.a)*e;g.y-=Math.cos(g.a)*e}}return o}
  // the strip of road a vehicle fills now and needs in order to stop
  sweep(l,w){const o=[],L=l.M.gap*l.M.cars+1;for(let s=w.s-L;s<=w.s+3+w.v*w.v/4;s+=1.3)o.push(this.pt(l,Math.max(0,s)));return o}
  key(l,k){return l.i*100000+k+50000}
  late(l,k){return this.D.get(this.key(l,k))||0}
  now(l,k){return this.where(l,k,this.t-this.late(l,k))}
  step(dt,cam,active=true){
    // where the streets are not loaded yet there is only the timetable
    this.t+=dt;if(!active){this.N.clear();this.city.svc=[];return}const S=[],R=cam.r+170,N=this.N,live=new Set();
    for(const l of this.L){const last=l.A[l.A.length-1]+l.dw;for(let k=Math.ceil((this.t-l.ph-last-90)/l.H);k<=Math.floor((this.t-l.ph)/l.H);k++){
      const id=this.key(l,k);let late=this.D.get(id)||0,w=this.where(l,k,this.t-late);if(!w){if(late)this.D.delete(id);continue}let p=this.pt(l,w.s);
      if(Math.abs(p.x-cam.x)>R||Math.abs(p.y-cam.y)>R){if(late>0)this.D.set(id,Math.max(0,late-dt*.06));continue}
      let o=N.get(id);
      if(!o){o={id:1e6+id,l,k,ty:l.M.ty,v:w.v,c:l.M.paint,sm:new Float32Array(NS*3),tf:new Uint8Array(NS),n:0,gap:1e9,gv:0,stop:1e9,wait:0,z:0,way:s=>this.pt(l,s)};
        // two lines due at the same place: the later one arrives a little behind
        for(let q=0;q<60;q++){const M=this.sweep(l,w);if(![...S,...N.values()].some(b=>Math.abs(b.x-p.x)<240&&Math.abs(b.y-p.y)<240&&this.sweep(b.l,b.w).some(m=>M.some(a=>a.u===m.u&&hd(a,m)<2.5&&(a.x-m.x)**2+(a.y-m.y)**2<7.5))))break;late+=3;w=this.where(l,k,this.t-late);if(!w)break;p=this.pt(l,w.s)}if(!w){this.D.set(id,late);continue}o.v=w.v;N.set(id,o);
        // cars it would appear on top of, far out of view, make way
        const M=this.sweep(l,w);this.city.traffic=this.city.traffic.filter(c=>Math.abs(c.x-p.x)>70||Math.abs(c.y-p.y)>70||!M.some(a=>(a.x-c.x)**2+(a.y-c.y)**2<20))}
      else{
        const free=v=>Math.sqrt(2*1.5*Math.max(0,v-1.1)),lim=Math.min(o.gap<1e8?free(o.gap)+o.gv*.9:99,o.stop<1e8?free(o.stop):99),want=Math.min(w.v*(late>1?1.14:1),lim);
        o.v=Math.max(0,o.v+clamp(want-o.v,-3.4*dt,1.35*dt));if(lim<.35&&o.v<.4)o.v=0;const rate=w.stop?(late>4?1.7:1):w.v>.04?Math.min(1.3,o.v/w.v):lim<.5?0:1;
        late=Math.max(0,late+dt*(1-rate));w=this.where(l,k,this.t-late)||w;if(!w.stop&&w.v<.05&&lim<.5)o.v=0;o.gap-=(o.v-o.gv)*dt;o.stop-=o.v*dt;o.wait=o.v<.2&&!w.stop?o.wait+dt:0;
        // a hopeless knot out of sight is cleared: back to the timetable
        if(o.wait>40&&Math.max(Math.abs(o.x-cam.x),Math.abs(o.y-cam.y))>cam.r+45){N.delete(id);this.D.set(id,0);continue}}
      // a bus nose to nose with something rolls back, and catches up afterwards
      if(o.rev>0){o.rev-=dt;if((o.off||0)<4.5&&!this.city.behind(o)){o.off=(o.off||0)+1.1*dt;late+=dt;o.v=0}}else if(o.off>0)o.off=Math.max(0,o.off-o.v*dt*.3);
      this.D.set(id,late);if(o.off>0)w={...w,s:Math.max(0,w.s-o.off)};p=this.pt(l,w.s);const a0=o.a;o.w=w;o.s=w.s;o.x=p.x;o.y=p.y;o.z=p.z;o.a=p.a;o.ex=(o.ex||0)+clamp((o.side||0)-(o.ex||0),-.5*dt,.9*dt);o.side=Math.max(0,(o.side||0)-dt*.3);o.mods=this.mods(l,w,o.ex);o.tun=o.mods[0].tun;const vv=w.stop?0:o.v;for(const m of o.mods){m.vx=Math.cos(m.a)*vv;m.vy=Math.sin(m.a)*vv;m.om=0}live.add(id);S.push(o)}}
    for(const id of N.keys())if(!live.has(id))N.delete(id);this.city.svc=S;
  }
  // the stops one can board at from here: [line, stop index]
  here(x,y){const o=[];for(const l of this.L)for(let i=0;i<l.st.length-1;i++){const s=l.st[i];if(Math.abs(s.x-x)>250||Math.abs(s.y-y)>250)continue;if(l.m==='T'?s.e.some(e=>Math.hypot(e[0]-x,e[1]-y)<20)||(s.e.length===1&&Math.hypot(s.x-x,s.y-y)<55):Math.hypot(s.x-x,s.y-y)<20)o.push([l,i])}return o}
  departures(stops,n=10){
    const o=[],seen=new Set();for(const[l,i]of stops){const lead=l.m==='T'?9:0,key=l.i+':'+i;if(seen.has(key))continue;seen.add(key);
      let k=Math.ceil((this.t+lead-l.ph-l.A[i]-l.dw)/l.H)-1;for(;;k++){const at=l.ph+k*l.H+l.A[i]+this.late(l,k);if(at+l.dw-1>=this.t+lead){o.push({l,i,k,at});break}}}
    return o.sort((a,b)=>a.at-b.at).slice(0,n)}
  // the later stop on this line that lies closest to a goal
  best(l,i,g){let b=null;for(let j=i+1;j<l.st.length;j++){const s=l.st[j],d=Math.min(...(s.e||[[s.x,s.y]]).map(e=>Math.hypot(e[0]-g[0],e[1]-g[1])));if(!b||d<b.d-30)b={j,d,n:s.n}}return b}
  // stops near a place, one entry per name and kind, for signs and the map
  signs(x,y,r){const m=new Map();for(const l of this.L)for(const s of l.st)for(const p of l.m==='T'?s.e:[[s.x,s.y]]){const d=Math.hypot(p[0]-x,p[1]-y);if(d>r)continue;const k=l.m+s.n+(l.m==='T'?p[0]:'');const q=m.get(k);if(q){q.r.add(l.r)}else m.set(k,{m:l.m,n:s.n,x:p[0],y:p[1],d,r:new Set([l.r])})}return[...m.values()].sort((a,b)=>a.d-b.d)}
  update(pl,goal){ // boarding, riding, getting off
    if(pl.wait){const d=pl.wait;d.at=d.l.ph+d.k*d.l.H+d.l.A[d.i]+this.late(d.l,d.k);if(this.t>=d.at+.4){pl.ride={l:d.l,k:d.k,from:d.i,off:null};pl.wait=null;return'on'}return null}
    if(!pl.ride)return null;const r=pl.ride,l=r.l,w=this.now(l,r.k);if(!w){r.off=l.st.length-1}
    const at=w||{i:l.st.length-1,s:l.st[l.st.length-1].s,stop:true,v:0};r.w=at;
    if(at.stop&&at.i>r.from&&(at.i===r.off||at.i===l.st.length-1||!w)){
      const s=l.st[at.i];pl.ride=null;pl.a=Math.atan2(s.dy,s.dx);pl.roll=pl.pitch=0;
      if(l.m==='T'){let e=s.e[0],b=1e18;for(const q of s.e){const g=goal||[s.x,s.y],d=Math.hypot(q[0]-g[0],q[1]-g[1]);if(d<b){b=d;e=q}}pl.x=e[0];pl.y=e[1];pl.busy=9;pl.why='Up the stairs at '+s.n}
      else{pl.x=s.x+s.dy*3.4;pl.y=s.y-s.dx*3.4}
      pl.z=this.pt(l,s.s).z*(l.m==='T'?0:1);pl.vx=pl.vy=0;pl.car=null;pl.on=null;pl.tun=false;return'off'}
    const me=this.N.get(this.key(l,r.k)),p=this.pt(l,Math.max(0,at.s-(me&&me.off||0)-l.M.gap*l.M.cars*.5));pl.x=p.x;pl.y=p.y;pl.z=p.z;pl.a=p.a;pl.vx=Math.cos(p.a)*at.v;pl.vy=Math.sin(p.a)*at.v;pl.under=p.u;return null}
  next(r){const w=r.w||{i:r.from,stop:true};return Math.min(r.l.st.length-1,Math.max(r.from+1,w.i+1))}
}
