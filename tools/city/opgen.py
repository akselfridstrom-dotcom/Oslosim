# The Opera House, measured in twenty photos and in the height scan. All parts are given straight in the model's grid (metres), z above the sea
import json,math,random,numpy as np
src=open('/home/claude/city/dkgen.py').read();a_=src.index("C=dict(");exec(src[:a_].replace("from base import ground,X0,Y0","from base import ground"))
import opground as og
from shapely.geometry import Polygon,Point,LineString
C=dict(marb='#a5abad',marb2='#a2a8aa',marb3='#a3a9ab',joint='#8a9193',gran='#9a9e9e',gran2='#8c9191',grj='#aeb3b3',alu='#aab3b8',alu2='#9da6aa',alul='#7f898e',dark='#20282d',win='#2d3a42',win2='#3d4d57',teal='#4f6b75',teal2='#668089',teal3='#486570',mull='#39444a',wood='#5b4030',wood2='#674836',wood3='#4d3628',band='#e48a35',lite='#e3c48c',lite2='#cfae78',col='#d5d0c2',lou='#4b4742',lou2='#9b8f7c',perf='#6d777d',perf2='#8b959a',sof='#8f8a80',sofd='#59544e',warm='#94805c',stage='#b4bcc0',stagel='#98a2a7',door='#a9b2b6',ink='#e9ecec',black='#15191b')
PAL=list(C);ci=PAL.index;random.seed(11)
T=House((0,0),0);z=og.z
A_=(165.5,-224.5);B_=(219.9,-243.5);WN=(99.7,-201.9);H1=(108.6,-264.2);H2=(100.6,-293.0);R1=(65.2,-257.6);R0=(58.5,-286.4)
S1,S2,S3=(214.1,-361.1),(192.6,-350.8),(170,-340.0);P1,P3=(269.3,-264.9),(259.4,-299.2);Q1,Q2=(241.5,-374.4),(259.6,-312.3);Q1b,Q2b=(238.0,-372.7),(256.0,-310.6)
ST=[(141.3,-303.7),(163,-314.1),(176.1,-286.9),(154.4,-276.5)];TW=[(181.6,-271.1),(200,-280),(209.9,-259.6),(191.5,-250.7)]
v2=lambda p:np.array(p,float);dist=lambda a,b:float(np.hypot(*(v2(b)-v2(a))));ang=lambda a,b:math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
def wall(a,b):w=FW(T,tuple(a),ang(a,b));w.L=dist(a,b);w.a=v2(a);w.e=(v2(b)-v2(a))/w.L;w.n=np.array([w.e[1],-w.e[0]]);return w   # outside is to the right of the direction a -> b
def pt(w,s,d=0):return w.a+w.e*s+w.n*d
def quad(w,c,s0,s1,d0,d1,zz,m=23): # zz: heights at s0 bottom, s1 bottom, s1 top, s0 top; d0 depth below, d1 depth above
    p=[pt(w,s0,d0),pt(w,s1,d0),pt(w,s1,d1),pt(w,s0,d1)];T.poly(c,[[*p[i],zz[i]] for i in range(4)],m)
def flat(c,P,zz,m=23): # a level or sloping face seen from above
    A=sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)));Q=[[*p,q] for p,q in zip(P,zz)];T.poly(c,Q if A>0 else Q[::-1],m)
def under(c,P,zz,m=23):
    A=sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)));Q=[[*p,q] for p,q in zip(P,zz)];T.poly(c,Q if A<0 else Q[::-1],m)
# ---------- the marble that can be walked on
def ground_poly(p,c,step=None):
    for g in(p.geoms if p.geom_type.startswith('Multi') else [p]):
        q=list(g.exterior.coords)[:-1];q=q if g.exterior.is_ccw else q[::-1];T.P.append(['G',39,ci(c),[[r3(float(x)),r3(float(y))] for x,y in q]])
from shapely.ops import triangulate,unary_union
r3=lambda x:round(x,2)
def tiles(p,c,step=26): # cut into convex pieces
    b=p.bounds
    for x in np.arange(b[0],b[2],step):
        for y in np.arange(b[1],b[3],step):
            g=p.intersection(Polygon([(x,y),(x+step,y),(x+step,y+step),(x,y+step)]))
            for h in getattr(g,'geoms',[g]):
                if h.geom_type!='Polygon' or h.area<.2:continue
                if h.convex_hull.area-h.area<.05:ground_poly(h,c)
                else:
                    for t in triangulate(h):
                        if h.buffer(.02).contains(t.centroid) and t.intersection(h).area>.95*t.area:ground_poly(t,c)
