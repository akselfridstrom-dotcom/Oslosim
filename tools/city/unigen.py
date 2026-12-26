# Universitetsplassen: Domus Media, Domus Bibliotheca, the steps, the statues and the square, measured in photos and in the height scan.
# Every house has its own axes: u along the front from the left corner, v into the house, z above the sea
import json,math,random,numpy as np
from base import ground
C=dict(wall='#c8c1b3',pan='#c0b9ab',trim='#cec8bb',shade='#a9a398',plinth='#c5beb1',glass='#27303a',bar='#23272b',black='#17181b',blind='#2b2d31',warm='#c98f45',cream='#dba96c',brown='#5a3526',dado='#7c3b2a',lamp='#ffd38a',sand='#a08a7b',sandl='#ad9789',cap='#22252d',bronze='#26302f',roof='#59626a',orn='#c2c6c9',granite='#76564b',gran2='#634539',stone='#7a6a62',iron='#17191b',green='#24453f',verd='#47695f',verd2='#38564e',hedge='#40342b',purple='#7d6ba6',door='#1d2529',red='#7c5b4f',grey='#8f8d85')
PAL=list(C);ci=PAL.index;r=lambda v:round(float(v),3)
Z0,BD,CP,EN=8.0,12.62,22.1,24.38   # bottom, top of the plinth, top of the pilasters, top of the cornice
class House:
    dz=0 # the whole house up or down
    def __init__(s,o,a):s.o,s.a,s.P=o,a,[];t=math.radians(a);s.c,s.s=math.cos(t),math.sin(t)
    def w(s,u,v):return s.o[0]+u*s.c-v*s.s,s.o[1]+u*s.s+v*s.c
    def g(s,u,v):return float(ground(*s.w(u,v)))-s.dz
    def box(s,c,u0,u1,v0,v1,z0,z1,m=23):s.P.append([ci(c),m,r(min(u0,u1)),r(max(u0,u1)),r(min(v0,v1)),r(max(v0,v1)),r(z0+s.dz),r(z1+s.dz)])
    def poly(s,c,p,m=23):s.P.append([ci(c),m,[[r(q[0]),r(q[1]),r(q[2]+s.dz)] for q in p]])
    def prism(s,c,p,off,m=23):
        q=[[a+b for a,b in zip(x,off)] for x in p];s.poly(c,p,m);s.poly(c,q[::-1],m)
        for i in range(len(p)):j=(i+1)%len(p);s.poly(c,[p[j],p[i],q[i],q[j]],m)
    def tube(s,c,a,b,ra,rb,n=8,m=23,g=0,sq=1):s.P.append(['C',ci(c),m,[r(a[0]),r(a[1]),r(a[2]+s.dz)],[r(b[0]),r(b[1]),r(b[2]+s.dz)],r(ra),r(rb),n]+([g,sq] if g or sq!=1 else []))
    def lathe(s,c,u,v,R,n=12,m=23,sq=1):s.P.append(['L',ci(c),m,r(u),r(v),[[r(a),r(b+s.dz)] for a,b in R],n,sq])
    def ball(s,c,u,v,z,R,n=8,m=23,h=None,k=5):h=h or R;s.lathe(c,u,v,[[max(0,R*math.sin(math.pi*i/k)),z-h*math.cos(math.pi*i/k)] for i in range(k+1)],n,m)
    def ground_(s,c,p,m):s.P.append(['G',m,ci(c),[[r(a),r(b)] for a,b in p]])
    def solid(s,p):s.P.append(['S',[[r(a),r(b)] for a,b in p]])
