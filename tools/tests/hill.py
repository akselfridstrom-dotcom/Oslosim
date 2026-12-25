import sys;sys.path.insert(0,'/home/claude/city')
from rt import *
PTS=eval(sys.argv[1])
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=false;OSLO.pl.x=-415;OSLO.pl.y=-175}")
    for i in range(3):load(pg)
    # Slottsbakken: up towards the Palace and down again
    for ty,n in((None,'foot'),(8,'bike'),(9,'scooter'),(0,'car')):
        o=[]
        for (x,y,tx,ty_) in PTS:
            o.append(pg.evaluate("""([ty,x,y,tx,tY])=>{const O=OSLO,pl=O.pl,w=O.world;O.city.clear();pl.reset();pl.x=x;pl.y=y;pl.z=0;pl.vx=pl.vy=0;pl.a=Math.atan2(tY-y,tx-x);pl.car=ty===null?null:{ty,c:[.5,.5,.5]};const inp={up:1,down:0,left:0,right:0,brake:0,boost:0};if(ty===null){inp.up=Math.sin(pl.a);inp.right=Math.cos(pl.a)}let m=0,d0=w.hgt(x,y);O.city.traffic=[];for(let i=0;i<400;i++){if(Math.hypot(pl.x-x,pl.y-y)>85)break;pl.step(.033,inp);if(pl.car)pl.a=Math.atan2(tY-pl.y,tx-pl.x);m=Math.max(m,Math.hypot(pl.vx,pl.vy))}return[(m*3.6).toFixed(1),(w.hgt(pl.x,pl.y)-d0).toFixed(1),Math.hypot(pl.x-x,pl.y-y).toFixed(0),pl.hurt&&pl.hurt.why]}""",[ty,x,y,tx,ty_]))
        print(n,'up',o[0],'down',o[1])
    b.close()