holes=unary_union([Polygon(ST),Polygon(TW)]);W_=unary_union([og.P[k] for k in og.WALK]).buffer(.05).buffer(-.05);tiles(W_.difference(holes),'marb')
# the edge of a roof: a raised marble rim, the band under it and a gutter with light along the inside
sm=lambda S,Z:np.polyval(np.polyfit(S,Z,2 if len(S)>4 else 1),S)
def rim(k,a,b,wd=6.0,up=.42,fas=1.8,light=False,solid=True,cut0=0,cut1=0,c='marb2',step=7,prof=None):
    w=wall(a,b);n=max(1,round(w.L/step));S=np.linspace(0,w.L,n+1);Zo=sm(S,z(k,*np.array([pt(w,s) for s in S]).T))+up;Zi=sm(S,z(k,*np.array([pt(w,s,-wd) for s in S]).T))+up
    if prof:q=np.interp(S,*zip(*prof));Zi=q+(Zi-Zo);Zo=q
    I=lambda s,i:s if 0<i<n else s+(cut0 if i==0 else -cut1)
    for i in range(n):
        s,t=S[i],S[i+1];si,ti=I(s,i),I(t,i+1);p=[pt(w,s),pt(w,t),pt(w,ti,-wd),pt(w,si,-wd)];flat(c,p,[Zo[i],Zo[i+1],Zi[i+1],Zi[i]])
        quad(w,'marb2',s,t,0,0,[Zo[i]-fas,Zo[i+1]-fas,Zo[i+1],Zo[i]])
        q=wall(p[2],p[3]);T.poly('marb',[[*p[2],Zi[i+1]-3],[*p[3],Zi[i]-3],[*p[3],Zi[i]],[*p[2],Zi[i+1]]])
        if light:o=w.n*-.03;T.poly('lite',[[*(p[2]+o),Zi[i+1]-up+.03],[*(p[3]+o),Zi[i]-up+.03],[*(p[3]+o),Zi[i]-up+.17],[*(p[2]+o),Zi[i+1]-up+.17]],40)
        T.poly('joint',[[*pt(w,s,.01),Zo[i]-fas],[*pt(w,s+.04,.01),Zo[i]-fas],[*pt(w,s+.04,.01),Zo[i]],[*pt(w,s,.01),Zo[i]]])
    if solid:line(pt(w,cut0,-wd+.1),pt(w,w.L-cut1,-wd+.1))
    return w,S,Zo
def line(a,b):T.P.append(['S',[[r3(float(a[0])),r3(float(a[1]))],[r3(float(b[0])),r3(float(b[1]))]]])
# ---------- glass front of the foyer: warm timber walls and leaning columns behind clear glass, sun blinds above
def foyer(w,ztop,zbot,s0,s1,deep=2.6,g=.7,step=6.95,blind=None,cols=True,seed=1,bc='lou'):
    n=max(1,round((s1-s0)/step));S=np.linspace(s0,s1,n+1);random.seed(seed)
    for i in range(n):
        s,t=S[i],S[i+1];a,b,c,d=ztop(s),ztop(t),zbot(t),zbot(s);quad(w,'wood' if i%2 else 'wood3',s,t,-deep,-deep,[d-.3,c-.3,b,a],40)
        m=6
        for j in range(m): # timber boards
            x=s+(t-s)*j/m;y=s+(t-s)*(j+.5)/m;f=lambda q:((ztop(q)-.1),zbot(q));quad(w,'wood2',x,y,-deep+.03,-deep+.03,[f(x)[1],f(y)[1],f(y)[0],f(x)[0]],40)
        for lv in(5.6,8.4,11.2): # the lit edges of the balconies
            q0,q1=lv+.02*(s-s0)*0,lv
            if min(a,b)>lv+1.2 and max(c,d)<lv-.6:quad(w,'band',s,t,-deep+.3,-deep+.3,[lv-.1,lv-.1,lv+.12,lv+.12],40)
        under('lite2' if min(a,b)<13.5 else 'sofd',[pt(w,s,-deep),pt(w,t,-deep),pt(w,t,0),pt(w,s,0)],[a,b,b,a],40 if min(a,b)<13.5 else 23)
        if cols and i%2==0 and a-d>2.5:
            x=s+(t-s)*.55;le=(.09 if i%4 else -.09)*(ztop(x)-zbot(x));T.P.append(['C',ci('col'),23,[*map(r3,map(float,pt(w,x,-1.7))),r3(zbot(x)-.2)],[*map(r3,map(float,pt(w,x+le,-1.5))),r3(ztop(x))],.36,.62,6])
        # frame of the glass
        for j in range(3):
            x=s+(t-s)*j/3;hw=.16 if j==0 else .035;quad(w,'black' if j==0 else 'mull',x-hw,x+hw,-g+.02,-g+.02,[zbot(x)-.2]*2+[ztop(x)]*2)
        for lv in np.arange(4.6,18,2.35):
            if max(a,b)<lv:continue
            # keep to the part of the bay that is between the ground and the roof
            xs=[x for x in np.linspace(s,t,8) if zbot(x)<lv<ztop(x)]
            if len(xs)>1:quad(w,'mull',xs[0],xs[-1],-g+.03,-g+.03,[lv-.05]*2+[lv+.05]*2)
        if blind:
            lo=blind
            for lv in np.arange(lo,20,.46):
                xs=[x for x in np.linspace(s,t,10) if zbot(x)<lv<ztop(x)-.05]
                if len(xs)>1:quad(w,bc,xs[0],xs[-1],-g+.1,-g+.1,[lv]*2+[lv+.2]*2)