class Wall: # one side of a house: a runs along it, d is how far a part stands out
    def __init__(s,h,f,b):s.h,s.f,s.b=h,f,b
    def at(s,a,d,z=0):f,b=s.f,s.b;return[a,b-d,z] if f=='S' else[a,b+d,z] if f=='N' else[b-d,a,z] if f=='W' else[b+d,a,z]
    def bx(s,c,a0,a1,d0,d1,z0,z1,m=23):p,q=s.at(a0,d0),s.at(a1,d1);s.h.box(c,p[0],q[0],p[1],q[1],z0,z1,m)
    def fl(s,c,a0,a1,d,z0,z1,m=23):
        p=[s.at(a0,d,z0),s.at(a1,d,z0),s.at(a1,d,z1),s.at(a0,d,z1)];s.h.poly(c,p if s.f in'SE' else p[::-1],m)
    def ln(s,z,a0,a1,d,c='shade',h=.03):s.fl(c,a0,a1,d+.004,z,z+h)
    def pane(s,a0,a1,z0,z1,d=-.36,lit=0,blind=0,nx=3,nz=4,box=True):
        s.fl('warm' if lit else 'glass',a0,a1,d,z0,z1,40 if lit else 24);t=.05;w=(a1-a0)
        for i in range(nx+1):x=a0+(w-t)*i/nx;s.fl('bar',x,x+t,d+.012,z0,z1)
        for i in range(nz+1):z=z0+(z1-z0-t)*i/nz;s.fl('bar',a0,a1,d+.014,z,z+t)
        if box:s.bx('black',a0,a1,d,d+.14,z1-.36,z1)
        if blind:
            zb=z1-.36-(z1-z0-.36)*blind;s.fl('blind',a0,a1,d+.05,zb,z1-.3)
            for i in range(int((z1-.36-zb)/.2)):s.fl('black',a0,a1,d+.054,zb+i*.2,zb+i*.2+.05)
    def pil(s,a0,a1,split=None):
        s.bx('wall',a0,a1,-.5,0,BD,CP);s.bx('trim',a0-.07,a1+.07,-.3,.07,BD,BD+.17);s.bx('trim',a0-.03,a1+.03,-.3,.035,BD+.17,BD+.27)
        s.bx('trim',a0-.03,a1+.03,-.3,.04,21.66,21.76);s.bx('trim',a0-.07,a1+.07,-.3,.09,21.76,21.92);s.bx('trim',a0-.12,a1+.12,-.3,.16,21.92,CP)
        if split:s.fl('shade',split-.03,split+.03,.004,BD+.3,21.6)
    def bay(s,c,w=1.45,rec=1.92,lit=(0,0),blind=(0,0),n=1,base=True,box=True):
        # one opening between two pilasters, or n narrow ones side by side
        L,R=c-rec/2,c+rec/2;D=-.13
        for z0,z1 in((BD,13.45),(16.82,18.42),(21.8,CP)):s.bx('pan',L,R,-.5,D,z0,z1)
        s.bx('trim',L,R,D,.0,17.36,17.50);s.bx('trim',L,R,D,-.05,17.24,17.36);s.bx('trim',L,R,D,-.07,17.50,17.56)
        for z in(13.05,17.95,18.18,16.98):s.ln(z,L,R,D)
        k=(rec-n*w)/(n+1)
        for i in range(n+1):
            x=L+i*(k+w)
            for z0,z1 in((13.45,16.82),(18.42,21.8)):s.bx('wall',x,x+k,-.5,D-.02,z0,z1);s.bx('trim',x-(.05 if i else 0),x+k+(.05 if i<n else 0),-.3,D+.05,z1-.24,z1-.08)
        for i in range(n):
            x=L+k+i*(k+w)
            for j,(z0,z1) in enumerate(((13.45,16.82),(18.42,21.8))):s.pane(x,x+w,z0,z1,lit=lit[j],blind=blind[j],nx=3 if n==1 else 1,box=box);s.bx('trim',x-.05,x+w+.05,-.4,D+.05,z0-.08,z0+.01)
            if base:x0=x+(.1 if n==1 else 0);s.fl('black',x0,x+w-(.1 if n==1 else 0),.105,10.85,11.85);s.fl('glass',x0+.1,x+w-(.2 if n==1 else .1),.11,10.93,11.78,24)
    def plinth(s,a0,a1,e0=0,e1=0,foot=None):
        s.bx('plinth',a0-.1*e0,a1+.1*e1,-.5,.10,Z0,12.3);s.bx('trim',a0-.2*e0,a1+.2*e1,-.5,.20,12.3,12.48);s.bx('trim',a0-.13*e0,a1+.13*e1,-.5,.13,12.48,BD)
        for z in(11.25,11.95):s.ln(z,a0,a1,.10)
        if foot:s.bx('red',a0-.17*e0,a1+.17*e1,-.4,.17,Z0,foot)
    def back(s,a0,a1):s.bx('wall',a0,a1,-1.2,-.42,BD-.2,24.3)
    def entab(s,a0,a1,e0=0,e1=0,cor=True,lion=2.6,off=0):
        b=lambda c,d,z0,z1:s.bx(c,a0-d*e0,a1+d*e1,-.6,d,z0,z1)
        b('wall',.02,CP,22.36);b('wall',.05,22.36,22.62);b('wall',.09,22.62,22.80);b('trim',.18,22.80,22.92);b('wall',.02,22.92,23.72);b('trim',.12,23.66,23.80)
        if not cor:return
        b('trim',.95,23.80,24.10);b('trim',1.05,24.10,24.24);b('trim',1.12,24.24,EN)
        p=[s.at(a0-1.1*e0,1.1,EN+.005),s.at(a1+1.1*e1,1.1,EN+.005),s.at(a1-.3*e1,-.3,24.8),s.at(a0+.3*e0,-.3,24.8)];s.h.poly('roof',p if s.f in'SE' else p[::-1],21)
        n=max(1,round((a1-a0)/lion))
        for i in range(n):x,y,_=s.at(a0+(a1-a0)*(i+.5)/n,1.14);s.h.ball('orn',x,y,24.2,.15,6,23,None,4)
    def pipe(s,a,z0=10.6):x,y,_=s.at(a,.09);s.h.tube('trim',[x,y,z0],[x,y,23.8],.07,.07,6)
def palmette(h,u,v,z,s,c='orn'): # the grey leaf on a gable
    N=9;h.box('iron',u-s*.5,u+s*.5,v-.2,v+.2,z-.12,z)
    for i in range(N):
        t=math.pi*(i+.5)/N;l=s*(.62+.38*math.sin(t)**1.5);x,y=math.cos(t),math.sin(t);w=.22*s
        q=[[u,z],[u+x*l*.6+y*w,z+y*l*.6-x*w],[u+x*l,z+y*l],[u+x*l*.6-y*w,z+y*l*.6+x*w]];d=.05+.02*(i%2)
        h.poly(c,[[a,v-d,b] for a,b in q]);h.poly(c,[[a,v+d,b] for a,b in q][::-1])
    h.ball(c,u,v-.05,z+.2*s,.17*s,8)
