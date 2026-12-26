# Deichman Bjørvika, measured in twelve photos and in the height scan. u from the south-west corner of the lower floors along the south front, v towards the north, z above the sea
import json,math,random,pickle,numpy as np
from shapely.geometry import Polygon,box as sbox
from base import ground,X0,Y0
src=open('/home/claude/city/stgen.py').read();exec(src[:src.index("S_,E_,W_=")].replace("from stground import OUT,INN,zroad,zup,f as interp",""))
C=dict(frost='#bccaca',frost2='#aabbbd',win='#7f9299',win2='#687a82',dark='#3a454b',line='#7d8b8f',sof='#a9adad',sof2='#a3a7a8',roof='#a9acab',roof2='#a3a6a5',glass='#27323a',warm='#9a7f57',warm2='#c2ae93',alu='#a3abad',mull='#8c9598',panel='#a8979a',grey='#5b5f63',conc='#a7a49c',ink='#f4f6f4',sign='#4a585c',iron='#17191b',deck='#8b7a68',yel='#d9b23c',haze='#b5ac9b')
PAL=list(C);ci=PAL.index
T=House((138.8,-169.5),-25.970012546);random.seed(3)
S5,S4,S3,B0,TOP=26.4,21.75,14.2,8.0,33.3
W0,O,SE,NE,NM,NW=(-45.6,38.9),(0,0),(30.1,0),(30.0,48.0),(4.3,46.8),(-40.1,47.8);SW=(-25.6,0)
def off(R,d): # move every side of a ring outwards by d (d may differ per side)
    n=len(R);A=[]
    for i in range(n):
        a,b=np.array(R[i],float),np.array(R[(i+1)%n],float);e=(b-a)/np.hypot(*(b-a));k=d[i] if isinstance(d,(list,tuple)) else d;A.append((a+np.array([e[1],-e[0]])*k,e))
    P=[]
    for i in range(n):
        (p,e),(q_,f)=A[i-1],A[i];D=e[0]*f[1]-e[1]*f[0];t=((q_[0]-p[0])*f[1]-(q_[1]-p[1])*f[0])/D if abs(D)>1e-6 else 0;P.append(tuple(p+e*t) if abs(D)>1e-6 else tuple(q_))
    return P
LOW=[O,SE,NE,NM,NW,W0];UP=[SW,SE,NE,NM,NW,W0] # both run round against the clock
topz=lambda u,v:float(np.interp(u,[-26,12,30],[33.3,35.0,33.5])) if v<1 else float(np.interp(u,[-40,4,30],[33.3,35.4,33.5])) if v>46 else 33.4
# ---- the panels: one shape per storey, repeated along the walls
def panel(z0,z1,kind,p):
    def draw(g):
        F=lambda c,a,b,s,t,d,m=23:g.poly(c,[[a,-.36*(1-(s-z0)/(z1-z0))-d,s],[b,-.36*(1-(s-z0)/(z1-z0))-d,s],[b,-.36*(1-(t-z0)/(z1-z0))-d,t],[a,-.36*(1-(t-z0)/(z1-z0))-d,t]],m)
        a,b=.27*p,.86*p;top=z1-.35;bot=z0+.85
        F({'w':'win','d':'dark','l':'warm2','f':'frost2'}[kind],a,b,bot,top,.02,24 if kind in'wd' else 40 if kind=='l' else 23)
        if kind=='w':F('win2',a,b,bot,bot+(top-bot)*.42,.026,24)
        F('line',-.018,.018,z0,z1,.05);n=max(3,round((z1-z0)/1.3))
        for i in range(n):z=z0+(z1-z0)*(i+.5)/n;F('mull',-.05,.05,z-.05,z+.05,.09)
        F('mull',.0,p,z0,z0+.09,.05);g.box('grey',-.09,.09,-.5,-.2,z0-.12,z0+.02)
    return draw
def storey(a,b,z0,z1,kinds=None,lit=.05,dark=.04):
    a,b=np.array(a,float),np.array(b,float);L=np.hypot(*(b-a));n=max(1,round((L-.5)/1.15));p=(L-.5)/n;e=(b-a)/L;ang=math.degrees(math.atan2(e[1],e[0]));by={}
    for i in range(n):
        x=.25+i*p;x_=random.random();k=kinds((i+.5)/n*L) if kinds else None;k=k or('l' if x_<lit else 'd' if x_<lit+dark else 'f' if x_<.3 else 'w');by.setdefault(k,[]).append((*(a+e*x),ang))
    for k,pl in by.items():group(pl,panel(z0,z1,k,p))
