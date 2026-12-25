from rt import *
with sync_playwright() as p:
    b,pg,L=start(p,900,700);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false}")
    for i,(x,y) in enumerate([(-170,743),(-241,1037),(187,1035),(93,1042)]):
        pg.evaluate(f"()=>{{const O=OSLO;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.z=0;O.st.zoom=1;O.city.clear()}}");
        for _ in range(3):load(pg)
        pg.evaluate("()=>{for(let i=0;i<60;i++)OSLO.tick(.033)}");snap(pg,f'/tmp/s_k{i}.png')
        # can a player on foot get away in each of eight directions?
        print(x,y,pg.evaluate("""([x,y])=>{const O=OSLO,pl=O.pl,K=(c,d)=>dispatchEvent(new KeyboardEvent(d?'keydown':'keyup',{code:c})),o=[];for(const k of[['KeyW'],['KeyW','KeyD'],['KeyD'],['KeyD','KeyS'],['KeyS'],['KeyS','KeyA'],['KeyA'],['KeyA','KeyW']]){pl.reset();pl.x=x;pl.y=y;pl.z=0;for(const c of k)K(c,1);for(let i=0;i<120;i++)O.tick(.033);for(const c of k)K(c,0);o.push(Math.round(Math.hypot(pl.x-x,pl.y-y)))}return[o,O.world.mat(x,y),O.world.roof(x,y)]}""",[x,y]))
    b.close()