def lamp(h,u,v,z,H=3.0):
    h.lathe('iron',u,v,[[.26,z],[.26,z+.08],[.16,z+.2],[.2,z+.35],[.08,z+.6],[.05,z+H-.45],[.11,z+H-.36],[.05,z+H-.3]],8);h.ball('lamp',u,v,z+H-.08,.24,10,40)
def bench(h,u,v,a='u'):
    z=h.g(u,v)
    for i in range(3):h.box('green',u-1.1,u+1.1,v-.42+i*.14,v-.31+i*.14,z+.42,z+.46)
    for i in range(3):h.box('green',u-1.1,u+1.1,v+.03,v+.07,z+.52+i*.14,z+.63+i*.14)
    for x in(-1,0,1):h.box('iron',u+x-.03,u+x+.03,v-.4,v-.34,z-.1,z+.43);h.box('iron',u+x-.03,u+x+.03,v+.05,v+.1,z-.1,z+.92)
def hedge(h,u0,u1,v0,v1,H=.8):
    n=max(1,round((u1-u0)/4))
    for i in range(n):a,b=u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n;z=h.g((a+b)/2,(v0+v1)/2);h.box('hedge',a,b,v0,v1,z-.6,z+H,29)
def gable(h,u0,u1,v,e,t,front,top,deep,wing=.0): # sloping cornices and the triangle between them. e: height at the corners, t: at the top
    m=(u0+u1)/2;h.poly(front,[[u0+.5,v+.35,e-.02],[u1-.5,v+.35,e-.02],[m,v+.35,t-.2]])
    for x0,x1 in((u0,m),(u1,m)):
        for c,h0,h1,d in((front,-.42,-.18,.55),(front,-.2,.02,.85),(top,0.0,.16,1.0)):
            p=[[x0,v-d+.35-.35,e+h0],[x1,v-d,t+h0],[x1,v-d,t+h1],[x0,v-d,e+h1]];h.prism(c,p if x0<x1 else p[::-1],[0,d+.4,0])
    a=[[u0,v-1.0,e+.17],[m,v-1.0,t+.17],[m,deep,t+.17],[u0,deep,e+.17]];h.poly('roof',[a[0],a[1],a[2],a[3]][::-1],21);b=[[u1,v-1.0,e+.17],[m,v-1.0,t+.17],[m,deep,t+.17],[u1,deep,e+.17]];h.poly('roof',b,21)
def figure(h,u,v,z,arm,k=1.0): # a man in a long coat, looking towards Karl Johans gate. arm: which side reaches out
    c,d='verd','verd2';T=lambda a,b,ra,rb,n=8,q=c:h.tube(q,[u+a[0]*k,v+a[1]*k,z+a[2]*k],[u+b[0]*k,v+b[1]*k,z+b[2]*k],ra*k,rb*k,n)
    h.box(d,u-.62*k,u+.62*k,v-.62*k,v+.62*k,z,z+.1*k)
    for s in(-1,1):T((s*.17,-.02-.06*s,.08),(s*.15,.0,1.25),.12,.17,8,d);T((s*.17,.08,.13),(s*.2,-.3,.12),.11,.08,6,d)
    h.lathe(c,u,v+.03*k,[[.30*k,z+.75*k],[.40*k,z+.8*k],[.33*k,z+1.5*k],[.31*k,z+1.7*k],[.40*k,z+2.2*k],[.37*k,z+2.38*k],[.13*k,z+2.52*k],[.11*k,z+2.6*k]],12,23,.72)
    h.ball(c,u,v-.02*k,z+2.80*k,.16*k,10,23,.21*k);h.ball(d,u,v+.03*k,z+2.88*k,.165*k,8,23,.16*k)
    for i in range(4):T((0,-.26,1.35+i*.2),(0,-.31,1.35+i*.2),.03,.02,5,d)
    a=arm;T((a*.38,0,2.25),(a*.62,-.18,1.82),.12,.10);T((a*.62,-.18,1.82),(a*1.05,-.42,1.90),.10,.07);T((a*1.05,-.42,1.90),(a*1.25,-.52,1.92),.07,.03,6,d)
    T((-a*.38,0,2.25),(-a*.50,.05,1.7),.12,.10);T((-a*.50,.05,1.7),(-a*.42,-.12,1.22),.10,.07);T((-a*.42,-.12,1.22),(-a*.41,-.15,1.05),.07,.04,6,d)
def statue(h,u,v,arm):
    z=h.g(u,v-1.4);h.box('granite',u-.98,u+.98,v-.98,v+.98,z-.6,z+1.0);h.box('gran2',u-.9,u+.9,v-.9,v+.9,z+1.0,z+1.06);h.box('granite',u-.80,u+.80,v-.80,v+.80,z+1.06,z+3.0);h.box('verd2',u-.84,u+.84,v-.84,v+.84,z+3.0,z+3.12)
    figure(h,u,v,z+3.1,arm,1.03);h.solid([[u-1,v-1],[u+1,v-1],[u+1,v+1],[u-1,v+1]])
