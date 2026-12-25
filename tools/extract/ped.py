# pedestrians: how many are touched when a car is driven straight along pavements/streets, versus how many dodge
from rt import *
with sync_playwright() as p:
    b,pg,L=start(p)
    for (nm,x,y,a,v) in [('Karl Johan',-420,360,0,12),('Torggata',60,560,1.2,9),('Olaf Ryes',470,1330,1.6,14),('Stortorvet',-190,330,2.5,8)]:
        pg.evaluate(f"()=>{{const O=OSLO;O.begin();OSLO_RACE.S.mode='free';O.st.hold=false;O.pl.reset();O.pl.x={x};O.pl.y={y};O.pl.z=0;O.pl.busy=0;O.st.free=null;O.st.zoom=1;O.city.clear()}}")
        for i in range(6):load(pg)
        print(nm,pg.evaluate("""([a,v])=>{const O=OSLO,c=O.city,pl=O.pl;for(let i=0;i<60;i++)O.tick(.05);const near0=c.peds.filter(p=>Math.hypot(p.x-pl.x,p.y-pl.y)<120).length;
        let fled=new Set(),dive=new Set(),hit=new Set();const x0=pl.x,y0=pl.y;pl.car={ty:0,c:[1,0,0],br:0};
        // ghost driving in a line through whoever is there
        for(let i=0;i<30*10;i++){pl.a=a;pl.vx=Math.cos(a)*v;pl.vy=Math.sin(a)*v;pl.om=0;pl.hurt=null;pl.down=0;pl.car=pl.car||{ty:0,c:[1,0,0],br:0};O.tick(.033);
          for(const p of c.peds){if(p.st===1)fled.add(p);if(p.st===3)dive.add(p);const h=sat(p.x,p.y,0,.2,.2,pl.x,pl.y,pl.a,2.25,.92);if(h)hit.add(p)}}
        return{people_near:near0,fled:fled.size,dived:dive.size,touched:hit.size,moved:Math.round(Math.hypot(pl.x-x0,pl.y-y0))}}""",[a,v]))
    print(L[:4]);b.close()
