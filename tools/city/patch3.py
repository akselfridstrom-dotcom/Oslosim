import re
D='/home/claude/site3/'
def edit(f,L):
    s=open(D+f).read()
    for a,b,*n in L:
        k=n[0] if n else 1;assert s.count(a)==k,(f,s.count(a),a[:130]);s=s.replace(a,b)
    open(D+f,'w').write(s)
s=open(D+'worker.js').read()
i=s.index("let R,PAL,G,byTile={},HT=null;");j=s.index("const hnrm=")
s=s[:i]+"""let R,PAL,G,byTile={};
// ---------- terrain: Kartverket heights, 512 steps per 1 km tile. Tiles arrive one by one; a rough grid covers the rest
const SP=1000/512,HM=new Map();let RG=null,lt=null,lk='';
const raw=(d,n,a,b)=>{const i=a|0,j=b|0,u=a-i,v=b-j,k=j*n+i;return((d[k]*(1-u)+d[k+1]*u)*(1-v)+(d[k+n]*(1-u)+d[k+n+1]*u)*v)/25-20};
function hgt(x,y){const X=Math.min(G[2]*1000-.01,Math.max(0,x-G[0])),Y=Math.min(G[3]*1000-.01,Math.max(0,y-G[1])),i=X/1000|0,j=Y/1000|0,k=j*32+i;if(k!==lk){lk=k;lt=HM.get(k)}if(lt)return raw(lt.h,513,Math.min(511.999,(X-i*1000)/SP),Math.min(511.999,(Y-j*1000)/SP));return raw(RG.d,RG.nx,Math.min(RG.nx-1.001,X/RG.s),Math.min(RG.ny-1.001,Y/RG.s))}
"""+s[j:]
open(D+'worker.js','w').write(s)
edit('worker.js',[
("Blocks of 1024 m, equal in every worker.","One block per tile, equal in every worker."),
("const BN=512,BS=1024,TOL=.07,blocks=new Map();","const BN=512,BS=1000,TOL=.07,blocks=new Map();"),
("const n=BN+1,x0=bi*BS,y0=bj*BS,h=new Float32Array(n*n),er=new Float32Array(n*n);for(let j=0;j<n;j++)for(let i=0;i<n;i++)h[j*n+i]=hgt(x0+i*2,y0+j*2);",
 "const n=BN+1,x0=G[0]+bi*BS,y0=G[1]+bj*BS,h=new Float32Array(n*n),er=new Float32Array(n*n),t=HM.get(bj*32+bi),w=t&&t.w;if(t)for(let i=0;i<n*n;i++)h[i]=t.h[i]/25-20;else for(let j=0;j<n;j++)for(let i=0;i<n;i++)h[j*n+i]=hgt(x0+i*SP,y0+j*SP);"),
("if(mx===0||my===0||mx===BN||my===BN)e=9;","if(w&&!w[m])e*=.28;if(mx===0||my===0||mx===BN||my===BN)e=9;"), # woods and fields may be a little rougher than streets
("out=Array.from({length:81},()=>[]);let cur=null;const cx0=Math.floor(ox/128),cy0=Math.floor(oy/128);","out=Array.from({length:256},()=>[]);let cur=null;"),
("  // no piece crosses a 128 m line, so each belongs to one cell and the order of painting is kept inside it\n  const cell=(x,y)=>out[Math.max(0,Math.min(8,Math.floor(y/128)-cy0))*9+Math.max(0,Math.min(8,Math.floor(x/128)-cx0))];","  // no piece crosses a 125 m line, so each belongs to one cell and the order of painting is kept inside it\n  const cell=(x,y)=>out[cellAt(x-ox,y-oy)];"),
("cur=cell((ax+bx+cx)*2/3+b.x0,(ay+by+cy)*2/3+b.y0)","cur=cell((ax+bx+cx)*SP/3+b.x0,(ay+by+cy)*SP/3+b.y0)"),
("X0=ax*2,Y0=ay*2,ux=bx*2-X0,uy=by*2-Y0,vx=cx*2-X0,vy=cy*2-Y0","X0=ax*SP,Y0=ay*SP,ux=bx*SP-X0,uy=by*SP-Y0,vx=cx*SP-X0,vy=cy*SP-Y0"),
("L=half(P,cx*2,cy*2,dx*s,dy*s),R=half(P,cx*2,cy*2,-dx*s,-dy*s)","L=half(P,cx*SP,cy*SP,dx*s,dy*s),R=half(P,cx*SP,cy*SP,-dx*s,-dy*s)"),
("for(let bj=Math.floor(y0/BS);bj<=Math.floor((y1-1e-6)/BS);bj++)for(let bi=Math.floor(x0/BS);bi<=Math.floor((x1-1e-6)/BS);bi++){","for(let bj=Math.floor((y0-G[1])/BS);bj<=Math.floor((y1-G[1]-1e-6)/BS);bj++)for(let bi=Math.floor((x0-G[0])/BS);bi<=Math.floor((x1-G[0]-1e-6)/BS);bi++){"),
("// lay flat triangles on the terrain","// which 125 m cell a point of a tile is in; 16 x 16 cells reach 500 m outside\nconst cellAt=(x,y)=>Math.max(0,Math.min(15,Math.floor((y+500)/125)))*16+Math.max(0,Math.min(15,Math.floor((x+500)/125)));\n// lay flat triangles on the terrain"),
("in 9 x 9 cells of 128 m: [ground, water, 3 paint layers, foam, 3 deck layers], each with 82 offsets","in 16 x 16 cells of 125 m: [ground, water, 3 paint layers, foam, 3 deck layers], each with 257 offsets"),
("const o=Array.from({length:81},()=>[]),cx0=Math.floor(ox/128),cy0=Math.floor(oy/128),f=V.f;","const o=Array.from({length:256},()=>[]),f=V.f;"),
("x=(f[a]+f[b]+f[c])/3+ox,y=(f[a+1]+f[b+1]+f[c+1])/3+oy;o[Math.max(0,Math.min(8,Math.floor(y/128)-cy0))*9+Math.max(0,Math.min(8,Math.floor(x/128)-cx0))].push(","x=(f[a]+f[b]+f[c])/3,y=(f[a+1]+f[b+1]+f[c+1])/3;o[cellAt(x,y)].push("),
("go=new Uint32Array(A.length*82)","go=new Uint32Array(A.length*257)"),("go[k*82+q]=i","go[k*257+q]=i"),("go[k*82+81]=i","go[k*257+256]=i"),
("[bi,bo]=pack([cells(K,B)]),gc=[Math.floor(ox/128)*128-ox,Math.floor(oy/128)*128-oy];","[bi,bo]=pack([cells(K,B)]);"),("bi,bo,gc,","bi,bo,"),
("for(let i=2;i<bf.length;i+=9)if(bf[i]>hz)hz=bf[i];","for(let i=0;i<bf.length;i+=27){const z=bf[i+2]-HG(bf[i],bf[i+1]);if(z>hz)hz=z}"),
("gx>=N2||gy>=N2||X+ox>-1796&&X+ox<896&&Y+oy>-996&&Y+oy<1396)continue;","gx>=N2||gy>=N2)continue;"),
("  if(d.ht){HT=d.ht;return}\n","""  if(d.rough){RG=d.rough;return}
  if(d.land){const k=d.land.j*32+d.land.i;if(d.land.h)HM.set(k,d.land);else HM.delete(k);blocks.delete(d.land.i+','+d.land.j);lk='';return}
  if(d.dec){decode(d);return} // pictures of heights and sky are unpacked here, away from the page
"""),
("onmessage=({data:d})=>{","""async function decode(d){try{
  const px=async b=>{const m=await createImageBitmap(b,{colorSpaceConversion:'none',premultiplyAlpha:'none'}),c=new OffscreenCanvas(m.width,m.height),x=c.getContext('2d',{willReadFrequently:true});x.drawImage(m,0,0);return[x.getImageData(0,0,m.width,m.height).data,m.width,m.height]};
  const o=split(await px(d.hb),await px(d.sb));postMessage({dec:d.dec,o},o.flatMap(t=>[t.h.buffer,t.w.buffer,t.s.buffer]))}catch(e){postMessage({dec:d.dec,err:String(e)})}}
onmessage=({data:d})=>{"""),
])
s=open(D+'common.js').read()
s+="""
// a picture of 3 x 3 tiles: red and green hold the height, blue marks where precision matters; the second one is open sky
function split([a,W,H],[b]){const o=[];for(let j=0;j*512+512<H;j++)for(let i=0;i*512+512<W;i++){const h=new Uint16Array(513*513),w=new Uint8Array(513*513),s=new Uint8Array(513*513);for(let y=0;y<513;y++)for(let x=0;x<513;x++){const q=((j*512+y)*W+i*512+x)*4,k=y*513+x;h[k]=a[q]<<8|a[q+1];w[k]=a[q+2]>127?1:0;s[k]=b[q]}o.push({i,j,h,w,s})}return o}
"""
open(D+'common.js','w').write(s)
# ---------- renderer
HF="uniform highp sampler2D uHt;uniform vec4 uHo;float hq(ivec2 i){return texelFetch(uHt,i&2047,0).r;}"
def hf(n):return HF+"float "+n+"(vec2 p){p=p*uHo.z+uHo.xy;vec2 f=floor(p);ivec2 i=ivec2(f);f=p-f;return mix(mix(hq(i),hq(i+ivec2(1,0)),f.x),mix(hq(i+ivec2(0,1)),hq(i+ivec2(1,1)),f.x),f.y);}"
edit('gfx.js',[
("uniform sampler2D uHt,uSv;uniform vec4 uHo;\nfloat hz(vec2 p){return texture(uHt,(p+uHo.xy)*uHo.zw).r;}\nfloat sky(vec2 p){return texture(uSv,(p+uHo.xy)*uHo.zw).r;}",
 "uniform sampler2D uSv;"+hf('hz')+"\nfloat sky(vec2 p){return texture(uSv,(p*uHo.z+uHo.xy+.5)/2048.).r;}"),
("uniform sampler2D uHt;uniform vec4 uHo;float hgt(vec2 p){return texture(uHt,(p+uHo.xy)*uHo.zw).r;}",hf('hgt'),4),
("go:o.go,bo:o.bo,gc:o.gc,","go:o.go,bo:o.bo,"),
])
s=open(D+'gfx.js').read()
i=s.index("let HB={x0:0");j=s.index("// ---------- matrices (column major)")
s=s[:i]+"""// one square of 4 x 4 km that wraps round and follows the camera; each slot holds one tile
let HG0=[0,0];const SPN=512/1000,slot=new Array(16).fill(''),land2=(fmt,int,type,f)=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,int,2048,2048);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,f],[gl.TEXTURE_MAG_FILTER,f],[gl.TEXTURE_WRAP_S,gl.REPEAT],[gl.TEXTURE_WRAP_T,gl.REPEAT]])gl.texParameteri(gl.TEXTURE_2D,k,v);return t},htT=land2(gl.RED,gl.R32F,gl.FLOAT,gl.NEAREST),svT=land2(gl.RED,gl.R8,gl.UNSIGNED_BYTE,gl.LINEAR),hbuf=new Float32Array(512*512);
function origin(x,y){HG0=[x,y]}
function land(i,j,t){const k=(j&3)*4+(i&3),n=i+','+j;if(slot[k]===n)return false;slot[k]=n;for(let y=0;y<512;y++)for(let x=0;x<512;x++)hbuf[y*512+x]=t.h[y*513+x]/25-20;
  gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,htT);gl.texSubImage2D(gl.TEXTURE_2D,0,(i&3)*512,(j&3)*512,512,512,gl.RED,gl.FLOAT,hbuf);
  gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,svT);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.pixelStorei(gl.UNPACK_ROW_LENGTH,513);gl.texSubImage2D(gl.TEXTURE_2D,0,(i&3)*512,(j&3)*512,512,512,gl.RED,gl.UNSIGNED_BYTE,t.s);gl.pixelStorei(gl.UNPACK_ROW_LENGTH,0);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);gl.activeTexture(gl.TEXTURE0);return true}
"""+s[j:]
open(D+'gfx.js','w').write(s)
edit('gfx.js',[
("const ho=[cx-HB.x0+1,cy-HB.y0+1,1/(HB.nx*2),1/(HB.ny*2)];","const wrapN=v=>((v*SPN)%2048+2048)%2048,ho=[wrapN(cx-HG0[0]),wrapN(cy-HG0[1]),SPN,0];"),
("const cellsOf=(t,off,k,m,q=vis)=>{const o=k*82,x0=t.o[0]+t.gc[0],y0=t.o[1]+t.gc[1];","const cellsOf=(t,off,k,m,sa=0,sb=0)=>{const o=k*257,x0=t.o[0]-500,y0=t.o[1]-500,cl=v=>Math.max(0,Math.min(15,Math.floor(v/125))),i0=cl(-hx-m-Math.max(sa,0)-x0),i1=cl(hx+m-Math.min(sa,0)-x0),j0=cl(ay-hy-m-Math.max(sb,0)-y0),j1=cl(ay+hy+m-Math.min(sb,0)-y0);"),
("    for(let j=0;j<9;j++){const y=y0+j*128;for(let i=0;i<9;i++){const x=x0+i*128,c=o+j*9+i,s=off[c],e=off[c+1];if(e===s)continue;if(!q(x,y,x+128,y+128,0,m)){continue}if(a>=0&&b===s)b=e;else{go();a=s;b=e}}}go()};","    for(let j=j0;j<=j1;j++){const s=off[o+j*16+i0],e=off[o+j*16+i1+1];if(e===s)continue;if(a>=0&&b===s)b=e;else{go();a=s;b=e}}go()};"),
("const drawB=(p,list,q,m=14)=>{for(const t of list){gl.uniform2fv(p.u.uOff,t.o);gl.bindVertexArray(t.b.a);cellsOf(t,t.bo,0,m,q)}};","const drawB=(p,list,m=14,sa=0,sb=0)=>{for(const t of list){gl.uniform2fv(p.u.uOff,t.o);gl.bindVertexArray(t.b.a);cellsOf(t,t.bo,0,m,sa,sb)}};"),
("casts=T=>(x0,y0,x1,y1,z,m)=>{const e=Math.min(150,T.hz)*1.05,a=-sx*e,b=-sy*e;return vis(Math.min(x0,x0+a),Math.min(y0,y0+b),Math.max(x1,x1+a),Math.max(y1,y1+b),0,m)};","casts=T=>{const e=Math.min(150,T.hz)*1.05;return[-sx*e,-sy*e]};"),
("drawB(depth,[t],casts(t),20)","drawB(depth,[t],20,...casts(t))"),
("return{gl,cv,size,textures,backdrop,terrain,upload,","return{gl,cv,size,textures,backdrop,origin,land,slot,upload,"),
])
# ---------- page
edit('main.js',[
("let HT=null;const hg=(x,y)=>{const H=HT;if(!H)return 0;const a=clamp((x-H.x0)/2,0,H.nx-1.001),b=clamp((y-H.y0)/2,0,H.ny-1.001),i=a|0,j=b|0,u=a-i,v=b-j,d=H.d,k=j*H.nx+i;return(d[k]*(1-u)+d[k+1]*u)*(1-v)+(d[k+H.nx]*(1-u)+d[k+H.nx+1]*u)*v},hgt=",
"""// fine heights for the tiles near the player, a rough grid for the rest of the city
const land=new Map();let RG=null,lk=-1,lt=null;const raw=(d,n,a,b)=>{const i=a|0,j=b|0,u=a-i,v=b-j,k=j*n+i;return((d[k]*(1-u)+d[k+1]*u)*(1-v)+(d[k+n]*(1-u)+d[k+n+1]*u)*v)/25-20};
const hg=(x,y)=>{if(!RG)return 0;const g=meta.grid,X=clamp(x-g[0],0,g[2]*1000-.01),Y=clamp(y-g[1],0,g[3]*1000-.01),i=X/1000|0,j=Y/1000|0,k=j*32+i;if(k!==lk){lk=k;lt=land.get(k)}if(lt)return raw(lt.h,513,Math.min(511.999,(X-i*1000)*.512),Math.min(511.999,(Y-j*1000)*.512));return raw(RG.d,RG.nx,Math.min(RG.nx-1.001,X/RG.s),Math.min(RG.ny-1.001,Y/RG.s))},hgt="""),
("const AREA=[-1755,-955,855,1355];\n",""),
("get('race.json').then(JSON.parse),pic('h.webp'),pic('sky.webp')]","get('race.json').then(JSON.parse),pic('rough.webp')]"),("[m,roads,tx,mp,tr,rc,hi,si]","[m,roads,tx,mp,tr,rc,ro]"),
("w.postMessage({ht:HT});w.postMessage({roads,pal,grid:m.grid});","w.postMessage({rough:RG});w.postMessage({roads,pal,grid:m.grid});"),
("{pl.step(dt,inp);const x=clamp(pl.x,AREA[0],AREA[2]),y=clamp(pl.y,AREA[1],AREA[3]);if(x!==pl.x||y!==pl.y){pl.x=x;pl.y=y;pl.vx*=.2;pl.vy*=.2;if(st.t>(st.edge||0)){st.edge=st.t+4;say('The terrain test area ends here')}}}","pl.step(dt,inp);"),
("if(i>=3&&j>=6&&i<9&&j<12)L.push","if(i>=0&&j>=0&&i<NX&&j<NY)L.push"),
("function got(w,o){\n  w.busy--;","function got(w,o){\n  if(o.dec){landed(o);return}\n  w.busy--;"),
("  for(const[i,j]of L){const k=i+','+j;keep.add(k);","""  // the terrain comes first: a tile needs its own heights and those of its neighbours
  const F=new Set();for(const[i,j]of L)for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)if(i+a>=0&&j+b>=0&&i+a<NX&&j+b<NY){const k=(j+b)*32+i+a,t=land.get(k);if(t)t.used=st.t;else F.add(((i+a)/3|0)+'_'+((j+b)/3|0))}
  let q=0;for(const f of F)if(q++<3)fetchLand(f);
  const I0=Math.floor((cx-X)/T-1.5),J0=Math.floor((cy-Y)/T-1.5);for(let j=J0;j<J0+4;j++)for(let i=I0;i<I0+4;i++){const t=land.get(j*32+i);if(t&&i>=0&&j>=0&&i<NX&&j<NY)Gfx.land(i,j,t)}
  const flat=(i,j)=>{for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)if(i+a>=0&&j+b>=0&&i+a<NX&&j+b<NY&&!land.has((j+b)*32+i+a))return true;return false};
  for(const[i,j]of L){const k=i+','+j;keep.add(k);"""),
("need++;if(pending.has(k))continue;","need++;if(pending.has(k)||flat(i,j))continue;"),
("// tiles come in files of 3 x 3; each file is fetched once\n","""// heights and open sky come as pictures of 3 x 3 tiles, unpacked by a worker
const lands=new Map();
function fetchLand(f){if(lands.has(f))return;lands.set(f,1);Promise.all([get('h'+f+'.webp',true),get('s'+f+'.webp',true)]).then(async([hb,sb])=>{if(typeof OffscreenCanvas==='undefined'||st.noOff)return landed({dec:f,o:split(await px(hb),await px(sb))});const w=workers.reduce((a,b)=>b.busy<a.busy?b:a);w.postMessage({dec:f,hb,sb})}).catch(e=>{console.warn(f,e.message);setTimeout(()=>lands.delete(f),3000)})}
const px=async b=>{const i=new Image();i.src=URL.createObjectURL(b);await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(i,0,0);URL.revokeObjectURL(i.src);return[x.getImageData(0,0,i.width,i.height).data,i.width,i.height]};
function landed({dec,o,err}){if(err){console.warn(err);st.noOff=true;lands.delete(dec);return}const[I,J]=dec.split('_').map(Number);
  for(const t of o){const i=I*3+t.i,j=J*3+t.j;t.used=st.t;land.set(j*32+i,t);for(const w of workers)w.postMessage({land:{i,j,h:t.h,w:t.w}});t.w=null}lk=-1;
  if(land.size>81){const old=new Map();for(const[k,t]of land){const f=((k&31)/3|0)+'_'+((k>>5)/3|0);old.set(f,Math.max(old.get(f)||0,t.used))}for(const[f]of[...old].sort((a,b)=>a[1]-b[1]).slice(0,old.size-8)){if(f===dec)continue;lands.delete(f);const[I,J]=f.split('_').map(Number);for(let a=0;a<3;a++)for(let b=0;b<3;b++){const i=I*3+a,j=J*3+b;if(land.delete(j*32+i))for(const w of workers)w.postMessage({land:{i,j}})}}lk=-1}}
// tiles come in files of 3 x 3; each file is fetched once
"""),
("go.firstChild.textContent='Race leg 1'","go.firstChild.textContent='Race all ten legs'"),
("'oslo-terrain-view'","'oslo-simulator'",2),
])
s=open(D+'main.js').read()
i=s.index("{const px=im=>");j=s.index("Gfx.terrain(HT,v)}")+len("Gfx.terrain(HT,v)}")
s=s[:i]+"{const c=document.createElement('canvas');c.width=ro.width;c.height=ro.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(ro,0,0);const a=x.getImageData(0,0,ro.width,ro.height).data,d=new Uint16Array(ro.width*ro.height);for(let i=0;i<d.length;i++)d[i]=a[i*4]<<8|a[i*4+1];RG={d,nx:ro.width,ny:ro.height,s:31.25};Gfx.origin(m.grid[0],m.grid[1])}"+s[j:]
open(D+'main.js','w').write(s)