UP=.42;FA=1.9
# north side of the big ramp, from the low tip to the north corner
TIP=9.0
w,S,Zo=rim('R',(A_[0]-(A_[0]-R1[0])*(1-0),A_[1]-(A_[1]-R1[1])),A_,light=True,cut0=11,cut1=4) if 0 else (None,)*3
def edge(k,a,b,**q):return rim(k,a,b,**q)
wR=wall(A_,R1);Lr=wR.L   # runs downhill; its outside is towards the north only when read from A to the tip
top_=lambda s:float(np.interp(s,SR,ZR));SR=np.linspace(0,Lr,15);ZR=sm(SR,z('R',*np.array([pt(wR,s) for s in SR]).T))+UP
aT,aF=np.linspace(0,50.2,8),None;ZT=z('T',*np.array([pt(wR,s) for s in aT]).T)
bot_=lambda s:max(2.85,float(np.interp(s,aT,ZT))) if s<50.2 else max(2.85,float(np.interp(s,[50.2,Lr],[3.0,3.2])))
TE=88.0   # where the band meets the ground
rim('R',A_,pt(wR,TE),light=True,cut0=6,fas=FA)
rim('R',pt(wR,TE),R1,light=True,fas=3.2,cut1=6)
foyer(wR,lambda s:top_(s)-FA,bot_,.6,TE,blind=11.4,seed=2);line(pt(wR,0,-.6),pt(wR,TE,-.6));line(pt(wR,TE,-.6),pt(wR,TE,0));line(pt(wR,TE,0),R1)
line(R1,pt(wR,Lr-6,-5.9))
# the beam over the doors, with the slanted end, and the bright patterned walls beside it
wR.fl('mull',36,71.6,.12,4.62,5.12);T.poly('mull',[[*pt(wR,71.6,.12),5.12],[*pt(wR,69.0,.12),2.8],[*pt(wR,69.9,.12),2.8],[*pt(wR,72.9,.12),5.12]]);quad(wR,'mull',36,71.6,-.7,.12,[5.12]*4)
FONT.update({'O':[(.1,0,.9,0),(.9,0,.9,1),(.9,1,.1,1),(.1,1,.1,0)],'P':[(0,0,0,1),(0,1,.8,1),(.8,1,.8,.5),(.8,.5,0,.5)],'E':[(0,0,0,1),(0,1,.85,1),(0,.5,.7,.5),(0,0,.85,0)],'R':[(0,0,0,1),(0,1,.8,1),(.8,1,.8,.5),(.8,.5,0,.5),(.35,.5,.9,0)],'A':[(0,0,.5,1),(.5,1,1,0),(.2,.4,.8,.4)],'N':[(0,0,0,1),(0,1,.9,0),(.9,0,.9,1)]})
for i,ch in enumerate('OPERAEN'):
    for x0,y0,x1,y1 in FONT[ch]:
        X,Y,U,V=50+i*2.1+x0*.27,4.72+y0*.3,50+i*2.1+x1*.27,4.72+y1*.3;l=math.hypot(U-X,V-Y) or 1;nx,ny=-(V-Y)/l*.028,(U-X)/l*.028;T.poly('ink',[[*pt(wR,X-nx,.14),Y-ny],[*pt(wR,U-nx,.14),V-ny],[*pt(wR,U+nx,.14),V+ny],[*pt(wR,X+nx,.14),Y+ny]])
def hexes(g):
    for i in range(4):
        for j in range(3):x=.28+i*.56+(j%2)*.28;h=.26+j*.5;g.poly('lite2',[[x+.21*math.cos(math.radians(q)),-.02,h+.21*math.sin(math.radians(q))] for q in range(0,360,60)],40)
pl=[]
for s in np.arange(73.2,TE-2.6,2.24):
    n=max(1,int((top_(s+2.2)-FA-2.9)/1.5));q=pt(wR,s,-1.0)
    quad(wR,'lite',s,s+2.2,-1.0,-1.0,[2.8,2.8,top_(s+2.2)-FA,top_(s)-FA],40)
    if n:pl+=[(float(q[0]),float(q[1]),ang(A_,R1))]
if pl:
    def hx(g):g.poly('lite',[[0,-.01,2.9],[.01,-.01,2.9],[.01,-.01,2.92]],40);[g.poly('lite2',[[.28+i*.56+(j%2)*.28+.2*math.cos(math.radians(q)),-.02,3.2+j*.5+.2*math.sin(math.radians(q))] for q in range(0,360,60)],40) for i in range(4) for j in range(3)]
    group(pl[:5],hx)
# ---------- the lower ramp on the canal: a stone wall with the restaurant's windows in it
wT=wall(A_,WN);sT=np.linspace(0,wT.L,11);zT=z('T',*np.array([pt(wT,s) for s in sT]).T);tT=lambda s:float(np.interp(s,sT,zT))+.12
rim('T',A_,WN,up=.34,fas=.5,light=True,cut0=4,wd=5.6,c='marb')
def stone(w,s0,s1,zb,zt,ops=(),c='gran',cell=2.4,m=23):
    cuts=sorted({s0,s1,*[o[0] for o in ops],*[o[1] for o in ops],*np.linspace(s0,s1,max(2,int((s1-s0)/8)+1)).tolist()})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.01:continue
        o=[q for q in ops if q[0]<=a+.001 and q[1]>=b-.001]
        if o:quad(w,c,a,b,0,0,[zb(a),zb(b),o[0][2],o[0][2]],m);quad(w,c,a,b,0,0,[o[0][3],o[0][3],zt(b),zt(a)],m)
        else:quad(w,c,a,b,0,0,[zb(a),zb(b),zt(b),zt(a)],m)
    # joints
    for lv in np.arange(-.4,20,.98):
        xs=[x for x in np.linspace(s0,s1,40) if zb(x)<lv<zt(x)-.1]
        if len(xs)<2:continue
        seg=[(xs[0],xs[-1])]
        for q in ops:
            if q[2]-.02<lv<q[3]+.02:seg=[p for a,b in seg for p in((a,min(b,q[0])),(max(a,q[1]),b)) if p[1]-p[0]>.1]
        for a,b in seg:quad(w,'grj',a,b,.012,.012,[lv-.012]*2+[lv+.02]*2)
        o=0
        for a,b in seg:
            for x in np.arange(a+(cell*.5 if int(round(lv/.98))%2 else cell),b,cell):
                h=min(.98,zt(x)-.05-lv)
                if h>.2 and not any(q[0]<x<q[1] and lv+h>q[2] and lv<q[3] for q in ops):quad(w,'grj',x-.012,x+.02,.012,.012,[lv]*2+[lv+h]*2)