def ringwall(R,sides,z0,z1,c='frost',tz=None): # the sloping glass skin behind the panels
    Q=off(R,.36)
    for i in sides:
        j=(i+1)%len(R);a,b,A,B=R[i],R[j],Q[i],Q[j];n=1 if not tz else 6
        for k in range(n):
            f=lambda P,S,t:(P[0]+(S[0]-P[0])*t,P[1]+(S[1]-P[1])*t);s,t=k/n,(k+1)/n;p,q_,P,Q_=f(a,b,s),f(a,b,t),f(A,B,s),f(A,B,t);za,zb=(tz(*p),tz(*q_)) if tz else(z1,z1)
            zm=min(33.0,z1);T.poly(c,[[*P,z0],[*Q_,z0],[*q_,zm],[*p,zm]])
            if tz:T.poly(c,[[*p,zm],[*q_,zm],[*q_,zb],[*p,za]])
    return Q
# lower storeys all the way round
for z0,z1 in((B0,S3),(S3,S4)):
    ringwall(LOW,range(6),z0,z1)
    for i in range(6):
        k=None
        if z0==B0 and i==5:k=lambda d:'d' if 22<d<35 else None
        if z0==B0 and i==2:k=lambda d:'d' if 32<d+26*0<40 else None
        storey(LOW[i],LOW[(i+1)%6],z0,z1,k,lit=.12 if z0==B0 else .04)
# the storey below the top one: open towards the square only as far as the pivot
PV=35.15;L5=59.94;wp=lambda d:(W0[0]+(O[0]-W0[0])*d/L5,W0[1]+(O[1]-W0[1])*d/L5)
ringwall(LOW,range(5),S4,S5)
for i in range(1,5):storey(LOW[i],LOW[(i+1)%6],S4,S5,lit=.05)
storey(O,SE,S4,S5)
# ---- top storey
edge=[(0,3.68,26.35),(3.68,9.72,25.75),(9.72,15.67,25.25),(15.67,21.58,24.75),(21.58,27.47,24.2),(27.47,34.5,23.75),(34.5,43.72,23.4)];fold=[0,3.7,10.1,16.7,22.8,29.9,PV]
eL=math.dist(W0,SW);ep=lambda d:(W0[0]+(SW[0]-W0[0])*d/eL,W0[1]+(SW[1]-W0[1])*d/eL)
Q=ringwall(UP,range(1,5),S5,TOP,tz=topz)
for i in range(1,5):storey(UP[i],UP[(i+1)%6],S5,33.0,lit=.07)
# west side with its stepped lower edge
en=np.array([-(SW[1]-W0[1]),(SW[0]-W0[0])])/eL*-1
for a,b,z in edge:
    p,q_=ep(a),ep(b);P,Q_=[(x[0]+en[0]*.36,x[1]+en[1]*.36) for x in(p,q_)];T.poly('frost',[[*P,z],[*Q_,z],[*q_,33.0],[*p,33.0]]);T.poly('frost',[[*p,33.0],[*q_,33.0],[*q_,33.4],[*p,33.4]]);T.poly('mull',[[*P,z-.12],[*Q_,z-.12],[*Q_,z],[*P,z]])
    storey((p[0],p[1]),(q_[0],q_[1]),z,33.0,lit=.1)
# south side over the square: the lower edge falls from the wall to the corner
zs=lambda u:float(np.interp(u,[-25.6,0],[23.35,S4]))
Qs=off(UP,.36);n=6
for k in range(n):
    a,b=-25.6+25.6*k/n,-25.6+25.6*(k+1)/n;T.poly('frost',[[a-(.2 if k==0 else 0),-.36,zs(a)],[b,-.36,zs(b)],[b,0,33.0],[a,0,33.0]]);T.poly('frost',[[a,0,33.0],[b,0,33.0],[b,0,topz(b,0)],[a,0,topz(a,0)]])
    storey((a,0),(b,0),(zs(a)+zs(b))/2,33.0,lit=.05)
