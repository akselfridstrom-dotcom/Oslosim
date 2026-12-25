import sys,re;port=sys.argv[1];src=open('/home/claude/city/rt.py').read().replace('8126',port);exec(src)
P=[('Stortingsgata',-672,340),('Operagata',26,-105),('Radhusgata',-116,-40),('Henrik Ibsens gate',-1208,520),('Bygdoy alle',-1851,641)]
with sync_playwright() as p:
    b,pg,L=start(p)
    for n,x,y in P:
        pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false;const O=OSLO;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.busy=1e9;O.st.free={{x:{x},y:{y}}};O.st.zoom=2.2;O.city.clear();O.city.traffic=[];O.city.warm=false}}")
        for i in range(4):load(pg)
        print(port,n,pg.evaluate("""()=>{const O=OSLO,W=new Map(),R={cars:0,stuck:0,svc:0,svcStuck:0,max:0};for(let i=0;i<6000;i++){O.tick(.05);if(i%20)continue;
          for(const[L,k]of[[O.city.traffic,0],[O.city.svc,1]])for(const c of L){const x=k?c.mods[0].x:c.x,y=k?c.mods[0].y:c.y;if(Math.hypot(x-O.pl.x,y-O.pl.y)>250||(k&&c.mods[0].tun))continue;const q=W.get(c);if(!q||Math.hypot(q[0]-x,q[1]-y)>1.5)W.set(c,[x,y,O.st.t,k]);const t=O.st.t-(W.get(c)[2]);R.max=Math.max(R.max,t);if(k){R.svc++;R.svcStuck+=t>45}else{R.cars++;R.stuck+=t>45}}}return R}"""))
    b.close()