def steps(h,p0,p1,back,n=4,tr=.5): # broad low steps down a slope. p0-p1 is the upper edge, back points downhill
    L=math.dist(p0,p1);k=max(1,round(L/1.6));f=lambda t,s:(p0[0]+(p1[0]-p0[0])*t+back[0]*s,p0[1]+(p1[1]-p0[1])*t+back[1]*s)
    for i in range(k):
        for j in range(n):
            a,b,c,d=f(i/k,j*tr),f((i+1)/k,j*tr),f((i+1)/k,(j+1)*tr),f(i/k,(j+1)*tr);za,zb=max(h.g(*a),h.g(*d))+.09,max(h.g(*b),h.g(*c))+.09
            q=[[*a,za],[*b,zb],[*c,zb],[*d,za]];e=[[*d,za],[*c,zb],[*c,zb-.45],[*d,za-.45]]
            s=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])>0;h.poly('granite' if j%2 else 'gran2',q if s else q[::-1],30);h.poly('stone',e if not s else e[::-1])
random.seed(7);BL=lambda:random.choice([0,0,0,.45,.6,1])
# ============ Domus Media
M=House((-857.4,614.8),-30.238);U=67.7;PL,PR=23.12,44.58;MID=33.85;F=-3.95
S=Wall(M,'S',0);cs=[3.92+3.27*i for i in range(6)];LIT={(0,1):1,(0,4):1}
for side in(0,1):
    cc=cs if not side else[U-c for c in cs][::-1];a0,a1=(0,PL) if not side else(PR,U)
    S.back(a0,a1);S.plinth(a0,a1,1-side,side);S.entab(a0,a1,1-side,side)
    for i,c in enumerate(cc):S.bay(c,lit=((1 if (i in(1,4) and not side) else 0),0),blind=(BL() if side else 0,BL() if side else (1 if i==3 else 0)))
    e=[a0]+[x for c in cc for x in(c-.96,c+.96)]+[a1]
    for i in range(0,len(e),2):S.pil(e[i],e[i+1],split=(None if 0<i<len(e)-2 else((1.6 if not side else None) if i==0 else(None if not side else U-1.6))))
    S.pipe(a0+.95 if not side else a0+.3);S.pipe(a1-.3 if not side else a1-.95)
    # the roof of the front wing, hipped into the side wings
M.poly('roof',[[-.3,-.3,24.75],[U+.3,-.3,24.75],[U-7,7,27.12],[7,7,27.12]],21);M.poly('roof',[[U-13.4,13.4,24.5],[13.4,13.4,24.5],[7,7,27.12],[U-7,7,27.12]],21)
M.box('wall',13.4,U-13.4,12.9,13.4,9,24.5)
for u,v in((14.8,5.4),(20.1,6.0),(47.6,6.2),(49.9,6.4)):M.box('iron',u-.6,u+.6,v-.5,v+.5,25.5,27.6);M.box('roof',u-.68,u+.68,v-.58,v+.58,27.6,27.7)
# the two sides: five bays, a gabled middle, five bays
for f,b in(('W',0),('E',U)):
    X=Wall(M,f,b);X.back(0,17.75);X.plinth(0,17.75,1,0);X.entab(0,17.75,1,0);cc=[4.0+2.85*i for i in range(5)]
    for c in cc:X.bay(c,1.35,1.75,blind=(BL(),BL()))
    e=[0]+[x for c in cc for x in(c-.875,c+.875)]+[17.75]
    for i in range(0,len(e),2):X.pil(e[i],e[i+1],split=1.7 if i==0 else None)
    X.pipe(2.6);X.pipe(17.4);X.back(32.72,50.8);X.plinth(32.72,50.8,0,1);X.entab(32.72,50.8,0,1);cc=[50.8-c for c in cc][::-1]
    for c in cc:X.bay(c,1.35,1.75,blind=(BL(),BL()))
    e=[32.72]+[x for c in cc for x in(c-.875,c+.875)]+[50.8]
    for i in range(0,len(e),2):X.pil(e[i],e[i+1])
    R=Wall(M,f,b-4.3 if f=='W' else b+4.3);R.back(17.75,32.72);R.plinth(17.75,32.72,1,1);R.entab(17.75,32.72,1,1)
    for c in(21.2,25.23,29.26):R.bay(c,1.55,2.3)
    e=[17.75,20.05,22.35,24.08,26.38,28.11,30.41,32.72]
    for i in range(0,8,2):R.pil(e[i],e[i+1])
    for g,v0 in(('S',17.75),('N',32.72)):
        Q=Wall(M,g,v0);a,bb=(-4.3,0) if f=='W' else(U,U+4.3);o=1 if f=='W' else 0;Q.back(a,bb);Q.plinth(a,bb,o,1-o);Q.entab(a,bb,o,1-o);Q.pil(*((-4.3,-2.6) if f=='W' else(U+2.6,U+4.3)));Q.bx('wall',a,bb,-.5,-.1,BD,CP)
    # gable
    x=b-4.3 if f=='W' else b+4.3;s=-1 if f=='W' else 1;m=25.23
    t=[[x+s*.02,18.2,24.3],[x+s*.02,32.3,24.3],[x+s*.02,m,26.3]];M.poly('wall',t if s>0 else t[::-1])
    for v0 in(16.7,33.77):
        for c,h0,h1,d in(('trim',-.35,-.1,.7),('trim',-.12,.1,1.0),('roof',.1,.2,1.12)):
            p=[[x+s*d,v0,24.45+h0],[x+s*d,m,26.6+h0],[x+s*d,m,26.6+h1],[x+s*d,v0,24.45+h1]];M.prism(c,p if (v0<m)==(s>0) else p[::-1],[-s*(d+.4),0,0])
    for v0 in(16.9,33.5):M.ball('orn',x+s*.9,v0,24.95,.3,8,23,.45)
    M.ball('orn',x+s*.9,m,27.2,.4,8,23,.6)