stone(wT,0,wT.L,lambda s:-1.2,tT,[(.4,11.6,2.4,4.6),(21,44.2,2.65,4.1)]);line(A_,WN)
for a,b in((WN,(93.6,-199.8)),((79.6,-194.9),(61,-188.6)),((61,-188.6),(59.1,-187.9))):
    w=wall(a,b);f=lambda s:float(z('F',*pt(w,s)))+.1;stone(w,0,w.L,lambda s:-1.2,f)
    if w.L>3.2:rim('F',a,b,up=.1,fas=.3,wd=4.6,c='marb')
def recess(w,s0,s1,zb,zt,d,n,back,fr='mull',lit=.4,side='gran2'):
    quad(w,side,s0,s1,-d,0,[zt]*4) if 0 else under(side,[pt(w,s0,-d),pt(w,s1,-d),pt(w,s1,0),pt(w,s0,0)],[zt]*4);flat(side,[pt(w,s0,-d),pt(w,s1,-d),pt(w,s1,0),pt(w,s0,0)],[zb]*4)
    for s,f in((s0,1),(s1,-1)):
        p,q=pt(w,s,-d),pt(w,s,0);Q=[[*p,zb],[*q,zb],[*q,zt],[*p,zt]];T.poly(side,Q if f>0 else Q[::-1])
        T.poly(side,Q[::-1] if f>0 else Q)
    for i in range(n):
        a,b=s0+(s1-s0)*i/n,s0+(s1-s0)*(i+1)/n;L=random.random()<lit;w.fl('warm' if L else back,a,b,-d+.02,zb,zt,40 if L else 24);w.fl(fr,a-.05,a+.05,-d+.06,zb,zt)
recess(wT,.4,11.6,2.4,4.6,1.0,8,'win',lit=.7);recess(wT,21,44.2,2.65,4.1,.35,14,'dark',lit=.25)
wT.bx('perf',17.8,20,0,.03,6.8,7.6)
# steps down to the canal beside the entrance
g0=2.35
for i in range(9):wT.bx('dark',11.8+i*.95,11.8+(i+1)*.95,.1,5.2,-.6,g0-.24*(i+1))
# ---------- north side towards the street: stone wall that rises as the roof does, louvred glass between them
wB=wall(B_,A_);LB=wB.L;tb=lambda s:float(np.interp(LB-s,[0,56],[12.1,19.9]));zuS=np.linspace(0,LB,6);zuZ=z('U',*np.array([pt(wB,s) for s in zuS]).T)+UP;tu=lambda s:float(np.interp(s,zuS,zuZ))
rim('U',B_,A_,light=True,fas=FA,cut1=6);under('sofd',[pt(wB,0,-2),pt(wB,LB,-2),pt(wB,LB),pt(wB,0)],[tu(0)-FA,tu(LB)-FA,tu(LB)-FA,tu(0)-FA])
stone(wB,0,LB,lambda s:1.5,tb,[(6.4,LB-.3,2.4,4.3)]);line(B_,A_);recess(wB,6.4,LB-.3,2.4,4.3,.45,16,'gran2',fr='gran',lit=0)
n=10
for i in range(n):
    a,b=LB*i/n,LB*(i+1)/n
    if tu(a)-FA-tb(a)<.1 and tu(b)-FA-tb(b)<.1:continue
    quad(wB,'win',a,b,-.5,-.5,[min(tb(a),tu(a)-FA),tb(b),tu(b)-FA,tu(a)-FA],24);quad(wB,'mull',b-.12,b,-.45,-.45,[tb(b)]*2+[tu(b)-FA]*2)
for lv in np.arange(12.2,19,.46):
    xs=[x for x in np.linspace(2,LB-.2,30) if tb(x)<lv<tu(x)-FA-.05]
    if len(xs)>1:quad(wB,'lou2',xs[0],xs[-1],-.38,-.38,[lv]*2+[lv+.2]*2)
