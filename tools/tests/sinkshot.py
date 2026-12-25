import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
from PIL import Image
# drive off the quay near a place and photograph how it goes down
x,y,ty,v,zoom=[float(a) for a in sys.argv[1:6]];o=sys.argv[6:];ty=int(ty)
with sync_playwright() as p:
    b,pg,L=start(p,900,640);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    pg.evaluate(f"()=>{{const O=OSLO;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.busy=1e9;O.st.zoom={zoom};O.st.light={2 if 'night' in o else 0};O.st.tilt={'true' if 'tilt' in o else 'false'};O.city.clear()}}")
    for i in range(4):load(pg)
    # nearest quay: a dry point with deep water ahead for 14 m
    r=pg.evaluate("""([ty,v])=>{const O=OSLO,W=O.world,p=O.pl;let B=null;for(let r=4;r<160&&!B;r+=3)for(let k=0;k<24&&!B;k++){const x=p.x+Math.cos(k*.2618)*r,y=p.y+Math.sin(k*.2618)*r;for(let h=0;h<16&&!B;h++){const a=h*.3927,c=Math.cos(a),s=Math.sin(a);if([-10,-8,-6,-4,-2,0].every(d=>{const m=W.mat(x+c*d,y+s*d);return m!==9&&m!==200})&&[4,6,8,10,12,14,16,18].every(d=>W.deep(x+c*d,y+s*d)))B=[x-c*9,y-s*9,a]}}
      if(!B)return null;p.reset();p.x=B[0];p.y=B[1];p.a=B[2];p.z=0;if(ty>=0){p.car={ty,c:[.7,.05,.03],br:0};p.vx=Math.cos(p.a)*v;p.vy=Math.sin(p.a)*v}O.city.traffic=[];O.cam.x=p.x;O.cam.y=p.y;return B}""",[ty,v]);print(r)
    I=[];tt=[.2,.6,1.1,1.6,2.2,3.0];done=0
    if ty<0:pg.evaluate("a=>{const c=Math.cos(a),s=Math.sin(a),K=(k,d)=>dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:k}));K('KeyD',c>.35);K('KeyA',c<-.35);K('KeyW',s>.35);K('KeyS',s<-.35)}",r[2])
    else:pg.evaluate("()=>dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW'}))")
    print('wet after',pg.evaluate("()=>{let i=0;for(;i<300&&!OSLO.pl.wet;i++)OSLO.tick(.02);return[i*.02,OSLO.pl.wet&&1,OSLO.pl.hurt]}"))
    t=0
    for q in tt:
        while t<q:pg.evaluate("()=>OSLO.tick(.02)");t+=.02
        snap(pg,f'/tmp/sk.png');I.append(Image.open('/tmp/sk.png').convert('RGB'))
    c=Image.new('RGB',(2700,1280))
    for i,a in enumerate(I):c.paste(a,((i%3)*900,(i//3)*640))
    c.save('/home/claude/city/sink.jpg',quality=88);print(pg.evaluate("()=>[OSLO.pl.wet,OSLO.pl.down,OSLO.pl.z]"),L[:4]);b.close()