T.poly('frost',[[0,-.36,S5],[30.4,-.36,S5],[30.1,0,33.0],[0,0,33.0]])
for a,b in((0,12),(12,30.1)):T.poly('frost',[[a,0,33.0],[b,0,33.0],[b,0,topz(b,0)],[a,0,topz(a,0)]])
storey(O,SE,S5,33.0,lit=.05)
# glass rim along the roof
for i in range(6):
    a,b=np.array(UP[i],float),np.array(UP[(i+1)%6],float);L=np.hypot(*(b-a));e=(b-a)/L
    m=max(1,round(L/6))
    for k in range(m):
        p,q_=a+(b-a)*k/m,a+(b-a)*(k+1)/m;za,zb=topz(*p),topz(*q_);N_=np.array([e[1],-e[0]])*.06;T.poly('frost2',[[*(p+N_),za-.05],[*(q_+N_),zb-.05],[*(q_+N_),zb+.4],[*(p+N_),za+.4]]);T.poly('frost2',[[*(q_-N_),zb-.05],[*(p-N_),za-.05],[*(p-N_),za+.4],[*(q_-N_),zb+.4]])
# ---- the folded underside
def two(c,p): # one face, turned downwards (or towards the south-west when it is upright)
    x=[np.array(q_,float) for q_ in p];n=np.cross(x[1]-x[0],x[2]-x[0]);k=n[2] if abs(n[2])>.12*np.linalg.norm(n) else n[0]+n[1]*.4;T.poly(c,p if k<0 else p[::-1])
for i,(a,b,z) in enumerate(edge[:-1]):
    p,q_=ep(a),ep(b);r0,r1=wp(fold[i]),wp(fold[i+1]);two('sof' if i%2 else 'sof2',[[*p,z],[*q_,z],[*r1,z],[*r0,z]])
    nz=edge[i+1][2];two('sof2',[[*q_,z],[*q_,nz],[*r1,nz],[*r1,z]])
    ringz=max(z,S4);T.poly('frost',[[*r0,S4],[*r1,S4],[*r1,z],[*r0,z]]);m=max(1,round((fold[i+1]-fold[i])/1.1))
    for k in range(m):
        x,y=wp(fold[i]+(fold[i+1]-fold[i])*(k+.25)/m),wp(fold[i]+(fold[i+1]-fold[i])*(k+.85)/m);nn=np.array([-(O[1]-W0[1]),O[0]-W0[0]])/L5*-.03;x,y=np.array(x)+nn,np.array(y)+nn;T.poly('dark',[[*x,S4+.6],[*y,S4+.6],[*y,z-.25],[*x,z-.25]],24)
P=wp(PV);zc=23.4;pts=[(*ep(34.5),zc),(*ep(39),23.38),(*SW,23.35)]
for a,b in zip(pts,pts[1:]):two('sof',[[*P,zc],list(a),list(b)])
two('sof2',[[*P,zc],[*SW,23.35],[*P,S4]])
su=[(-25.6,0),(-17,0),(-9.5,0),(-4,0),(0,0)];wl=[P,wp(43),wp(50),wp(56),O]
for i in range(4):
    a,b=su[i],su[i+1];A,B=wl[i],wl[i+1];m0,m1=((a[0]+A[0])/2,(a[1]+A[1])/2),((b[0]+B[0])/2,(b[1]+B[1])/2);d=.55*(1-i/4);z=lambda p:zs(p[0])
    two('sof' if i%2 else 'sof2',[[*a,z(a)],[*b,z(b)],[*m1,(z(b)+S4)/2-d*.6],[*m0,(z(a)+S4)/2+.1]]);two('sof2' if i%2 else 'sof',[[*m0,(z(a)+S4)/2+.1],[*m1,(z(b)+S4)/2-d*.6],[*B,S4],[*A,S4]])
    two('sof2',[[*b,z(b)],[*m1,(z(b)+S4)/2+.1],[*m1,(z(b)+S4)/2-d*.6]])
# ---- roof from the scan
dm=np.load('dom_l.npy',mmap_mode='r');up=Polygon(UP)
def hz(u,v):
    if up.exterior.distance(sbox(u-.01,v-.01,u+.01,v+.01))<.6:return topz(u,v) if v<1 or v>46 else 33.4
    x,y=T.w(u,v);i,j=int(x-X0),int(y-Y0);return float(np.median(dm[j-1:j+2,i-1:i+2]))/20