# ---------- the glass hall
HP=[H1,H2,(140,-311.95),(170,-326.8),(190.2,-337.2)]
def hallside(k,a,b,bay,end=None,inset0=0,inset1=0,cols=0,rows=4,balc=False,s1=None):
    w=wall(a,b);n=max(1,round(w.L/bay));S=np.linspace(0,w.L,n+1);zt=sm(S,z('H',*np.array([pt(w,s,-.3) for s in S]).T))+UP;zb=z('R',*np.array([pt(w,s,.6) for s in S]).T)-.1
    IN=1.7
    rnd=random.Random(7)
    for i in range(n):
        s,t=S[i],S[i+1]
        a0,b0,a1,b1=zb[i],zb[i+1],zt[i]-FA,zt[i+1]-FA
        if a1-a0<.15 and b1-b0<.15:continue
        a1,b1=max(a1,a0+.02),max(b1,b0+.02);d=lambda z_,lo,hi:-.45-(IN-.45)*(hi-z_)/max(hi-lo,1) if hi-lo>2 else -.45
        H_=14.0;dd=lambda z_,hi:-.45-min(IN,(hi-z_)/H_*IN)
        x=lambda s_,z_,hi:s_+(min(inset0,(hi-z_)/H_*inset0) if s_<1e-6 else -min(inset1,(hi-z_)/H_*inset1) if s_>w.L-1e-6 else 0)
        P=lambda s_,z_,hi,o=0:[*pt(w,x(s_,z_,hi),dd(z_,hi)+o),z_]
        c=['teal','teal2','teal3'][rnd.randrange(3)] if 0 else 'teal';T.poly(c,[P(s,a0,a1),P(t,b0,b1),P(t,b1,b1),P(s,a1,a1)],24)
        T.poly('mull',[P(s,a0,a1,.05),[P(s,a0,a1,.05)[0]+w.e[0]*.09,P(s,a0,a1,.05)[1]+w.e[1]*.09,a0],[P(s,a1,a1,.05)[0]+w.e[0]*.09,P(s,a1,a1,.05)[1]+w.e[1]*.09,a1],P(s,a1,a1,.05)])
        for j in range(1,rows+1):
            lv=lambda hi:hi-j*2.75
            if lv(a1)>a0+.3 and lv(b1)>b0+.3:T.poly('mull',[P(s,lv(a1)-.04,a1,.055),P(t,lv(b1)-.04,b1,.055),P(t,lv(b1)+.05,b1,.055),P(s,lv(a1)+.05,a1,.055)])
        for lv,cc,hh in balc or():
            if lv<min(a1,b1)-1 and lv>max(a0,b0)+.2 and s>w.L*balc_[0]-1e-6 and t<w.L*balc_[1]+1e-6:
                m=(s+t)/2/w.L;bow=lambda q:-.9*(2*(q/w.L-.5))**2;T.poly(cc,[P(s,lv+bow(s),a1,.03),P(t,lv+bow(t),b1,.03),P(t,lv+hh+bow(t),b1,.03),P(s,lv+hh+bow(s),a1,.03)],40)
    for q in range(cols):
        s=w.L*(q+.5)/cols;l=(1.0 if q%2 else -1.0);hi=float(np.interp(s,S,zt))-FA;lo=float(np.interp(s,S,zb));f=lambda s_,z_,o:[*pt(w,s_,dd2(z_,hi)+o),z_];dd2=lambda z_,h:-.45-min(IN,(h-z_)/14*IN);T.poly('col',[f(s-.3-l,lo,.035),f(s+.3-l,lo,.035),f(s+.45+l*.4,hi,.035),f(s-.45+l*.4,hi,.035)])
    rim('H',a,b,up=.42,fas=FA,wd=7.0,cut0=7 if inset0 else 0,cut1=7 if inset1 else 0,light=False)
    under('sof',[pt(w,0,-2.3),pt(w,w.L,-2.3),pt(w,w.L),pt(w,0)],[zt[0]-FA,zt[-1]-FA,zt[-1]-FA,zt[0]-FA])
    return w,S,zt,zb
balc_=(.12,.88)
w1,_,_,_=hallside('W',H1,H2,2.0,inset0=1.6,inset1=1.6,cols=4,balc=[(19.2,'band',.28),(18.2,'wood2',.95),(15.9,'band',.28),(14.9,'wood2',.95),(12.4,'band',.22)])
line(pt(w1,1.3,-1.6),pt(w1,w1.L-1.3,-1.6))
HE=(166.0,-259.5);wN=wall(HE,H1)
balc_=(.55,.97);w2,Sx,ztx,zbx=hallside('N',HE,H1,2.1,inset1=1.6,balc=[(18.2,'band',.26),(15.2,'band',.26)])
hs=Sx[np.argmax(ztx-FA-zbx>.2)];line(pt(w2,0,-1.0),pt(w2,w2.L-1.3,-1.6))
HS=(176.0,-330.0);balc_=(.03,.4);w3,Sy,zty,zby=hallside('S',H2,HS,2.1,inset0=1.6,balc=[(18.2,'band',.26),(15.2,'band',.26)]);line(pt(w3,1.3,-1.6),pt(w3,w3.L,-1.0))
# ---------- stage tower and the lower tower behind it: white metal in long boards
def tower(R,z1,zb,c,l,step=.72,m=23):
    T.solid(R);flat('alu2',R,[z1-.05]*4,22)
    for i in range(4):
        w=wall(R[i],R[(i+1)%4]);w.fl(c,0,w.L,0,zb,z1,m);[w.fl(l,0,w.L,.015,h,h+.035) for h in np.arange(zb+.3,z1-.2,step)]
        for h in np.arange(zb,z1,step*1):
            for x in np.arange(random.random()*5,w.L,6.1):w.fl(l,x,x+.03,.014,h+.3,min(h+.3+step,z1))
tower(ST,36.2,19.5,'stage','stagel');tower(TW,26.6,19.5,'stage','stagel')
T.P.append(['C',ci('dark'),23,[144,-302.6,36.2],[144,-302.6,41.0],.07,.03,4])
# ---------- workshops and offices: blocks in patterned aluminium
def clad(w,s0,s1,zb,zt,step=.72,c='alu'):
    f=(lambda s:zt) if not callable(zt) else zt;quad(w,c,s0,s1,0,0,[zb,zb,f(s1),f(s0)])
    for h in np.arange(zb+.36,min(f(s0),f(s1))-.05,step):w.fl('alul',s0,s1,.012,h,h+.035)
def panes(w,s0,s1,zb,zt,n,lit=0,d=.02,warm='warm',c=('win','win2'),gm=24):
    for i in range(n):
        a,b=s0+(s1-s0)*i/n,s0+(s1-s0)*(i+1)/n;L=random.random()<lit;w.fl(warm if L else c[random.random()<.35],a,b,d,zb,zt,40 if L else gm);w.fl('mull',a-.04,a+.04,d+.03,zb,zt)
    w.fl('mull',s1-.05,s1+.02,d+.03,zb,zt);w.fl('mull',s0,s1,d+.035,zb-.03,zb+.05);w.fl('mull',s0,s1,d+.035,zt-.05,zt+.03)
def grille(w,s0,s1,zb,zt,groups,rows,seed=3): # panels of punched metal, some more open than others
    q=random.Random(seed);g=(s1-s0)/groups
    for i in range(groups):
        a=s0+g*i+.08;b=s0+g*(i+1)-.08;w.fl('alul',a,b,.02,zb,zt);r=(zt-zb)/rows
        for j in range(rows):
            m=3
            for k in range(m):w.fl('perf' if q.random()<.6 else 'perf2',a+(b-a)*k/m,a+(b-a)*(k+1)/m,.03,zb+r*j+.05,zb+r*(j+1)-.05)