# ---- the portico
FL=10.0;P=Wall(M,'S',F)
for a,b in((PL,25.6),(42.1,PR)):
    M.box('sand',a,b,F,-1.6,Z0,21.25);M.box('wall',a,b,-1.6,0,Z0,22);M.box('sandl',a-.12,b+.12,F-.12,-1.5,FL-.1,FL+.28);M.box('sandl',a-.06,b+.06,F-.06,-1.55,FL+.28,FL+.42)
    for i in range(11):
        z=FL+1.35+i*.92;P.ln(z,a,b,0,'stone',.025)
        for q,x in(('W',a),('E',b)):Wall(M,q,x).ln(z,F,-1.6,0,'stone',.025)
    M.box('cap',a-.05,b+.05,F-.05,-1.55,21.25,21.5);M.box('cap',a-.12,b+.12,F-.12,-1.5,21.5,21.72);M.box('cap',a-.22,b+.22,F-.22,-1.45,21.72,22.0)
for k in(-5.3,-1.77,1.77,5.3):
    u,v=MID+k,-3.15;M.box('sandl',u-.95,u+.95,v-.95,v+.95,FL-.3,FL+.06)
    M.lathe('sandl',u,v,[[.9,FL+.06],[.94,FL+.16],[.88,FL+.26],[.78,FL+.3],[.78,FL+.36],[.84,FL+.42],[.8,FL+.5],[.7,FL+.54]],20)
    M.tube('sand',[u,v,FL+.5],[u,v,20.75],.71,.585,40,23,.075)
    M.lathe('cap',u,v,[[.62,20.72],[.64,21.1],[.8,21.3],[.8,21.4]],16);M.box('cap',u-.78,u+.78,v-.62,v+.62,21.38,21.68);M.box('cap',u-.82,u+.82,v-.74,v+.74,21.78,22.0)
    for s in(-1,1):
        for d in(1,):M.tube('cap',[u+s*.72,v-.76,21.34],[u+s*.72,v+.76,21.34],.36,.36,14)
        for rr,dd in((.36,.0),(.27,.02),(.17,.04),(.08,.06)):
            q=[[u+s*.72+math.cos(t*math.pi/6)*rr,v-.765-dd,21.34+math.sin(t*math.pi/6)*rr] for t in range(12)];M.poly('cap' if dd in(0,.04) else 'iron',q)
E0=lambda c,d,z0,z1:(M.box(c,PL-d,PR+d,F-d,0.0,z0,z1))
E0('sand',.0,22.0,22.28);E0('sand',.05,22.28,22.55);E0('sand',.10,22.55,22.78);E0('cap',.2,22.78,22.93);E0('sandl',.03,22.93,23.72);E0('cap',.13,23.72,23.86);E0('sandl',.72,23.98,24.22);E0('sand',.35,23.86,23.98)
gable(M,PL-1.0,PR+1.0,F,24.35,27.45,'sandl','cap',20.3)
# the relief: Athena in the middle, others sitting and lying towards the corners
for i,(k,H) in enumerate([(-7.0,.45),(-6.2,.6),(-5.2,.85),(-4.2,1.05),(-3.2,1.35),(-2.3,1.6),(-1.3,1.55),(-.45,1.35),(.3,2.15),(1.25,1.4),(2.1,1.6),(3.1,1.35),(3.9,1.3),(4.8,1.05),(5.9,.7),(6.9,.5)]):
    u,z=MID+k,24.36;v=F+.2;M.lathe('bronze',u,v,[[.62,z],[.60,z+H*.22],[.44,z+H*.42],[.30,z+H*.55],[.33,z+H*.74],[.10,z+H*.85]],8,23,.6);M.ball('bronze',u+(.3 if i%2 else -.3),v-.12,z+H*.33,.26,7);M.ball('bronze',u+.03,v-.05,z+H*.92,.12,6);M.tube('bronze',[u-.2,v-.05,z+H*.7],[u+(.5 if i%2 else -.5),v-.16,z+H*(.42+.5*(i%3==0))],.09,.06,5)
    if H<1:M.tube('bronze',[u-.4,v,z+.18],[u+.5,v,z+.2],.17,.13,6)
M.box('iron',MID-.9,MID+.9,F-.6,F+.4,27.5,27.85);palmette(M,MID,F-.4,27.85,1.35)
for u in(PL-.6,PR+.6):palmette(M,u,F-.5,24.75,.8)
M.tube('orn',[MID,F+5,27.5],[MID,F+5,31.2],.05,.03,5)
# inside the portico
for f,x in(('E',25.6),('W',42.1)):
    q=Wall(M,f,x);q.bx('cream',-1.6,11.5,-.5,0,FL,22);q.bx('dado',-1.6,7,0,.03,FL,11.7);q.bx('sand',-1.6,7,0,.12,11.7,11.82);q.bx('sand',-1.6,7,0,.16,16.6,17.0)
    for v in(-.2,2.0,4.2,6.0):q.fl('sandl',v-.4,v+.4,.02,12.6,15.6)