for a in range(-48,33,8):
    for b in range(0,48,8):
        g=up.intersection(sbox(a,b,a+8,b+8))
        for g in([g] if g.geom_type=='Polygon' else getattr(g,'geoms',[])):
            if g.geom_type!='Polygon' or g.area<.3:continue
            p=list(g.exterior.coords)[:-1];p=p if g.exterior.is_ccw else p[::-1];c=g.centroid;zc_=hz(c.x,c.y)
            for s,t in zip(p,p[1:]+p[:1]):T.poly('roof' if (a//8+b//8)%2 else 'roof2',[[c.x,c.y,zc_],[*s,hz(*s)],[*t,hz(*t)]],23)
# ---- ground floor: glass behind the edge above
GF=[(-.6,1.4),(26.7,1.4),(26.7,45.0),(4.3,46.0),(-40,47.2),(-45.0,38.6)];zg=2.0
T.poly('sof',[[*p,B0] for p in off(LOW,.36)][::-1]);T.solid(GF)
def curtain(a,b,z0,z1,step,back='glass',warm=.3,frost=None):
    a,b=np.array(a,float),np.array(b,float);L=np.hypot(*(b-a));e=(b-a)/L;n=max(1,round(L/step));o=np.array([e[1],-e[0]]);f=lambda t,d:a+e*t+o*d
    for i in range(n):
        s,t=L*i/n,L*(i+1)/n;w=random.random()<warm;p,q_=f(s,0),f(t,0);T.poly('warm' if w else back,[[*p,z0],[*q_,z0],[*q_,z1],[*p,z1]],40 if w else 24)
        if frost:p,q_=f(s,.05),f(t,.05);T.poly('haze',[[*p,frost],[*q_,frost],[*q_,z1],[*p,z1]])
    w=FW(T,tuple(a),math.degrees(math.atan2(e[1],e[0])))
    for i in range(n+1):x=min(L-.04,max(.04,L*i/n));w.fl('alu',x-.04,x+.04,.09,z0,z1)
    for z in(z0+.05,(frost or 5.4),z1-.08):w.fl('mull',0,L,.1,z-.04,z+.05)
    return w,L
w,_=curtain(GF[1],(26.7,14),zg,B0,1.35,warm=.3)                       # café corner
w=FW(T,(26.7,14),90);w.fl('panel',0,8.5,0,zg,B0);[w.fl('grey',x,x+.03,.01,zg,B0) for x in(1.4,2.8,4.2,5.6,7)];w.fl('dark',4.4,6.4,.02,5.6,7.4,24)
curtain((26.7,22.5),(26.7,39),zg,B0,1.5,warm=.25);w=FW(T,(26.7,39),90);w.fl('panel',0,6,0,zg,B0)
curtain((26.7,45.0),(4.3,46.0),zg,B0,1.3,warm=.3);curtain((4.3,46),(-9,46.3),zg,B0,1.3,warm=.35);curtain((-9,46.3),(-40,47.2),zg,B0,1.3,warm=.4,frost=5.3)
curtain((-40,47.2),(-45,38.6),zg,B0,1.0,warm=.3,frost=5.3)
wn=lambda d:tuple(np.array(GF[5])+(np.array(GF[0])-np.array(GF[5]))*d/59)
curtain(wn(0),wn(20),zg,B0,1.35,warm=.35,frost=5.4);curtain(wn(20),wn(35),zg,B0,1.05,warm=.3);curtain(wn(35),wn(59),5.9,B0,1.3,warm=.3)
FONT.update({'D':[(0,0,0,1),(0,1,.5,1),(.5,1,.9,.7),(.9,.7,.9,.3),(.9,.3,.5,0),(.5,0,0,0)],'C':[(.95,.85,.55,1),(.55,1,.1,.75),(.1,.75,.1,.25),(.1,.25,.55,0),(.55,0,.95,.15)],'H':[(0,0,0,1),(1,0,1,1),(0,.5,1,.5)],'M':[(0,0,0,1),(0,1,.5,.35),(.5,.35,1,1),(1,1,1,0)],'I':[(.5,0,.5,1)]})
def sign(a,ang,L=4.4,z=4.95):
    w=FW(T,a,ang);w.bx('sign',-1.4,L+.3,0,.5,z,z+1.0);w.fl('iron',.1,L,.505,z+.08,z+.92);text(w,'DEICHMAN',L/2+.05,z+.27,.46,.52,'ink',.16,.3)
# the low building along the street and in front, with a terrace on top
AN=[(-40.2,-.2),(26.7,-.2),(26.7,1.6),(-.6,1.6),wn(33.5),(-32.2,12.9),(-41.2,7.8)]
T.solid(AN);T.poly('deck',[[*p,5.95] for p in AN[:4]],30);T.poly('deck',[[*AN[0],5.95],[*AN[3],5.95],[*AN[4],5.95],[*AN[5],5.95],[*AN[6],5.95]],30)
curtain(AN[0],(-10,-.2),zg,5.3,1.2,warm=.35);w=FW(T,(-10,-.2),0);w.fl('grey',0,14.5,0,zg,5.3);[w.fl('dark',x,x+.03,.01,zg,5.3) for x in(2.9,5.8,8.7,11.6)];curtain((4.5,-.2),(26.7,-.2),zg,4.95,1.5,warm=.4)
curtain(AN[1],AN[2],zg,5.3,.9,warm=.3);curtain(AN[4],AN[5],zg,5.3,1.2,warm=.3);curtain(AN[5],AN[6],zg,5.3,1.2,warm=.45);curtain(AN[6],AN[0],zg,5.3,1.15,warm=.45)
for a,b in((AN[0],AN[1]),(AN[1],AN[2]),(AN[4],AN[5]),(AN[5],AN[6]),(AN[6],AN[0])):
    L=math.dist(a,b);w=FW(T,a,math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])));w.bx('alu',0,L,-.3,.12,5.3,6.0)
    if a!=AN[1]:w.fl('frost2',0,L,-.25,6.0,6.95);w.fl('mull',0,L,-.24,6.93,7.0)