def roof(R,h,c='alu2'):
    p=Polygon(R);p=p if p.exterior.is_ccw else Polygon(R[::-1])
    for t in triangulate(p):
        if p.buffer(.01).contains(t.centroid) and t.intersection(p).area>.95*t.area:q=list(t.exterior.coords)[:3];flat(c,q,[h]*3,22)
# north-east workshop
NE=[(218.6,-279.5),(257.7,-298.5),P3,P1,(220.9,-241.5),B_,(220.6,-243.7)];roof(NE,17.2);T.solid([(253.7,-296.6),P3,P1,B_]) if 0 else None
line(P3,P1);line(P1,B_)
w=wall(P1,B_);L=w.L;clad(w,0,9.7,1.5,17.3);w.fl('door',.6,3.1,.02,2.4,4.7);[w.fl('alul',x,x+.05,.04,2.4,4.7) for x in(.6,1.85,3.05)];w.fl('alul',.6,3.1,.04,4.68,4.74)
w.fl('alu',9.7,L,0,1.5,3.5);w.bx('sofd',9.7,L,-.5,-.45,3.5,6.0);panes(w,9.7,L,3.5,6.0,26,lit=.35,d=-.35);under('sof',[pt(w,9.7,-.5),pt(w,L,-.5),pt(w,L),pt(w,9.7)],[6.0]*4)
zz=[6.0,7.3,7.9,9.2,9.75,11.1,11.65,12.9,13.5,14.2]
for i in range(0,9,2):clad(w,9.7,L,zz[i],zz[i+1],step=.62)
for i in range(1,8,2):panes(w,9.7,L,zz[i],zz[i+1],22,lit=.1,d=-.08)
panes(w,9.7,L,14.2,17.25,23,d=-.15,c=('teal','teal3'));[w.fl('mull',x,x+.12,-.1,14.2,17.25) for x in np.arange(9.7,L,5.8)];w.fl('alu',9.7,L,.02,17.15,17.35)
w=wall(P3,P1);L=w.L;K=lambda a,b:(L-b,L-a)  # distances were measured from the north corner
clad(w,0,L,1.5,17.3);panes(w,*K(5.3,6.6),5.1,13.3,1,c=('win','win'));[w.fl('mull',*K(5.3,6.6),.06,h,h+.06) for h in(6.4,7.9,9.6,11.5)];w.fl('door',*K(5.35,6.55),.03,2.5,5.05);w.fl('perf',*K(5.3,7),.03,14.2,14.75)
grille(w,*K(12.7,27),14.4,16.15,4,4);panes(w,*K(13.2,L-.2),11.9,13.3,11);w.fl('win',*K(13.2,L-.2),.03,10.4,11.9,24);panes(w,*K(13.2,L-.2),8.75,10.4,14,lit=.12);w.fl('black',*K(20.1,L-.2),.02,2.5,5.7,24);panes(w,*K(20.1,28),2.9,5.5,5,lit=.15,d=.03);w.fl('perf2',*K(9,20),.03,4.6,5.05)
# low link and the middle
MIDR=[(217.9,-292.8),(248.6,-307.2),(253.7,-296.6),(218.6,-279.5)];roof(MIDR,16.0);w=wall((248.6,-307.2),(253.7,-296.6));clad(w,0,w.L,1.5,16.0);w.fl('win',.8,1.9,.03,7,13,24);w.fl('win2',1.2,8,.03,2.4,5.6);T.poly('alu',[[253.7,-296.6,1.5],[257.7,-298.5,1.5],[257.7,-298.5,17.2],[253.7,-296.6,17.2]]);T.poly('alu',[[257.7,-298.5,1.5],[259.4,-299.2,1.5],[259.4,-299.2,17.2],[257.7,-298.5,17.2]])
line((248.6,-307.2),(253.7,-296.6));line((253.7,-296.6),P3);w=wall((248.6,-307.2),(252.7,-309.1))
# south-east block
SE=[S1,Q1b,Q2b,(252.7,-309.1),(217.9,-292.8),(216.8,-312.1),(230.4,-318.7),(218.6,-343.1),(215.1,-341.4)];roof(SE,19.95)
panes_=lambda *a,**k:panes(*a,**{**k,'gm':23})
w=wall(Q1b,Q2b);L=w.L
panes_(w,.4,L,2.5,5.3,30,lit=.3,d=-.3);w.fl('black',0,L,-.7,1.5,5.4);clad(w,0,L,5.3,7.2,c='alu');panes_(w,.9,L,7.2,8.95,34,lit=.12);clad(w,0,L,8.95,10.95);w.fl('alu',0,.9,0,7.2,8.95);panes_(w,0,L,10.95,12.85,30,lit=.22,d=-.6);line(Q1b,Q2b)
flat('alu',[pt(w,0,-.7),pt(w,L,-.7),pt(w,L),pt(w,0)],[10.95]*4)
# its top floor hangs out over the street: deep balconies behind a frame
n1,n2=Q1,Q2;w=wall(n1,n2);L=w.L;_w=wall(Q1b,Q2b);under('sofd',[tuple(pt(_w,_w.L,-.9)),tuple(pt(_w,0,-.9)),Q1b,Q1,Q2,Q2b],[12.8]*6);[T.poly('warm',[[x-.3,y-.3,12.77],[x-.3,y+.3,12.77],[x+.3,y+.3,12.77],[x+.3,y-.3,12.77]],40) for x,y in[pt(w,s,-1.8) for s in np.arange(4,L,7.2)]]
w.fl('alu',0,L,0,12.8,14.05);[w.fl('alul',0,L,.012,h,h+.035) for h in(13.2,13.7)];w.fl('alu',0,L,0,18.75,20.1);[w.fl('alul',0,L,.012,h,h+.035) for h in(19.2,19.65)]
for a,b,k in((0,.9,0),(.9,16,1),(16,17.3,0),(17.3,21.6,1),(21.6,30,2),(30,30.6,0),(30.6,45.5,1),(45.5,46.6,0),(46.6,61,1),(61,L,0)):
    if k==0:w.fl('alu',a,b,0,14.05,18.75);[w.fl('alul',a,b,.012,h,h+.035) for h in(14.6,15.3,16,16.7,17.4,18.1)]
    elif k==2:panes_(w,a,b,14.05,18.75,5,d=-.15,c=('teal','teal3'))
    else:
        d=3.0;panes_(w,a,b,14.05,18.75,max(2,round((b-a)/2)),d=-d,c=('win','win2'),lit=0);under('sofd',[pt(w,a,-d),pt(w,b,-d),pt(w,b),pt(w,a)],[18.75]*4);flat('sof',[pt(w,a,-d),pt(w,b,-d),pt(w,b),pt(w,a)],[14.05]*4)
        for s,f in((a,1),(b,-1)):Q=[[*pt(w,s,-d),14.05],[*pt(w,s),14.05],[*pt(w,s),18.75],[*pt(w,s,-d),18.75]];T.poly('sofd',Q if f>0 else Q[::-1]);T.poly('sofd',Q[::-1] if f>0 else Q)
        w.fl('teal2',a,b,-.12,14.05,15.3)
