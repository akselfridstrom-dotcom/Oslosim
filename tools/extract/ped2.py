from rt import *
with sync_playwright() as p:
    b,pg,L=start(p)
    for (nm,x,y) in [('Karl Johan',-420,360),('Olaf Ryes',470,1330),('Radhusplassen',-930,150)]:
        pg.evaluate(f"()=>{{const O=OSLO;O.begin();OSLO_RACE.S.mode='free';O.st.hold=false;O.pl.reset();O.pl.x={x};O.pl.y={y};O.st.free={{x:{x},y:{y}}};O.st.zoom=1.6;O.city.clear()}}")
        for i in range(6):load(pg)
        for v in(6,14,22):print(nm,v*3.6,'km/h',pg.evaluate("""(v)=>{const O=OSLO,c=O.city,pl=O.pl,W=O.world;pl.busy=1e9;for(let i=0;i<40;i++)O.tick(.05);let n=0,hit=0,dive=0,flee=0,tries=0,start=[];
        while(n<30&&tries++<400){const q=c.peds[Math.random()*c.peds.length|0];if(!q)break;const a=Math.random()*6.28,D=v*2+4,x0=q.x-Math.cos(a)*D,y0=q.y-Math.sin(a)*D;let ok=true;for(let k=0;k<D+8;k+=1.5){const m=W.mat(x0+Math.cos(a)*k,y0+Math.sin(a)*k);if(m===200||m===9)ok=false}if(!ok||q.st)continue;
         n++;pl.reset();pl.busy=0;pl.car={ty:0,c:[1,0,0],br:0};let h=0,d=0,f=0,t0=0;const T=(D+6)/v;
         for(let t=0;t<T;t+=.033){const u=v*t;pl.x=x0+Math.cos(a)*u;pl.y=y0+Math.sin(a)*u;pl.z=0;pl.a=a;pl.vx=Math.cos(a)*v;pl.vy=Math.sin(a)*v;pl.om=0;c.t+=0;c.step(.033,pl,O.cam,[...O.tiles.values()].filter(Boolean));if(q.st===1)f=1;if(q.st===3)d=1;if(sat(q.x,q.y,0,.2,.2,pl.x,pl.y,a,2.2,.88))h=1}
         hit+=h;dive+=d;flee+=f}
        pl.car=null;pl.busy=1e9;return{trials:n,fled:flee,dived:dive,touched:hit}}""",v),flush=True)
    print(L[:4]);b.close()