M.box('brown',25.6,42.1,F+.3,11.5,21.9,22.05)
for i in range(5):
    for j in range(4):
        for k,c in((0,'dado'),(.28,'brown'),(.5,'sand')):a,b=26.6+i*3.05,-1.4+j*2.1;M.poly(c,[[a+k,b+k*.7,21.89-k*.02],[a+k,b+1.5-k*.7,21.89-k*.02],[a+2.4-k,b+1.5-k*.7,21.89-k*.02],[a+2.4-k,b+k*.7,21.89-k*.02]])
M.box('stone',25.6,42.1,F,11.5,Z0,FL);M.box('cream',25.6,42.1,11.4,11.6,FL,22);M.box('sand',25.6,42.1,6.7,11.5,16.65,17.25);M.box('iron',25.6,42.1,6.72,6.78,18.25,18.32)
for i in range(56):x=25.7+i*.3;M.box('iron',x-.02,x+.02,6.72,6.77,17.25,18.27)
for k in(-5.3,-1.77,1.77,5.3):M.tube('brown',[MID+k,6.95,FL],[MID+k,6.95,16.7],.3,.26,10);M.tube('brown',[MID+k,6.95,17.2],[MID+k,6.95,21.9],.24,.2,10)
W_=Wall(M,'S',11.4);W_.fl('door',MID-1.2,MID+1.2,.02,FL,14.6);W_.fl('sand',MID-1.5,MID+1.5,.01,FL,15)
for k in(-5.5,5.5):W_.fl('door',MID+k-.8,MID+k+.8,.02,FL,13.4)
for k in(-6.8,-3.5,0,3.5,6.8):W_.fl('door',MID+k-.6,MID+k+.6,.02,17.3,20)
for k in(-3.4,0,3.4):M.ball('lamp',MID+k,8.6,15.4,.24,8,40);M.ball('lamp',MID+k,8.6,20.6,.24,8,40)
for k in(-4.6,4.6):lamp(M,MID+k,3.4,FL,5.0)
for i in range(103):x=25.65+i*.16;M.box('iron',x-.015,x+.015,-2.35,-2.31,FL,11.75)
for z in(FL+.15,11.45):M.box('iron',25.6,42.1,-2.36,-2.3,z,z+.05)
# steps and blocks in front
for i in range(5):M.box('granite' if i%2 else 'gran2',25.0,42.7,F-.35*(5-i),F,Z0,FL-.02-.155*(4-i),30)
for a,b,u in((22.1,25.0,23.5),(42.7,45.6,44.2)):M.box('granite',a,b,F-2.05,F,Z0,9.98,30);lamp(M,u,F-1.25,9.98);M.solid([[a,F-2.05],[b,F-2.05],[b,F],[a,F]])
# ---- the square. Terraces of red granite round three sides, setts with circles in the middle
SQ=lambda c,u0,u1,v0,v1,m:M.ground_(c,[[u0,v0],[u1,v0],[u1,v1],[u0,v1]],m)
SQ('red',-9.9,77.3,-8.2,.0,39);SQ('red',-9.9,-1.0,-37.6,-8.2,39);SQ('red',68.6,77.3,-37.6,-8.2,39)
SQ('grey',-1.0,68.6,-37.6,-8.2,38);SQ('grey',-9.9,77.3,-41.0,-37.6,39)
for u in(-8.8,-6.4,-4.0,-1.6,69.2,71.6,74.0,76.4):z=M.g(u,-38.2);M.lathe('stone',u,-38.2,[[.27,z-.3],[.27,z+.62],[.2,z+.76],[0,z+.82]],10)
# the low wing behind Domus Bibliotheca, where the scan has a false spike
M.box('wall',-18.1,-11.5,1.8,14.1,Z0,12.35);M.box('roof',-18.3,-11.3,1.6,14.3,12.35,12.55)
steps(M,(-1.2,-8.3),(68.8,-8.3),(0,-1));steps(M,(-1.2,-8.3),(-1.2,-33),(1,0));steps(M,(68.8,-8.3),(68.8,-33),(-1,0))
statue(M,9.2,-9.3,-1);statue(M,58.9,-9.6,1)
for a,b in((.4,21.6),(46.1,67.3)):hedge(M,a,b,-1.9,-.35)
for u in(3.4,7.4,10.7,15.5,54.3,56.9,61.4,64.6):bench(M,u,-2.75)
z=M.g(46.9,-4.6);M.box('iron',46.4,47.4,-4.7,-4.5,z-.2,z+2.7)
# gate posts and railing between the houses
for u0,u1 in((-9.9,-.2),(67.9,77.3)):
    zz=M.g((u0+u1)/2,-.2)
    for x in(u0+.4,(u0+u1)/2-1.6,(u0+u1)/2+1.6,u1-.4):M.box('stone',x-.32,x+.32,-.5,.14,zz-.6,zz+2.1);M.box('stone',x-.42,x+.42,-.6,.24,zz+2.1,zz+2.3)
    for a,b in((u0+.7,(u0+u1)/2-1.9),((u0+u1)/2+1.9,u1-.7)):
        for i in range(int((b-a)/.17)):x=a+.08+i*.17;M.box('iron',x-.015,x+.015,-.2,-.17,zz,zz+1.95)
        for z in(.2,1.6):M.box('iron',a,b,-.21,-.16,zz+z,zz+z+.05)