flat('alu2',[Q2b,Q1b,Q1,Q2],[20.1]*4,22)
w=wall(Q2,Q2b) if 0 else wall(Q2b,Q2);w.fl('alu',0,w.L,0,12.8,20.1);T.poly('alu',[[*Q2b,12.8],[*Q2,12.8],[*Q2,20.1],[*Q2b,20.1]]);T.poly('alu',[[*Q2,12.8],[*Q2b,12.8],[*Q2b,20.1],[*Q2,20.1]])
w=wall((252.7,-309.1),Q2b);T.poly('alu',[[*Q2b,1.5],[252.7,-309.1,1.5],[252.7,-309.1,19.95],[*Q2b,19.95]]);line((248.6,-307.2),Q2b)
# upper block round the yard
CR=[(192.6,-330.6),(218.6,-343.1),(246.2,-356.5),(253.9,-330.0),(204.3,-306.2),(203.4,-308.1),(229.5,-320.5),(218.8,-342.7),(193.1,-330.4)];up_=Polygon([(218.6,-343.1),(246.2,-356.5),(253.9,-330.0),(230.0,-318.5)]);roof(list(up_.exterior.coords)[:-1],24.4)
u=list(up_.exterior.coords)[:-1]
for i in range(4):w=wall(u[i],u[(i+1)%4]);clad(w,0,w.L,19.5 if i!=3 else 3,24.5)
YD=[(193.1,-330.4),(218.8,-342.7),(230,-319.6),(204.3,-307.2)]
for i in(0,1,2,3):w=wall(YD[(i+1)%4],YD[i]);clad(w,0,w.L,2,21.3 if i!=1 else 19.9,step=1.4);panes(w,1,w.L-1,5,6.6,8);panes(w,1,w.L-1,9,10.6,8);panes(w,1,w.L-1,13,14.6,8)
# ---------- south side along the promenade
w=wall(S1,Q1b);L=w.L;K=lambda a,b:(L-b,L-a)
w.fl('black',0,L,-.4,1.5,5.4);panes(w,0,L-.3,2.4,5.2,14,lit=.3,d=-.3);clad(w,0,L,5.2,6.5);panes(w,*K(1.0,L),6.5,8.75,16,lit=.08);w.fl('alu',L-1,L,0,6.5,8.75);clad(w,0,L,8.75,10.6);panes(w,*K(.5,L),10.6,12.3,17,lit=.12);clad(w,0,L,12.3,19.95);w.fl('alu',L-.5,L,0,10.6,12.3);grille(w,*K(1.8,12.6),13.75,17.3,3,5,4);grille(w,*K(16.7,24.2),13.75,17.3,2,5,5);line(S1,Q1b)
T.poly('alu',[[*Q1b,12.8],[*Q1,12.8],[*Q1,20.1],[*Q1b,20.1]])
wS=wall(R0,S1);LS=wS.L;D=dist(S1,S3);wa=wall(S3,S1);LA=wa.L   # R0..S3 is the sloping part, S3..S1 the upper roof
dw=lambda s:LA-s   # measured from S1 going west
w=wa;zu=np.linspace(0,LA,8);zuu=z('U',*np.array([pt(w,s) for s in zu]).T)+UP;_s=np.linspace(0,dist(R0,S3),14);zuu[0]=np.polyval(np.polyfit(_s,z('R',*np.array([pt(wall(R0,S3),q) for q in _s]).T),2),_s[-1])+UP;tuS=lambda s:float(np.interp(s,zu,zuu))
CL=LA  # cladding covers the whole of this part and ten metres more
w.fl('black',0,LA,-.4,1.5,5.1);panes(w,0,LA,2.5,4.95,24,lit=.3,d=-.3);clad(w,0,LA,5.0,6.5);
a,b=0,LA-33.8;panes(w,a,LA-46.4 if 0 else b,6.5,8.45,8,lit=.05);panes(w,b,LA,6.5,8.45,18,lit=.05);clad(w,0,LA,8.45,10.2);panes(w,0,b,10.2,12.1,8,lit=.05);panes(w,b,LA,10.2,12.1,15,lit=.95)
top2=lambda s:tuS(s)-1.7
for i in range(8):
    s,t=LA*i/8,LA*(i+1)/8;st=min(top2(s),19.4+max(0,(s-26)*.0)),min(top2(t),19.4);clad(w,s,t,12.1,lambda q,A=s,B=t,a=st[0],b=st[1]:a if abs(q-A)<1e-6 else b)
    if top2(t)>19.5:quad(w,'win',s,t,-.35,-.35,[min(19.4,top2(s)),19.4,top2(t),top2(s)],24);[quad(w,'mull',x,x+.06,-.3,-.3,[19.35]*2+[top2(x)]*2) for x in np.linspace(s,t,4)[:-1] if top2(x)>19.45]
