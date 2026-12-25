// ---------- route finding on the street network, for the line on the ground and on the map
class Router{
  constructor(city,paths=false){this.c=city;this.paths=paths;const n=city.R.nx.length;this.g=new Float32Array(n);this.from=new Int32Array(n);this.edge=new Int32Array(n);this.mark=new Uint32Array(n);this.done=new Uint32Array(n);this.id=0}
  find(x0,y0,x1,y1,car){
    const C=this.c,R=C.R,ok=this.paths?()=>true:car?e=>e.k<=7&&!(e.f&64):e=>e.k>=2&&e.k<=10&&!(e.f&4),cost=car?e=>e.L/Math.min(24,(e.v+10)/3.6*.8)+.6:this.paths?e=>e.L*(e.k===4?4:e.k===0?1.04:1):e=>e.L/7,vm=this.paths?1:car?24:7;
    const a=C.near(x0,y0,120,ok)||C.near(x0,y0,500,ok),b=C.near(x1,y1,60,ok)||C.near(x1,y1,500,ok);if(!a||!b)return null;
    const tail=[[x1,y1]];if(a.e===b.e&&(!car||!(a.e.f&1)||b.s>=a.s))return this.line([[x0,y0],...this.cutE(a.e,a.s,b.s),...tail]);
    const id=++this.id,g=this.g,H=[],h=n=>Math.hypot(R.nx[n]-x1,R.ny[n]-y1)/vm,
      push=(f,n)=>{let i=H.length;H.push([f,n]);while(i){const p=(i-1)>>1;if(H[p][0]<=f)break;H[i]=H[p];i=p}H[i]=[f,n]},
      pop=()=>{const t=H[0],l=H.pop();if(H.length){let i=0;for(;;){let c=i*2+1;if(c>=H.length)break;if(c+1<H.length&&H[c+1][0]<H[c][0])c++;if(H[c][0]>=l[0])break;H[i]=H[c];i=c}H[i]=l}return t};
    const seed=(n,d,e)=>{if(this.mark[n]!==id||d<g[n]){this.mark[n]=id;g[n]=d;this.from[n]=-1;this.edge[n]=-1;push(d+h(n),n)}},u=cost(a.e)/a.e.L;
    seed(a.e.b,(a.e.L-a.s)*u);if(!car||!(a.e.f&1))seed(a.e.a,a.s*u);
    let hit=-1,it=0;while(H.length&&it++<90000){const[,n]=pop();if(this.done[n]===id)continue;this.done[n]=id;if(n===b.e.a||(n===b.e.b&&(!car||!(b.e.f&1)))){hit=n;break}
      for(const e of C.adj[n]){if(!ok(e))continue;const m=e.a===n?e.b:e.a;if(car&&e.f&1&&e.a!==n)continue;const d=g[n]+cost(e);if(this.mark[m]!==id||d<g[m]){this.mark[m]=id;g[m]=d;this.from[m]=n;this.edge[m]=e.i;push(d+h(m),m)}}}
    if(hit<0)return this.line([[x0,y0],[x1,y1]]);
    const seq=[];let n=hit;while(this.from[n]>=0){const e=R.E[this.edge[n]];seq.push(e.b===n?this.cutE(e,0,e.L):this.cutE(e,e.L,0));n=this.from[n]}seq.reverse();
    return this.line([[x0,y0],...this.cutE(a.e,a.s,n===a.e.b?a.e.L:0),...seq.flat(),...this.cutE(b.e,hit===b.e.a?0:b.e.L,b.s),...tail])}
  cutE(e,s0,s1){const o=[],c=e.c,p=e.p,q=this.c.at(e,s0);o.push([q.x,q.y]);if(s1>s0){for(let i=0;i<c.length;i++)if(c[i]>s0&&c[i]<s1)o.push([p[i*3],p[i*3+1]])}else for(let i=c.length;i--;)if(c[i]<s0&&c[i]>s1)o.push([p[i*3],p[i*3+1]]);const r=this.c.at(e,s1);o.push([r.x,r.y]);return o}
  line(P){const o=[P[0]];for(const p of P)if(Math.hypot(p[0]-o[o.length-1][0],p[1]-o[o.length-1][1])>.3)o.push(p);let L=0;const c=[0];for(let i=1;i<o.length;i++){L+=Math.hypot(o[i][0]-o[i-1][0],o[i][1]-o[i-1][1]);c.push(L)}return{p:o,c,L}}
  // distance along a route and away from it
  along(r,x,y){let b=1e18,s=0;for(let i=1;i<r.p.length;i++){const[ax,ay]=r.p[i-1],dx=r.p[i][0]-ax,dy=r.p[i][1]-ay,l=dx*dx+dy*dy||1e-9,t=clamp(((x-ax)*dx+(y-ay)*dy)/l,0,1),d=Math.hypot(x-ax-dx*t,y-ay-dy*t);if(d<b){b=d;s=r.c[i-1]+Math.sqrt(l)*t}}return{d:b,s}}
}