# ============ Domus Bibliotheca and Domus Academica, twins on each side of the square: u from the left, v away from the square
def twin(B,lib):
    BU,DP=39.95,44.9;Q0,Q1,PF=12.4,27.0,-2.15
    S=Wall(B,'S',0);wc=[3.5,6.68,9.86]
    for side in(0,1):
        cc=wc if not side else[BU-c-.5 for c in wc][::-1];a0,a1=(0,Q0) if not side else(Q1,BU);S.back(a0,a1);S.plinth(a0,a1,1-side,side,10.75);S.entab(a0,a1,1-side,side)
        for i,c in enumerate(cc):S.bay(c,blind=((.3 if (lib and i==0 and not side) else 0),(1 if (lib and i==2 and side) else 0)),lit=(0,1 if (not lib and i==2 and not side) else 0),box=lib)
        e=[a0]+[x for c in cc for x in(c-.96,c+.96)]+[a1]
        for i in range(0,len(e),2):S.pil(e[i],e[i+1])
        S.pipe(1.3 if not side else BU-1.3)
    R=Wall(B,'S',PF);R.back(Q0,Q1);R.entab(Q0,Q1,1,1,cor=True);R.plinth(Q0,Q1,1,1);R.bx('pan',Q0,Q1,-.5,-.12,BD-.1,CP)
    for x in(13.08,17.62,21.78,26.32):
        R.bx('wall',x-.6,x+.6,-.3,.1,BD+.35,21.3);R.bx('trim',x-.72,x+.72,-.3,.2,BD-.1,BD+.2);R.bx('trim',x-.66,x+.66,-.3,.15,BD+.2,BD+.35)
        for i in range(6):R.fl('shade',x-.5+i*.18,x-.42+i*.18,.105,BD+.5,21.2)
        R.bx('trim',x-.64,x+.64,-.3,.14,21.3,21.42);R.bx('trim',x-.6,x+.6,-.3,.12,21.42,21.95);R.bx('trim',x-.76,x+.76,-.3,.26,21.95,CP)
        for s in(-1,1):
            p=R.at(x+s*.5,.1),R.at(x+s*.5,.26);B.tube('trim',[p[0][0],p[0][1],21.72],[p[1][0],p[1][1],21.72],.19,.19,10);B.poly('shade',[[x+s*.5+math.cos(t*math.pi/4)*.1,PF-.265,21.72+math.sin(t*math.pi/4)*.1] for t in range(8)])
        for i in(-1,0,1):B.ball('trim',x+i*.17,PF-.16,21.62+.1*(i==0),.09,6)
    for x in(13.08,26.32) if lib else():R.bx('purple',x-.42,x+.42,.1,.13,13.0,21.2);R.fl('orn',x-.05,x+.07,.134,15.6,18.9);R.fl('orn',x-.2,x+.2,.134,13.9,14.3)
    for x in(15.35,19.7,24.05):
        R.bx('trim',x-1.08,x+1.08,-.2,-.02,18.05,22.0);R.pane(x-.78,x+.78,18.5,21.8,d=0,box=lib,nx=4);R.bx('trim',x-1.3,x+1.3,-.2,.16,17.8,18.02);R.bx('trim',x-1.2,x+1.2,-.2,.02,17.15,17.8)
        for i in range(8):B.ball('orn',x-1.0+i*.286,PF-.02,17.46,.12,6)
        R.bx('trim',x-1.15,x-.86,-.2,.06,BD-.1,17.1);R.bx('trim',x+.86,x+1.15,-.2,.06,BD-.1,17.1);R.bx('trim',x-1.15,x+1.15,-.2,.06,16.8,17.12)
        R.fl('door',x-.86,x+.86,-.02,BD-.1,16.8)
        for i in range(9):R.fl('blind',x-.8+i*.2,x-.77+i*.2,-.01,15.55,16.7)
        for i in range(6):R.fl('blind',x-.82,x+.82,-.008,15.55+i*.21,15.58+i*.21)
        for s in(-1,1):
            for z0,z1 in((12.75,13.7),(13.9,14.3),(14.5,15.35)):R.bx('blind',x+s*.42-.3,x+s*.42+.3,-.02,.01,z0,z1);R.fl('door',x+s*.42-.2,x+s*.42+.2,.014,z0+.1,z1-.1)
    for f,x in(('W',Q0),('E',Q1)):
        q=Wall(B,f,x);q.back(PF,0);q.plinth(PF,0,1,0);q.entab(PF,0,1,0);q.bx('wall',PF,0,-.5,0,BD,CP)
    gable(B,Q0-1.05,Q1+1.05,PF,24.45,26.75,'trim','trim',8.0);palmette(B,19.7,PF-.7,27.0,1.25)
    for u in(Q0-.6,Q1+.6):palmette(B,u,PF-.7,24.85,.85)
    # the long sides
    for f,b in(('W',0),('E',BU)):
        if not lib and f=='W': # the garden side, where the round hall stands out
            X=Wall(B,f,b)
            for a,c,e0,e1 in((0,7.4,1,0),(37.4,DP,0,1)):X.back(a,c);X.plinth(a,c,e0,e1);X.entab(a,c,e0,e1);m=(a+c)/2;X.bay(m,1.35,1.92);X.pil(a,m-.96);X.pil(m+.96,c)
            continue
        X=Wall(B,f,b);X.back(0,DP);X.plinth(0,DP,1,1,11.0 if f==('W' if lib else 'E') else None);X.entab(0,DP,1,1);e=[0,3.05];X.bay(4.6,.62,3.1,n=3);e+=[];n=8;g0=8.7;st=(DP-2*g0)/n
        ops=[(3.05,6.15)]+[(g0+st*(i+.5)-.96,g0+st*(i+.5)+.96) for i in range(n)]+[(DP-6.15,DP-3.05)];X.bay(DP-4.6,.62,3.1,n=3)
        for a,c in ops[1:-1]:X.bay((a+c)/2,1.35,1.92,blind=(BL(),BL()))
        x=0
        for a,c in ops+[(DP,DP)]:X.pil(x,a,split=(1.9 if x==0 else x+1.6 if a-x>2 else None));x=c
        for a in(7.6,12.3,19.6,25.3,32.6,37.3):X.pipe(a)
    # stairs up to the doors
    gz=B.g(19.7,-6);n=13
    for i in range(n):B.box('granite' if i%2 else 'gran2',14.6,24.8,PF-1.0-.235*(n-i),PF+.1,Z0,12.5-(12.5-gz)*(n-1-i)/n,30)
    for a,b,u in((12.2,14.6,13.0),(24.8,27.2,26.4)):B.box('granite',a,b,-6.3,PF,Z0,12.55,30);B.box('gran2',a-.05,b+.05,-6.35,PF,12.4,12.62,30);lamp(B,u,-5.4,12.62,3.1);B.solid([[a,-6.3],[b,-6.3],[b,PF],[a,PF]])
    B.solid([[14.6,-6.2],[24.8,-6.2],[24.8,PF],[14.6,PF]])
    for x in(17.6,21.8):B.tube('iron',[x,-3.3,13.4],[x,-6.2,11.0],.04,.04,5);B.tube('iron',[x,-3.3,12.5],[x,-3.3,13.4],.04,.04,5);B.tube('iron',[x,-6.2,10.1],[x,-6.2,11.0],.04,.04,5)
    for a,b in((.4,11.8),(27.7,39.4)):hedge(B,a,b,-1.9,-.35)
    for u in(5.2,31.0,34.2):bench(B,u,-2.75)