grille(w,.6,LA-34.4,13.9,16.6,3,4,6);grille(w,LA-33,LA-4.6,13.7,16.9,7,5,7)
w.fl('black',LA-3.6,LA,.02,14.2,17.0,24);w.fl('alu2',LA-3.6,LA,.03,14.05,14.2)
rim('U',S3,S1,light=True,fas=1.7,prof=list(zip(zu,zuu)));_e=wall(S1,(215.1,-341.4));_z=float(zuu[-1]);quad(_e,'marb2',0,6.4,0,0,[_z-5,_z-5,_z,_z]);line(S3,S1);under('sofd',[pt(w,0,-1),pt(w,LA,-1),pt(w,LA),pt(w,0)],[top2(0),top2(LA),top2(LA),top2(0)])
w=wall(R0,S3);L3=w.L;sr=np.linspace(0,L3,14);zr=sm(sr,z('R',*np.array([pt(w,s) for s in sr]).T))+UP;tr=lambda s:float(np.interp(s,sr,zr))-1.7
c0=L3-10.1   # ten metres of cladding west of the corner of the upper roof
w.fl('black',c0,L3,-.4,1.5,5.1);panes(w,c0,L3,2.5,4.95,4,lit=.7,d=-.3)
clad(w,c0,L3,5.0,lambda s:tr(s));grille(w,L3-4.4,L3-.6,6.5,8.4,1,3,8);grille(w,L3-4.4,L3-.6,10.2,12.2,1,3,9);grille(w,L3-4.4,L3-.6,14.0,min(16.6,tr(L3-4.4)-.3),1,3,10)
for q,cu in((pt(w,c0),1),):T.poly('alu',[[*pt(w,c0,-2.6),2],[*pt(w,c0),2],[*pt(w,c0),tr(c0)],[*pt(w,c0,-2.6),tr(c0)]][::-1])
TS=14.0;foyer(w,tr,lambda s:2.7,TS,c0,g=.35,blind=5.2,seed=5,cols=True,bc='lou2');w.fl('win',TS+6,c0,-.36,2.6,5.0,24)
rim('R',pt(w,TS),S3,light=True,fas=1.7);rim('R',R0,pt(w,TS),light=True,fas=3.2,cut0=6);line(R0,S3);line(R0,pt(w,6,-5.9))
# the low stone wall with grilles along the promenade
for a,b in((c0-34,c0-2.5),):
    n=6
    for i in range(n):s,t=a+(b-a)*i/n,a+(b-a)*(i+1)/n;g=og.z('F',*pt(w,(s+t)/2,4));w.bx('marb2',s,t,3.6,4.7,g-.6,g+1.05);w.fl('perf',s+1.4,s+3.2,4.72,g+.3,g+.85)
    T.solid([tuple(pt(w,a,3.6)),tuple(pt(w,b,3.6)),tuple(pt(w,b,4.7)),tuple(pt(w,a,4.7))])
# where the big roof meets the blocks behind it: the edge above them and the yard
for a,b in((( 218.6,-279.5),B_),((217.2,-305.5),(218.6,-279.5)),(tuple(pt(wall(S1,(215.1,-341.4)),6.4)),(215.1,-341.4)),((192.6,-330.6),(204.3,-306.2)),((204.3,-306.2),(217.2,-312.3)),((215.1,-341.4),(192.6,-330.6))):rim('U',a,b,light=False,fas=5.8,wd=3.6)
line(A_,A_)
# ---------- together with the rest
if __name__=='__main__':
    F='/home/claude/site3/data/homes.json';src2=open('/home/claude/city/dkgen.py').read();i=src2.index("# ---- everything together");exec(src2[i:src2.index("if __name__")].replace("!='dk'","!='op'"))
    I=og.PC;ids=[v for k,v in I.items() if k!='ST'];print('centres',cen(I['ST']),[cen(i) for i in ids])
    T.P=[p for p in T.P if not(p[0]=='S' and p[1][0]==p[1][1])]
    cir=lambda P,r,st=5:[[round(float(a[0]+(b[0]-a[0])*t),1),round(float(a[1]+(b[1]-a[1])*t),1),r] for a,b in zip(P,P[1:]) for t in np.arange(0,1,st/dist(a,b))]
    finish(T,H,'op',I['ST'],ids,'7_7',low=1.0,bar=cir([A_,R1,R0,S3,S2,S1,Q1b],3.2)+cir([A_,WN],3.2)+cir([A_,B_,P1,P3,Q2b,Q1b],2.5),quay=cir([(163,-223),WN],3.5)+cir([(59.1,-187.9),(39.1,-257.8),(36.8,-257.3),(30.7,-286.8),(75,-308.3)],5));s=json.dumps(H,separators=(',',':'));open(F,'w').write(s);print(len(T.P),'parts',len(json.dumps(H[-1]))//1000,'of',len(s)//1000,'kB')