sign((21.6,-.2),0);ww=np.array(wn(33.2))+np.array([-.2,.1]);sign(tuple(np.array(wn(28.8))),-40.5)
sign((9.5,46.15),180-2)
# benches in front, planters and the technical box in the corner of the square
for a,b in((3,9),(10.5,17)):
    p,q_=np.array(wn(a)),np.array(wn(b));L=np.hypot(*(q_-p));e=(q_-p)/L;w=FW(T,tuple(p),math.degrees(math.atan2(e[1],e[0])));g=T.g(*w.at(L/2,2.2)[:2]);w.bx('conc',0,L,1.8,2.5,g-.3,g+.42)
g=T.g(-46,46);T.box('alu',-48.6,-44.4,45.4,47.7,g-.3,g+3.1)
for i in range(22):x=-48.6+i*.2;T.box('mull',x,x+.05,45.36,45.4,g,g+3.1);T.box('mull',x,x+.05,47.7,47.74,g,g+3.1)
for i in range(16):T.box('mull',-48.63,-44.37,45.35,47.75,g+.1+i*.19,g+.13+i*.19)
T.solid([(-48.6,45.4),(-44.4,45.4),(-44.4,47.7),(-48.6,47.7)])
# ---- everything together
mid=pickle.load(open('/home/claude/build/mid.pkl','rb'))['out'];F='/home/claude/site3/data/homes.json';H=[h for h in json.load(open(F)) if h.get('n')!='dk']
cen=lambda i:[round(float(v),2) for v in np.array(mid[i]['p'].exterior.coords)[:-1].mean(0)]
def finish(T,H,n,host,gone_,tile,**kw):
    used=[]
    def walk(L,fn):
        for p in L:
            if p[0]=='I':walk(p[2],fn);continue
            j=0 if isinstance(p[0],int) else 1 if p[0] in('C','L') else 2 if p[0]=='G' else None
            if j is not None:fn(p,j)
    walk(T.P,lambda p,j:used.append(p[j]));used=sorted(set(used));new={k:i for i,k in enumerate(used)};walk(T.P,lambda p,j:p.__setitem__(j,new[p[j]]))
    H.append(dict(n=n,t=tile,c=cen(host),o=[round(float(x),3) for x in T.o],a=round(T.a,4),pal=[C[PAL[k]] for k in used],parts=T.P,gone=[cen(i) for i in gone_],**kw))
if __name__=='__main__':
    ids=[99536,135533,135952,135953,135954];print('centres',cen(135955),[cen(i) for i in ids])
    finish(T,H,'dk',135955,ids,'7_7',low=1.0);s=json.dumps(H,separators=(',',':'));open(F,'w').write(s);print(len(T.P),'parts',len(s)//1000,'kB')
