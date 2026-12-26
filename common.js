// Shared by the page and the tile workers: decoding of the packed OpenStreetMap data.
const b64=s=>{const a=atob(s),b=new Uint8Array(a.length);for(let i=0;i<a.length;i++)b[i]=a.charCodeAt(i);return b};
class Reader{
  constructor(b){this.b=b;this.i=0;this.x=0;this.y=0}
  u(){let v=0,s=1,c;do{c=this.b[this.i++];v+=(c&127)*s;s*=128}while(c>127);return v}
  z(){const v=this.u();return v&1?-(v+1)/2:v/2}
  c(){return this.b[this.i++]}
  p(){this.x+=this.z();this.y+=this.z()}
  reset(){this.x=this.y=0}
}
const rnd=n=>{let t=(n|0)+0x6D2B79F5|0;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296};
// Edge classes: 0 motorway 1 trunk 2 primary 3 secondary 4 tertiary 5 residential 6 living street
// 7 service 8 pedestrian 9 busway 10 track 11 tram 12 rail 13 metro
// Edge flags: 1 one-way 2 bridge 4 tunnel 8 passage under a building 16 cobbled 32 gravel 64 private/minor 128 slip road
// Kerbs with parked cars: 1 = left of the edge's direction, 2 = right. Shared so that traffic keeps clear of them.
// Nobody parks in a bike lane.
function parkSides(e){const W=e.w-(e.bl||0)-(e.br||0);if(!(e.k===5||e.k===4||e.k===6)||!e.s||W<=6||e.up)return 0;const a=!e.bl&&rnd(e.i*7+1)>=.25,b=!e.br&&rnd(e.i*7-1)>=.25;return W<8.4?(a?1:b?2:0):(a?1:0)|(b?2:0)}
// Bike lanes, from data/cycle.json: for each street that has one its new width, pavement and a number made of
// 0-2 left lane width, 3-5 right lane width, then pairs of flags for left and right:
// 6 raised or kerbed, 8 grey instead of red, 10 against the street's direction of travel on that side, 12 only a symbol in the car lane
const CYW=[0,1.2,1.5,1.8,2,2.2,2.5,3];
function cycleLanes(cy){const m=new Map();if(cy)for(let i=0,k=0;i<cy.e.length;i+=4){k+=cy.e[i];m.set(k,[cy.e[i+1]/10,cy.e[i+2]/10,cy.e[i+3]])}return m}
function parseRoads(text,cy){
  const CY=cycleLanes(cy);
  const r=new Reader(b64(JSON.parse(text)[0])),nn=r.u(),nx=new Float32Array(nn),ny=new Float32Array(nn),nf=new Uint8Array(nn);
  for(let i=0;i<nn;i++){r.p();nx[i]=r.x/10;ny[i]=r.y/10;nf[i]=r.c()}
  const ne=r.u(),E=new Array(ne);r.reset();
  const deg=new Uint8Array(nn),nr=new Float32Array(nn);
  for(let i=0;i<ne;i++){
    const e={i,a:r.u(),b:r.u(),k:r.c(),w:r.u()/10,s:r.u()/10,l:r.c(),n:r.u(),v:r.c(),f:r.u()},n=r.u(),p=new Float32Array(n*3),c=new Float32Array(n);
    let L=0;
    for(let j=0;j<n;j++){r.p();p[j*3]=r.x/10;p[j*3+1]=r.y/10;if(j)L+=Math.hypot(p[j*3]-p[j*3-3],p[j*3+1]-p[j*3-2]);c[j]=L}
    e.up=r.c();if(e.up)for(let j=0;j<n;j++)p[j*3+2]=r.u()/10;
    const nc=r.u();e.cr=[];for(let j=0;j<nc;j++)e.cr.push(r.u());
    e.p=p;e.c=c;e.L=L;E[i]=e;const cl=CY.get(i);if(cl){e.w=cl[0];e.s=cl[1];e.cy=cl[2];e.bl=CYW[cl[2]&7];e.br=CYW[cl[2]>>3&7]}
    if(e.k<7){deg[e.a]++;deg[e.b]++;nr[e.a]=Math.max(nr[e.a],e.w/2);nr[e.b]=Math.max(nr[e.b],e.w/2)}
  }
  for(let i=0;i<nn;i++)nr[i]=deg[i]>2?nr[i]+2.5:-1;
  return{nx,ny,nf,E,deg,nr};
}

// a picture of 3 x 3 tiles: red and green hold the height, blue marks where precision matters; the second one is open sky
function split([a,W,H],[b]){const o=[];for(let j=0;j*512+512<H;j++)for(let i=0;i*512+512<W;i++){const h=new Uint16Array(513*513),w=new Uint8Array(513*513),s=new Uint8Array(513*513);for(let y=0;y<513;y++)for(let x=0;x<513;x++){const q=((j*512+y)*W+i*512+x)*4,k=y*513+x;h[k]=a[q]<<8|a[q+1];w[k]=a[q+2]>127?1:0;s[k]=b[q]}o.push({i,j,h,w,s})}return o}