B=House(M.w(-10.05,-38.1),-30.238+90);twin(B,True)
A=House(M.w(77.45,1.4),-30.238-90);A.dz=-2.2;twin(A,False)
BU,DP,Q0,Q1,PF=39.95,44.9,12.4,27.0,-2.15
# ---- everything together
import pickle
mid=pickle.load(open('/home/claude/build/mid.pkl','rb'))['out'];H=json.load(open('/home/claude/site3/data/homes.json'))[:2]
def cen(i):q=np.array(mid[i]['p'].exterior.coords)[:-1];return[round(float(v),2) for v in q.mean(0)]
def cut(h,L):return[[round(x,2) for x in(*h.w(*a),*h.w(*b))] for a,b in L]
pal=[C[k] for k in PAL];K=[C['wall'],C['roof']];head=lambda h:dict(o=[round(h.o[0],3),round(h.o[1],3)],a=h.a,pal=pal,low=Z0+.5,parts=h.P)
mc=cut(M,[((0,0),(0,17.8)),((-4.3,17.7),(-4.3,32.8)),((-4.4,17.75),(0,17.75)),((-4.4,32.72),(0,32.72)),((0,32.7),(0,50.9)),((U,0),(U,17.8)),((U+4.35,17.7),(U+4.35,32.8)),((U,17.75),(U+4.4,17.75)),((U,32.7),(U+4.4,32.7)),((U,32.7),(U,50.6))])
bc=cut(B,[((0,0),(BU,0)),((Q0,PF),(Q1,PF)),((Q0,PF),(Q0,0)),((Q1,PF),(Q1,0)),((0,0),(0,DP)),((BU,0),(BU,DP))])
H.append(dict(t='6_8',c=cen(135632),**head(M)));H+=[dict(t='6_8',c=cen(i)) for i in(135635,135636,135626,135673,135672)]
H+=[dict(t='6_8',c=cen(i),keep=K,cut=mc) for i in(135628,135629,135630,135631,135633,135634)]
H.append(dict(t='6_8',c=cen(135676),keep=K,cut=bc,**head(B)));H+=[dict(t='6_8',c=cen(i),keep=K,cut=bc) for i in(135627,135674,135675,135677,135682)]
ac=cut(A,[((0,0),(BU,0)),((Q0,PF),(Q1,PF)),((Q0,PF),(Q0,0)),((Q1,PF),(Q1,0)),((0,0),(0,DP)),((BU,0),(BU,DP))])
H.append(dict(t='6_8',c=cen(135671),keep=K,cut=ac,**head(A)));H+=[dict(t='6_8',c=cen(i),keep=K,cut=ac) for i in(135667,135668,135669,135670)]
s=json.dumps(H,separators=(',',':'));open('/home/claude/site3/data/homes.json','w').write(s);print(len(M.P),len(B.P),'parts',len(s)//1000,'kB')
