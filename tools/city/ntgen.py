# Nationaltheatret, measured in seventeen photos and in the height scan. u from the left as seen from the front, v from the front to the back, z above the sea
import json,math,random,pickle,numpy as np
src=open('/home/claude/city/unigen.py').read();exec(src[:src.index("random.seed(7)")])
C.update(yel='#c2956c',yel2='#b68961',redb='#ae7b5f',lite='#b0aba0',lite2='#bbb5a9',gran='#8d8982',dgran='#6a6762',mould='#777269',slate='#5a636a',zinc='#707c84',wood='#6b4022',curt='#7a2230',tower='#6d7780',orn2='#8f8a80',ink='#1e1f21',lampg='#ffc766',post1='#7fb2c9',post2='#2f4632',post3='#b9c43c')
PAL=list(C);ci=PAL.index
# q: origin and direction of the front, metres in the model's grid
q=[-853.7270620847816, 448.32117570236886, 0.5081767000733647, 0.8612528325077053];T=House((q[0],q[1]),math.degrees(math.atan2(q[3],q[2])))
random.seed(5);LIT=lambda p=.3:random.random()<p
Z0=6.0;BA,RT,BL,YB=8.8,12.5,13.2,13.6
def pierce(w,c,a0,a1,z0,z1,ops,m=44,d=0,deep=.5): # a wall with openings: (middle, width, bottom, top, arched)
    x=a0
    for(k,wd,b,t,ar)in sorted(ops):
        l,r=k-wd/2,k+wd/2
        if l>x:w.bx(c,x,l,d-deep,d,z0,z1,m)
        if b>z0:w.bx(c,l,r,d-deep,d,z0,b,m)
        if t<z1:w.bx(c,l,r,d-deep,d,t,z1,m)
        if ar:
            R=wd/2;zc=t-R;n=5
            for s in(-1,1):
                P=[w.at(k+s*R,d,t)]+[w.at(k+s*R*math.cos(math.pi/2*i/n),d,zc+R*math.sin(math.pi/2*i/n)) for i in range(n+1)]
                f=(s>0)==(w.f in'SE');w.h.poly(c,P if not f else P[::-1],m)
        x=r
    if a1>x:w.bx(c,x,a1,d-deep,d,z0,z1,m)
def arc(w,k,zc,r0,r1,d,c,n=8,a0=0,a1=180,m=23):
    for i in range(n):
        A,B=[math.radians(a0+(a1-a0)*(i+j)/n) for j in(0,1)];P=[(k+math.cos(A)*r0,zc+math.sin(A)*r0),(k+math.cos(A)*r1,zc+math.sin(A)*r1),(k+math.cos(B)*r1,zc+math.sin(B)*r1),(k+math.cos(B)*r0,zc+math.sin(B)*r0)]
        Q=[w.at(a,d,z) for a,z in P];w.h.poly(c,Q if w.f in'SE' else Q[::-1],m)
        Q=[w.at(P[1][0],d,P[1][1]),w.at(P[1][0],d-.15,P[1][1]),w.at(P[2][0],d-.15,P[2][1]),w.at(P[2][0],d,P[2][1])];w.h.poly(c,Q if w.f in'SE' else Q[::-1],m)
def glass(w,k,wd,b,t,ar,lit=None,fr='wood',d=-.28,nx=1,bar=.62):
    lit=LIT() if lit is None else lit;R=wd/2;zc=t-R if ar else t;P=[(k-R,b),(k+R,b)]+([(k+R*math.cos(math.pi*i/8),zc+R*math.sin(math.pi*i/8)) for i in range(9)] if ar else [(k+R,t),(k-R,t)])
    Q=[w.at(a,d,z) for a,z in P];w.h.poly('warm' if lit else 'glass',Q if w.f in'SE' else Q[::-1],40 if lit else 24);f=.07
    for x in(k-R,k+R-f):w.fl(fr,x,x+f,d+.02,b,zc)
    for i in range(1,nx+1):x=k-R+wd*i/(nx+1);w.fl(fr,x-f/2,x+f/2,d+.02,b,b+(t-b)*bar)
    w.fl(fr,k-R,k+R,d+.02,b,b+f);z=b+(t-b)*bar;w.fl(fr,k-R,k+R,d+.025,z,z+f)
    if ar:arc(w,k,zc,R-f,R,d+.02,fr)
def dress(w,k,wd,b,t,ar): # stone round the opening
    R=wd/2;w.bx('mould',k-R-.15,k+R+.15,-.3,.10,b-.14,b)
    if ar:arc(w,k,t-R,R,R+.24,.07,'lite');w.bx('orn2',k-.15,k+.15,-.1,.16,t-.05,t+.42);[w.bx('lite',k+s*(R+.17)-.2,k+s*(R+.17)+.2,-.1,.08,t-R-.16,t-R+.02) for s in(-1,1)]
    else:w.bx('lite',k-R-.2,k+R+.2,-.2,.05,t,t+.3);w.bx('lite2',k-.18,k+.18,-.2,.1,t-.02,t+.42);[w.bx('lite',k+s*(R+.1)-.12,k+s*(R+.1)+.12,-.2,.05,t-.4,t) for s in(-1,1)]
def level(w,c,a0,a1,z0,z1,ops,lit=None,m=44,dr=True):
    pierce(w,c,a0,a1,z0,z1,ops,m)
    for o in ops:
        glass(w,*o,lit=lit,nx=1 if o[1]>1 else 0)
        if dr:dress(w,*o)
def base(w,a0,a1,e0=0,e1=0,slits=()):
    w.bx('gran',a0-.18*e0,a1+.18*e1,-1,.18,Z0,BA-.25);w.bx('gran',a0-.1*e0,a1+.1*e1,-1,.1,BA-.25,BA)
    for k in slits:w.fl('black',k-.5,k+.5,.185,7.75,8.25)
def bands(w,a0,a1,e0=0,e1=0):
    w.bx('lite',a0-.05*e0,a1+.05*e1,-1,.05,RT,BL);w.bx('mould',a0-.22*e0,a1+.22*e1,-1,.22,BL,BL+.2);w.bx('mould',a0-.12*e0,a1+.12*e1,-1,.12,BL+.2,YB)
def cornice(w,a0,a1,z,e0=0,e1=0,k=1.,fr=True,den=.78):
    b=lambda c,d,p,q:w.bx(c,a0-d*e0,a1+d*e1,-1,d,z-p*k,z-q*k)
    if fr:b('lite',.05,1.75,1.4)
    b('mould',.14,1.02,.84);b('gran',.22,.84,.66);n=int((a1-a0)/den)
    for i in range(n):x=a0+(a1-a0)*(i+.5)/n;w.bx('lite',x-.14,x+.14,.1,.62*k,z-.66*k,z-.46*k)
    b('gran',.74*k,.46,.2);b('mould',.86*k,.2,.06);b('zinc',.92*k,.06,-.02)
def pipe(w,a,z0,z1,d=.12):x,y,_=w.at(a,d);T.tube('zinc',[x,y,z0],[x,y,z1],.075,.075,6)
def lantern(w,a,z):
    w.bx('iron',a-.06,a+.06,0,.5,z+.95,z+1.05);x=w.at(a,.5);T.box('lampg',x[0]-.2,x[0]+.2,x[1]-.2,x[1]+.2,z,z+.75,40);T.box('iron',x[0]-.26,x[0]+.26,x[1]-.26,x[1]+.26,z+.75,z+.95);T.box('iron',x[0]-.14,x[0]+.14,x[1]-.14,x[1]+.14,z-.12,z)
def urn(u,v,z,s=1.,c='dgran'):T.box(c,u-.42*s,u+.42*s,v-.42*s,v+.42*s,z,z+.55*s);T.lathe(c,u,v,[[.2*s,z+.55*s],[.28*s,z+.8*s],[.42*s,z+1.25*s],[.34*s,z+1.6*s],[.44*s,z+1.75*s],[.2*s,z+1.85*s],[.12*s,z+2.1*s],[0,z+2.3*s]],10)
def ped(w,a0,a1,z,t,tymp='yel',d=0,k=.75,orn=True): # gable on top of a cornice
    m=(a0+a1)/2;P=[w.at(a0+.3,d-.12,z),w.at(a1-.3,d-.12,z),w.at(m,d-.12,t-.15)];w.h.poly(tymp,P if w.f in'SE' else P[::-1],44 if tymp=='yel' else 23)
    for x0 in(a0-k*.8,a1+k*.8):
        for c,h0,h1,o in(('gran',-.32,-.1,.35),('mould',-.12,.08,.7),('zinc',.08,.18,.82)):
            p=[w.at(x0,d+o*k,z+h0),w.at(m,d+o*k,t+h0),w.at(m,d+o*k,t+h1),w.at(x0,d+o*k,z+h1)];fl=(x0<m)==(w.f in'SE');q0=w.at(0,0);q1=w.at(0,-(o*k+.5));T.prism(c,p if fl else p[::-1],[q1[0]-q0[0],q1[1]-q0[1],0])
    if orn:
        h=(t-z)
        for i,(x,s) in enumerate(((0,.62),(-.55,.42),(.55,.42),(-1.0,.28),(1.0,.28))):p=w.at(m+x*h*.75,d-.05);T.ball('lite2',p[0],p[1],z+h*s*.75+.05,h*.24*(1-.15*abs(x)),7,23,h*s*.62)
def column(u,v,z0,z1,R,c='gran',cap='lite2'):
    T.box('gran',u-R*1.35,u+R*1.35,v-R*1.35,v+R*1.35,z0,z0+.25);T.lathe(c,u,v,[[R*1.3,z0+.25],[R*1.3,z0+.45],[R*1.12,z0+.6],[R*1.02,z0+.75],[R*1.0,(z0+z1)/2-1],[R*.84,z1-.85]],20)
    for i in range(1,4):z=z0+(z1-z0)*i/4;T.lathe('mould',u,v,[[R*(1.04-.1*i/4),z],[R*(1.04-.1*i/4),z+.03]],20)
    T.lathe(cap,u,v,[[R*.86,z1-.85],[R*1.0,z1-.6],[R*1.0,z1-.35]],14)
def capital(w,a,d,z,R): # rolled ends and a slab
    p=w.at(a-R*1.15,d-R),w.at(a+R*1.15,d+R*1.05);T.box('lite2',p[0][0],p[1][0],p[0][1],p[1][1],z-.36,z)
    for s in(-1,1):x=w.at(a+s*R*1.0,d+R*1.12);y=w.at(a+s*R*1.0,d-R);T.tube('lite2',[x[0],x[1],z-.52],[y[0],y[1],z-.52],.3*R/.6,.3*R/.6,10);x2=w.at(a+s*R*1.0,d+R*1.13);arc(w,a+s*R*1.0,z-.52,.0,.17*R/.6,d+R*1.13,'mould',6,0,360)
def rustic(u,v,z0,z1,R,sq=False,c='gran'):
    n=max(2,round((z1-z0)/.52));h=(z1-z0)/n
    if sq:[(T.box(c,u-R,u+R,v-R,v+R,z0+i*h+.05,z0+(i+1)*h,45),T.box('dgran',u-R+.07,u+R-.07,v-R+.07,v+R-.07,z0+i*h,z0+i*h+.05)) for i in range(n)]
    else:T.lathe(c,u,v,[p for i in range(n) for p in([R*.86,z0+i*h],[R*.86,z0+i*h+.05],[R,z0+i*h+.1],[R,z0+(i+1)*h-.05])]+[[R*.86,z1]],14,45)
FONT={'N':[(0,0,0,1),(0,1,1,0),(1,0,1,1)],'A':[(0,0,.5,1),(.5,1,1,0),(.2,.35,.8,.35)],'T':[(.5,0,.5,1),(0,1,1,1)],'I':[(.5,0,.5,1)],'O':'o','L':[(0,1,0,0),(0,0,.8,0)],'H':[(0,0,0,1),(1,0,1,1),(0,.6,1,.6)],'E':[(0,0,0,1),(0,1,.8,1),(0,.6,.65,.6),(0,0,.8,0)],'R':[(0,0,0,1),(0,1,.8,.95),(.8,.95,.8,.6),(.8,.6,0,.5),(.35,.5,.95,0)],
 'B':[(0,0,0,1),(0,1,.75,.95),(.75,.95,.75,.6),(.75,.6,0,.52),(.75,.6,.9,.3),(.9,.3,.8,.02),(.8,.02,0,0)],'S':[(.9,.9,.3,1),(.3,1,.1,.75),(.1,.75,.85,.3),(.85,.3,.6,0),(.6,0,.05,.12)],'G':'g','J':[(.7,1,.7,.2),(.7,.2,.4,0),(.4,0,.05,.15)],'Ø':'x'}
def text(w,t,k,z,h,d,c='ink',lw=.12,sp=.36):
    W=h*.78;L=[W*(.12 if ch=='I' else 1) for ch in t];g=h*sp;x=k-(sum(L)+g*(len(t)-1))/2
    def st(x0,y0,x1,y1):
        a=math.hypot(x1-x0,y1-y0) or 1;nx,ny=-(y1-y0)/a*lw/2*h,(x1-x0)/a*lw/2*h;P=[w.at(x0+nx,d,y0+ny),w.at(x0-nx,d,y0-ny),w.at(x1-nx,d,y1-ny),w.at(x1+nx,d,y1+ny)];w.h.poly(c,P if w.f in'SE' else P[::-1])
    for ch,l in zip(t,L):
        f=FONT[ch]
        if isinstance(f,str):
            r0,r1=(0,360) if f!='g' else(45,340);n=10
            for i in range(n):A,B=[math.radians(r0+(r1-r0)*(i+j)/n) for j in(0,1)];st(x+W/2+math.cos(A)*W/2,z+h/2+math.sin(A)*h/2,x+W/2+math.cos(B)*W/2,z+h/2+math.sin(B)*h/2)
            if f=='x':st(x,z,x+W,z+h)
            if f=='g':st(x+W*.55,z+h*.45,x+W,z+h*.45);st(x+W,z+h*.45,x+W,z+h*.15)
        else:
            for a,b,e,g_ in f:st(x+(a-.5)*(W if ch!='I' else 0)+l/2,z+b*h,x+(e-.5)*(W if ch!='I' else 0)+l/2,z+g_*h)
        x+=l+g
def door(w,k,wd,b,t,c='curt'):
    w.fl('wood',k-wd/2,k+wd/2,-.26,b,t)
    for s in(-1,1):w.fl(c,k+s*wd*.24-wd*.15,k+s*wd*.24+wd*.15,-.24,b+(t-b)*.38,t-.15,24 if c=='glass' else 23);w.fl('yel2',k+s*wd*.24-wd*.14,k+s*wd*.24+wd*.14,-.24,b+.12,b+(t-b)*.3)
MU=21.6
# ================= the front wing with its gabled ends
AF,AB,AL,AR=8.15,15.55,2.25,41.25;AE=22.4
fw=Wall(T,'S',AF);bw=Wall(T,'N',AB)
for a0,a1,e0,e1,k in((AL,12.0,1,0,7.8),(31.9,AR,0,1,35.9)):
    base(fw,a0,a1,e0,e1);pierce(fw,'redb',a0,a1,BA,RT,[]);bands(fw,a0,a1,e0,e1);level(fw,'yel',a0,a1,YB,19.2,[(k,1.5,14.0,17.05,False)],lit=(k<20));fw.bx('lite2',k-1.25,k+1.25,-.1,.12,16.2,17.45);glass(fw,k,1.5,14.0,17.05,False,lit=(k<20),d=.13);arc(fw,k,17.3,.0,1.0,.13,'lite2',6)
    m=(a0+a1)/2+(.1 if k<20 else .2);pierce(fw,'yel',a0,a1,19.2,AE-1.7,[]);fw.bx('lite',a0+1.4 if k<20 else a0,a1 if k<20 else a1-1.4,-.1,.05,19.25,19.42);fw.bx('lite',a0+1.4 if k<20 else a0,a1 if k<20 else a1-1.4,-.1,.05,20.42,20.6)
    for x in(m-.85,m+.85):fw.fl('warm' if(k<20 and x>m) else 'glass',x-.62,x+.62,.03,19.45,20.4,40 if(k<20 and x>m) else 24)
    for x in(m-1.6,m,m+1.6):fw.bx('lite2',x-.14,x+.14,-.1,.1,19.42,20.42)
    for x in(m-2.7,m+2.7):
        fw.bx('orn2',x-.95,x+.95,-.1,.05,19.42,20.42);p=fw.at(x,.08);T.ball('lite2',p[0],p[1],19.9,.36,8,23,.42)
        for s in(-1,1):p=fw.at(x+s*.6,.06);T.ball('lite2',p[0],p[1],19.85,.24,6)
    cornice(fw,a0,a1,AE,e0,e1);fw.bx('yel2',a0+.0 if k<20 else a1-1.35,a0+1.35 if k<20 else a1,-.1,.06,YB,20.6,44)
    q0,q1=(a0,1) if k<20 else(a1,-1)
    for i in range(7):l=1.6 if i%2 else 1.05;fw.bx('dgran',min(q0-.12*q1,q0+l*q1),max(q0-.12*q1,q0+l*q1),-.2,.14,BA+.02+i*.525,BA+.5+i*.525,45)
for a0,a1,e0,e1 in((AL,7,1,0),(36.3,AR,0,1)):base(bw,a0,a1,e0,e1);pierce(bw,'redb',a0,a1,BA,RT,[]);bands(bw,a0,a1,e0,e1);pierce(bw,'yel',a0,a1,YB,AE-1.7,[]);cornice(bw,a0,a1,AE,e0,e1)
for x in range(3):fw.bx('black',2.9+x*1.5,4.2+x*1.5,.18,.32,8.7,9.5);fw.fl(('post3','post1','post3')[x],3.0+x*1.5,4.1+x*1.5,.33,8.8,9.4,40)
for f,b in(('W',AL),('E',AR)):
    w=Wall(T,f,b);k=11.85;base(w,AF,AB,1,1)
    pierce(w,'redb',AF,AB,BA,RT,[(k,1.75,BA,11.5,True)]);w.bx('gran',k-.95,k+.95,-1,.2,Z0,7.75);door(w,k,1.75,7.75,10.3);glass(w,k,1.75,10.3,11.5,True,lit=False);arc(w,k,11.5-.875,.875,1.3,.12,'lite2');w.bx('lite',k-1.3,k-.875,-.2,.12,8.0,10.62);w.bx('lite',k+.875,k+1.3,-.2,.12,8.0,10.62);w.bx('orn2',k-.2,k+.2,-.1,.3,11.35,11.95)
    for i in range(3):w.bx('gran',k-1.4-.35*i,k+1.4+.35*i,.1,.5+.38*i,Z0,7.72-.2*i)
    for i in range(7):
        l=1.6 if i%2 else 1.05
        for x0,x1 in((AF-.12,AF+l),(AB-l,AB+.12)):w.bx('dgran',x0,x1,-.2,.14,BA+.02+i*.525,BA+.5+i*.525,45)
    bands(w,AF,AB,1,1);R=1.95;zc=18.0;pierce(w,'yel',AF,AB,YB,AE-1.7,[(k,2*R,13.85,zc+R,True)])
    arc(w,k,zc,R,R+.5,.1,'lite2',10);w.bx('lite2',k-.25,k+.25,-.1,.25,zc+R-.1,zc+R+.7);glass(w,k,2*R,17.9,zc+R,True,lit=(f=='E'),d=-.42,nx=2,bar=.05);w.bx('lite',k-R,k+R,-.5,-.1,17.35,17.9)
    for x0,x1,l in((k-1.85,k-1.15,0),(k-.7,k+.7,1),(k+1.15,k+1.85,1 if f=='W' else 0)):w.fl('warm' if l else 'curt',x0,x1,-.4,14.5,17.35,40 if l else 23);w.fl('wood',x0,x0+.07,-.39,14.5,17.35);w.fl('wood',x1-.07,x1,-.39,14.5,17.35)
    for s in(-1,1):p=w.at(k+s*.93,-.05);T.lathe('lite',p[0],p[1],[[.27,14.35],[.24,14.55],[.2,17.0]],12);capital(w,k+s*.93,-.05,17.35,.24)
    w.bx('lite',k-2.0,k+2.0,-.45,.12,13.85,14.3)
    for i in range(9):p=w.at(k-1.6+i*.4,.08);T.lathe('lite2',p[0],p[1],[[.07,13.9],[.1,14.05],[.06,14.25]],6)
    ped(w,k-1.15,k+1.15,17.75,18.5,'lite',.1,.35,False)
    for x0,x1 in((AF,AF+1.1),(AB-1.1,AB)):w.bx('yel2',x0,x1,-.1,.06,YB,20.6,44)
    cornice(w,AF,AB,AE,1,1);ped(w,AF,AB,AE+.05,AE+1.75,'yel',0,.95);p=w.at(k,-.6);urn(p[0],p[1],AE+1.7,1.25)
    for v in(AF+.2,AB-.2):p=w.at(v,-.3);urn(p[0],p[1],AE+.25,.62)
for a0,a1 in((AL-.8,13),(31,AR+.8)):
    T.poly('zinc',[[a0,AF-.85,AE],[a1,AF-.85,AE],[a1,11.85,AE+1.75],[a0,11.85,AE+1.75]],21);T.poly('zinc',[[a1,AB+.85,AE],[a0,AB+.85,AE],[a0,11.85,AE+1.75],[a1,11.85,AE+1.75]],21)
# ================= the tall middle of the front
BLU,BRU,BF=12.0,31.9,4.6;BE=24.75;CU=22.0;w=Wall(T,'S',BF)
for f,b in(('W',BLU),('E',BRU)):
    s=Wall(T,f,b);s.bx('gran',BF,AF,-1,.2,Z0,YB,45);pierce(s,'yel',BF,AF,YB,BE-1.7,[],44)
    for z in(14.9,16.6,18.3,20.0,21.7):s.bx('lite',BF-.03,AF,-.2,.03,z,z+.45)
    s.bx('gran',BF,21.5,-1,.03,22.4,BE-1.0);cornice(s,BF,21.5,BE,1,0);s.bx('yel',AF,21.5,-1,0,20,22.4,44)
w.bx('gran',BLU,BRU,-1,.12,RT,YB)
for a0,a1 in((BLU,14.3),(29.7,BRU)):
    w.bx('gran',a0,a1,-1,.2,Z0,RT,45);pierce(w,'yel',a0,a1,YB,BE-1.7,[])
    for z in(14.9,16.6,18.3,20.0,21.7):w.bx('lite',a0-.03,a1,-.2,.03,z,z+.45)
    w.bx('gran',a0,a1,-1,.05,22.4,BE-1.0)
    x=(a0+a1)/2+(.05 if a0<20 else -.05);w.bx('ink',x-.72,x+.72,.03,.12,14.0,20.7);w.fl('orn',x-.55,x+.55,.13,20.1,20.18);w.fl('orn',x-.45,x+.45,.13,19.88,19.94);w.fl('yel',x-.5,x+.5,.13,14.7,14.85)
cornice(w,BLU,BRU,BE,1,1,fr=False)
OPS=[(CU-3.9,2.2,YB,18.7,True),(CU,2.2,YB,18.7,True),(CU+3.9,2.2,YB,18.7,True)]
pierce(w,'yel',14.3,29.7,YB,19.9,OPS)
for i,o in enumerate(OPS):
    glass(w,*o,lit=False,nx=1,bar=.5);arc(w,o[0],17.6,1.1,1.55,.12,'lite2',10);w.bx('lite2',o[0]-.28,o[0]+.28,-.1,.25,18.6,19.32);w.bx('lite2',o[0]-1.25,o[0]+1.25,-.1,.12,19.3,19.85);text(w,('IBSEN','HOLBERG','BJØRNSON')[i],o[0],19.44,.27,.17,lw=.16,sp=.3)
    for s in(-1,1):w.bx('lite',o[0]+s*1.3-.25,o[0]+s*1.3+.25,-.1,.1,17.35,17.6);w.fl('trim',o[0]+s*.75-.3,o[0]+s*.75+.3,-.25,YB,17.2)
    w.bx('lite',o[0]-1.7,o[0]+1.7,-.2,.05,19.9,20.35);w.bx('yel',o[0]-1.95,o[0]+1.95,-.5,-.02,20.35,21.95,44);w.bx('lite2',o[0]-.24,o[0]+.24,-.2,.12,20.1,21.8)
    for s in(-1,1):w.fl('glass',o[0]+s*.68-.42,o[0]+s*.68+.42,.0,20.5,21.65,24);w.bx('lite2',o[0]+s*1.2-.12,o[0]+s*1.2+.12,-.1,.12,21.7,22.2)
w.bx('gran',14.3,29.7,-1,.0,21.9,22.5)
PV=3.35
for k in(-5.65,-1.9,1.9,5.65):column(CU+k,PV,YB-.1,22.35,.64);capital(Wall(T,'S',PV),CU+k,0,22.4,.64)
pf=Wall(T,'S',2.72)
for a0,a1 in((14.25,15.75),(28.25,29.75)):T.box('gran',a0,a1,2.75,BF,YB-.2,22.4);[pf.ln(YB+.9*i,a0,a1,-.03,'dgran',.025) for i in range(1,10)];T.box('lite2',a0-.1,a1+.1,2.65,BF,21.8,22.4)
T.box('gran',14.2,29.8,2.7,BF,22.4,23.75);T.box('mould',14.1,29.9,2.6,BF,22.9,23.0);pf.bx('lite',CU-4.6,CU+4.6,-.1,.12,22.55,23.65);text(pf,'NATIONALTHEATER',CU,22.8,.62,.18,lw=.15,sp=.28)
cornice(pf,14.2,29.8,BE,1,1,fr=False);ped(pf,14.0,30.0,BE+.05,27.4,'yel',0,1.0,False)
pf.bx('lite',CU-2.7,CU+2.7,-.2,-.05,BE+.1,BE+.3)
for i,(k,H) in enumerate(((-2.2,.75),(-1.5,1.25),(-.75,1.2),(0,1.95),(.8,1.25),(1.5,1.0),(2.2,.7))):u=CU+k;z=BE+.2;T.lathe('lite2',u,2.75,[[.42,z],[.4,z+H*.3],[.27,z+H*.55],[.29,z+H*.75],[.1,z+H*.85]],8,23,.6);T.ball('lite2',u+.04,2.68,z+H*.93,.13,6);T.tube('lite2',[u,2.62,z+H*.7],[u+(.5 if i%2 else -.5),2.58,z+H*(.5+.35*(i==3))],.09,.06,5)
T.box('dgran',CU-.6,CU+.6,2.3,3.5,27.35,27.8);T.ball('verd2',CU,2.8,28.45,.55,10,23,.75)
for s in(-1,1):T.poly('verd2',[[CU+s*.3,2.8,28.6],[CU+s*1.25,2.8,29.05],[CU+s*.5,2.8,28.1]]);T.poly('verd2',[[CU+s*.5,2.8,28.1],[CU+s*1.25,2.8,29.05],[CU+s*.3,2.8,28.6]])
T.tube('orn',[CU,4.4,27.3],[CU,4.4,37.5],.09,.05,6);T.poly('red',[[CU+.05,4.4,37.3],[CU+1.7,4.4,37.0],[CU+1.7,4.4,36.4],[CU+.05,4.4,36.3]]);T.poly('red',[[CU+.05,4.4,36.3],[CU+1.7,4.4,36.4],[CU+1.7,4.4,37.0],[CU+.05,4.4,37.3]])
for a0,a1 in((BLU-.9,CU),(BRU+.9,CU)):q_=[[a0,3.6,BE],[a1,3.6,27.6],[a1,21.6,27.6],[a0,21.6,BE]];T.poly('zinc',q_ if a0>a1 else q_[::-1],21)
for s in(-1,1):q_=[[CU+s*8.8,1.9,BE+.2],[CU,1.9,27.5],[CU,4,27.55],[CU+s*8.8,4,BE+.25]];T.poly('zinc',q_ if s>0 else q_[::-1],21)
T.poly('yel',[[BRU,21.55,24.6],[BLU,21.55,24.6],[CU,21.55,27.5]],44)
for u0,u1 in((11.6,13.5),(30.4,32.3)):T.box('tower',u0,u1,4.6,7.8,23.5,30.2,23);T.box('zinc',u0-.08,u1+.08,4.5,7.9,30.2,30.35);[T.box('zinc',u0-.02,u1+.02,4.58+i*1.07,4.62+i*1.07,24.6,30.2) for i in range(4)]
# entrance: rough piers carry the balcony
T.box('gran',14.0,30.0,-2.3,BF,Z0,7.55,30)
for i in range(3):T.box('gran',14.6,29.4,-2.3-.4*(i+1),-2.2,Z0,7.4-.17*i,30)
for u in(12.9,31.1):T.box('gran',u-1.3,u+1.3,-3.4,-1.2,Z0,7.7,30);T.tube('iron',[u,-2.3,7.7],[u,-2.3,10.4],.06,.04,6);T.lathe('iron',u,-2.3,[[.08,10.4],[.35,10.55],[.3,10.62]],8);T.solid([[u-1.3,-3.4],[u+1.3,-3.4],[u+1.3,-1.2],[u-1.3,-1.2]])
for k,sq,R in((-6.55,1,.72),(-2.1,0,.56),(2.1,0,.56),(6.55,1,.72)):rustic(CU+k,.45,7.6,11.6,R,bool(sq));T.box('gran',CU+k-R-.1,CU+k+R+.1,.45-R-.1,.45+R+.1,11.6,11.95);lantern(Wall(T,'S',.45-R),CU+k,10.4)
T.box('gran',14.6,29.4,-.35,BF,11.95,12.5);T.box('mould',14.3,29.7,-.65,BF,12.5,12.85);T.box('dgran',14.6,29.4,-.35,-.05,12.85,13.65);T.box('mould',14.5,29.5,-.42,.02,13.65,13.8)
for u in(14.6,29.2):T.box('dgran',u,u+.25,-.35,BF,12.85,13.7)
for i in range(30):x=15.2+i*.48;T.box('mould',x,x+.16,-.42,-.35,12.95,13.6)
w=Wall(T,'S',BF+.1);pierce(w,'gran',14.3,29.7,7.5,12.0,[(CU+k,1.95,7.55,11.7,True) for k in(-3.97,0,3.97)],45)
for k in(-3.97,0,3.97):door(w,CU+k,1.95,7.55,10.3,'warm');glass(w,CU+k,1.95,10.35,11.7,True,lit=True,d=-.24);arc(w,CU+k,11.7-.975,.98,1.5,.1,'lite',10);w.bx('lite',CU+k-1.5,CU+k-.98,-.2,.1,7.55,10.7);w.bx('lite',CU+k+.98,CU+k+1.5,-.2,.1,7.55,10.7)
# small porches in the corners
for s,u0,u1 in((-1,8.6,12.0),(1,31.9,35.3)):
    T.box('gran',u0-.3,u1+.3,5.0,AF,Z0,7.5,30);T.box('gran',u0-.7,u1+.7,4.5,AF,Z0,7.3,30);T.box('gran',u0,u1,5.3,AF,11.7,12.4);T.box('mould',u0-.3,u1+.3,5.0,AF,12.4,12.75);x=u0+.55 if s<0 else u1-.55
    rustic(x,5.9,7.5,11.7,.42);T.box('dgran',x-.4,x+.4,7.6,AF,7.5,11.7,45);m=(u0+u1)/2;fw.fl('wood',m-.7,m+.7,.2,7.5,10.3);fw.fl('warm',m-.55,m+.55,.21,10.4,11.3,40)
    for i in range(7):T.box('dgran',u0+.1+i*(u1-u0-.3)/6,u0+.25+i*(u1-u0-.3)/6,5.2,5.35,12.75,13.3)
    T.box('mould',u0-.1,u1+.1,5.1,5.45,13.3,13.45);T.box('dgran',x-.35,x+.35,5.0,5.6,12.75,13.75);T.solid([[u0,5.3],[u1,5.3],[u1,AF],[u0,AF]])
# ================= foyer: low side aisles, and the high middle with small windows
V7=[17.05,20.6,24.1,27.6,31.2,34.8,38.0];QB,QT=39.5,17.1
for f,b,hi in(('W',4.1,6.8),('E',38.8,36.4)):
    w=Wall(T,f,b);north=f=='E';base(w,AB,QB,slits=[v for i,v in enumerate(V7) if i in(1,2,4,5)])
    D=[3,0,6] if north else [3,0];red=[(v,1.35,9.6,11.9,False) for i,v in enumerate(V7) if i not in D]+[(V7[i],1.5,BA,12.05,False) for i in D]
    pierce(w,'redb',AB,QB,BA,RT,red)
    for i,v in enumerate(V7):
        if i in D:
            bt=7.7 if north or i==0 else 7.0;w.bx('gran',v-.78,v+.78,-.5,.2,Z0,bt);w.fl('wood',v-.75,v+.75,.19,bt,BA);door(w,v,1.5,bt+.3,10.6);glass(w,v,1.5,10.7,12.05,False,lit=LIT(.6),d=-.2);w.bx('lite',v-1.05,v-.75,-.2,.24,bt,10.7);w.bx('lite',v+.75,v+1.05,-.2,.24,bt,10.7);w.bx('mould',v-1.2,v+1.2,-.1,.34,10.6,10.95);[w.bx('gran',v-1.2-.3*j,v+1.2+.3*j,.1,.6+.35*j,Z0,bt-.05-.17*j) for j in range(3)]
        else:glass(w,v,1.35,9.6,11.9,False,lit=LIT(.35));dress(w,v,1.35,9.6,11.9,False)
    bands(w,AB,QB);level(w,'yel',AB,QB,YB,16.3,[(v,1.3,13.95,16.15,True) for v in V7],lit=None)
    w.bx('lite',AB,QB,-1,.02,16.3,16.55);cornice(w,AB,QB,QT,k=.62,fr=False,den=.7)
    for i in range(6):v=(V7[i]+V7[i+1])/2;w.bx('orn2',v-.36,v+.36,-.1,.08,15.0,16.25);p=w.at(v,.1);T.ball('lite2',p[0],p[1],15.65,.22,6)
    for v in(15.95,22.35,33.0,39.2):pipe(w,v,7.5,16.6)
    x0,x1=(b-.55,hi) if f=='W' else(b+.55,hi);q_=[[x0,AB,QT],[x0,QB,QT],[x1,QB,18.3],[x1,AB,18.3]];T.poly('zinc',q_ if f=='E' else q_[::-1],21)
    c=Wall(T,f,hi);level(c,'yel',AB,QB,18.0,20.75,[(v,.95,19.2,20.25,False) for v in V7],lit=None);c.bx('yel',AB,QB,-1,0,20.75,21,44);cornice(c,AB,QB,22.45)
    if not north:
        for v in(35.7,33.4,20.2,22.3,24.0):w.bx('black',v-.7,v+.7,.1,.3,8.75,9.45);w.fl(('post3','post1','post2')[int(v)%3],v-.6,v+.6,.31,8.83,9.37,40)
    else:
        # the portal with rough columns and a figure on top
        v=V7[3];p=[w.at(v+s*1.25,.75) for s in(-1,1)]
        for q_ in p:rustic(q_[0],q_[1],7.6,11.7,.5);T.box('gran',q_[0]-.7,q_[0]+.7,q_[1]-.7,q_[1]+.7,Z0,7.6)
        w.bx('dgran',v-1.95,v+1.95,-.1,1.35,11.7,12.2);ped(w,v-1.8,v+1.8,12.2,13.2,'gran',1.1,.5,False);q_=w.at(v,.9);T.box('dgran',q_[0]-.45,q_[0]+.45,q_[1]-.45,q_[1]+.45,12.8,13.9);T.lathe('dgran',q_[0],q_[1],[[.42,13.9],[.38,14.4],[.26,14.9],[.3,15.3],[.1,15.5]],9);T.ball('dgran',q_[0],q_[1],15.7,.2,8,23,.25)
        for s in(-1,1):q_=w.at(v+s*1.5,1.0);T.ball('dgran',q_[0],q_[1],13.0,.32,8);lantern(w,v+s*2.0,10.9)
        lantern(w,V7[0]-.1,11.0);lantern(w,V7[6],11.0)
        for v in(18.9,22.3,30,33,36.5):q_=w.at(v,2.0);T.box('gran',q_[0]-.45,q_[0]+.45,q_[1]-.45,q_[1]+.45,6.8,8.1,45);T.ball('green',q_[0],q_[1],8.3,.5,7,29,.4)
for s,e in((-1,6.8),(1,36.4)):q_=[[e+s*.85,21.4,22.45],[e+s*.85,44.5,22.45],[MU,44.5,26.75],[MU,21.4,26.75]];T.poly('zinc',q_ if s>0 else q_[::-1],21)
# ================= shoulders, stage house and rear wing: blocks with the same three rows of windows
ROW=((9.6,11.9,False),(13.95,16.45,True),(18.45,20.45,False))
def rows(w,a0,a1,mids,e0=0,e1=0,wd=1.2,top=22.45,slit=(),att=True,lun=(),lit=None,skip=()):
    O=lambda j:[(k,wd,*ROW[j]) for k in mids]+[(k,.6,*ROW[j][:2],False) for k in slit]
    base(w,a0,a1,e0,e1,slits=mids);level(w,'redb',a0,a1,BA,RT,O(0),lit);bands(w,a0,a1,e0,e1);level(w,'yel',a0,a1,YB,17.75,O(1),lit);w.bx('mould',a0-.1*e0,a1+.1*e1,-1,.1,17.75,17.95);level(w,'yel',a0,a1,17.95,20.8,O(2),lit);cornice(w,a0,a1,top,e0,e1)
    if att:
        w.bx('yel',a0+.35*e0,a1-.35*e1,-1.2,-.35,top,24.1,44);w.bx('gran',a0+.2*e0,a1-.2*e1,-1.2,-.2,24.1,24.3);w.bx('zinc',a0+.15*e0,a1-.15*e1,-1.2,-.15,24.3,24.4)
        for k in lun:glass(w,k,1.1,22.75,23.35,True,lit=LIT(.4),d=-.33,nx=0,bar=.0);arc(w,k,22.8,.55,.75,-.31,'lite',6)
def corners(w,a0,a1,s0=1,s1=1):
    for on_,x0,x1 in((s0,a0,a0+.95),(s1,a1-.95,a1)):
        if on_:w.bx('yel2',x0,x1,-.1,.05,YB,20.65,44)
SM=54.15
for f,L in(('W',dict(sh=1.9,tr=0.0,f1=1.9,f2=6.3,h=10.7)),('E',dict(sh=40.4,tr=42.3,f1=40.4,f2=36.1,h=31.7))):
    N=f=='E';o=lambda b:Wall(T,f,b)
    w=o(L['sh']);rows(w,QB,45.1,[42.3],1,0,att=False);corners(w,QB,45.1,1,0);x=(L['sh'],6.8) if f=='W' else(36.4,L['sh']);E_=Wall(T,'S',QB);rows(E_,*x,[],1 if not N else 0,1 if N else 0,att=False)
    w=o(L['tr'])
    if not N:rows(w,45.1,63.2,[SM+k for k in(-6.6,-3.95,-1.3,1.35,4.0)][0:5],1,1,slit=(46.0,61.0),lun=[SM+k*2.7 for k in(-2,-1,0,1,2)]);corners(w,45.1,63.2)
    else:
        rows(w,45.1,63.2,[],1,1,slit=(SM-7.9,SM+7.9),lun=(SM-7.6,SM+7.6));g=o(L['tr']+.35);g.bx('gran',SM-7.0,SM+7.0,-.6,.05,Z0,BA);n=8
        O=[(SM+k,1.35,9.7,11.9,False) for k in(-3.6,0,3.6)]
        for i in range(7):z=BA+i*.53;pierce(g,'gran',SM-7.0,SM+7.0,z+.05,z+.53,[(k,wd,max(b,z+.05),min(t,z+.53),False) for k,wd,b,t,_ in O if b<z+.5 and t>z+.08],45);g.bx('dgran',SM-7,SM+7,-.6,-.06,z,z+.05) if z>12 or z<9.6 else None
        for q_ in O:glass(g,*q_,lit=LIT(.7),d=-.3)
        g.bx('gran',SM-7.1,SM+7.1,-.6,.1,RT,BL);g.bx('mould',SM-7.2,SM+7.2,-.6,.3,BL,YB);level(g,'yel',SM-7,SM+7,YB,17.6,[(SM+k,1.35,14.0,16.8,True) for k in(-3.6,0,3.6)],m=44);level(g,'yel',SM-7,SM+7,17.6,21.1,[(SM+k,1.3,18.55,20.6,False) for k in(-3.6,0,3.6)])
        for k in(-5.45,-1.8,1.8,5.45):p=g.at(SM+k,.35);column(p[0],p[1],YB,21.3,.5);capital(g,SM+k,.35,21.35,.5)
        for k in(-6.55,6.55):g.bx('gran',SM+k-.62,SM+k+.62,-.3,.55,YB,21.35);[g.ln(YB+.95*i,SM+k-.62,SM+k+.62,.55,'dgran',.025) for i in range(1,8)]
        g.bx('gran',SM-7.2,SM+7.2,-.5,.6,21.35,21.75);g2=o(L['tr']+.95);cornice(g2,SM-7.3,SM+7.3,22.55,1,1,fr=False);ped(g2,SM-7.4,SM+7.4,22.6,25.2,'yel',0,.95);p=g2.at(SM,-.4);urn(p[0],p[1],25.2,1.3,'dgran')
        for k in(-6.1,6.1):lantern(g,SM+k,11.4)
    w=o(L['f1']);rows(w,63.2,68.5,[65.9],0,1);corners(w,63.2,68.5,0,1);B_=Wall(T,'N',68.5);x=(L['f1'],L['f2']) if f=='W' else(L['f2'],L['f1']);rows(B_,*x,[],1 if not N else 0,1 if N else 0)
    for v0,ff in((45.1,'S'),(63.2,'N')):x=(L['tr'],L['sh']) if f=='W' else(L['sh'],L['tr']);rows(Wall(T,ff,v0),*x,[],1 if not N else 0,1 if N else 0)
    w=o(L['f2']);rows(w,68.5,70.7,[],0,1);B_=Wall(T,'N',70.7);x=(L['f2'],L['h']) if f=='W' else(L['h'],L['f2']);rows(B_,*x,[],1 if not N else 0,1 if N else 0)
    # the tall decorated window over the stage door
    k=(x[0]+x[1])/2;B_.bx('wood',k-.6,k+.6,0,.14,7.4,9.9);B_.bx('dgran',k-1.15,k+1.15,0,.75,10.5,10.75);B_.bx('dgran',k-1.15,k+1.15,.65,.75,10.75,11.5);B_.bx('lite',k-1.05,k+1.05,0,.18,10.75,15.2);B_.fl('warm',k-.6,k+.6,.19,11,14.6,40);ped(B_,k-1.1,k+1.1,15.2,16.0,'gran',.2,.5,False);B_.bx('lite',k-.8,k+.8,0,.1,16.3,18.4);B_.fl('warm',k-.6,k-.12,.11,16.5,18.3,40);B_.fl('warm',k+.12,k+.6,.11,16.5,18.3,40);arc(B_,k,18.6,.0,.6,.08,'orn2',8);arc(B_,k,18.6,.6,.95,.14,'lite2',8)
    w=o(L['h']);rows(w,70.7,81.8,[74.3,78.0],0,1,lun=(74.3,78.0));corners(w,70.7,81.8,0,1)
    for v in(70.9,81.0):pipe(w,v,7.6,21.5)
    pipe(o(L['tr']),45.5,7.6,21.5)
    if N:
        for v in(73,):lantern(w,81.2,11.2)
        lantern(o(L['f1']),67.9,11.2);lantern(o(L['f2']),70.4,11.2);lantern(o(L['sh']),44.4,11.3)
# back wall
w=Wall(T,'N',81.8);BC=21.2;rows(w,10.7,31.7,[BC-8.4,BC-6.0,BC+6.0,BC+8.4],1,1,lun=(BC-8.2,BC-6.0,BC+6.0,BC+8.2));corners(w,10.7,31.7)
g=Wall(T,'N',82.15);R=2.75;pierce(g,'yel',BC-4.6,BC+4.6,YB,21.0,[(BC,2*R,14.6,18.1+R,True)]);arc(g,BC,18.1,R,R+.6,.1,'lite2',12);glass(g,BC,2*R,18.4,18.1+R,True,lit=False,d=-.3,nx=2,bar=.05,fr='lite')
for x0,x1 in((BC-2.7,BC-1.0),(BC-.8,BC+.8),(BC+1.0,BC+2.7)):g.fl('glass',x0,x1,-.3,14.6,17.7,24)
g.bx('lite',BC-R,BC+R,-.4,-.1,17.7,18.4)
for x in(BC-.9,BC+.9):g.bx('lite',x-.14,x+.14,-.4,-.05,14.6,20.4)
g.bx('orn2',BC-.4,BC+.4,-.1,.25,20.7,21.5);cornice(g,BC-4.6,BC+4.6,22.45,1,1,fr=False);ped(g,BC-5.2,BC+5.2,22.5,24.6,'yel',0,.9)
for x in(BC-4.2,BC+4.2):T.box('dgran',x-.5,x+.5,80.6,81.6,24.3,25.0);T.lathe('dgran',x,81.1,[[.4,25],[.45,25.6],[.2,26.5],[0,26.8]],8);[T.poly('dgran',(lambda q_:q_ if s>0 else q_[::-1])([[x+s*.2,81.1,25.3],[x+s*.95,81.1,26.6],[x+s*.75,81.1,27.2],[x+s*.2,81.1,26.4]])) for s in(-1,1)]
for i in range(20):x=BC-3.6+i*.38;T.box('dgran',x-.06,x+.06,81.2,81.35,24.4,25.0)
T.box('dgran',BC-3.7,BC+3.7,81.15,81.4,25.0,25.12)
T.tube('yel2',[BC+.4,79.7,24],[BC+.4,79.7,30.6],1.0,.95,16,44);T.lathe('gran',BC+.4,79.7,[[1.02,25.2],[1.02,25.5]],16);T.lathe('mould',BC+.4,79.7,[[1.05,30.3],[1.05,30.7],[.7,30.7]],16);T.lathe('black',BC+.4,79.7,[[.7,30.68],[0,30.68]],12)
# the low yard at the back with its gate
D0,D1,DV=11.9,30.4,86.9;w=Wall(T,'N',DV)
for ww,a0,a1,e in((w,D0,D1,(1,1)),(Wall(T,'W',D0),81.8,DV,(0,1)),(Wall(T,'E',D1),81.8,DV,(0,1))):ww.bx('gran',a0-.15*e[0],a1+.15*e[1],-.6,.15,Z0+.8,9.4);ww.bx('redb',a0,a1,-.6,0,9.4,12.1,44);ww.bx('gran',a0-.2*e[0],a1+.2*e[1],-.6,.2,12.1,12.35);ww.bx('mould',a0-.35*e[0],a1+.35*e[1],-.7,.35,12.35,12.6)
T.poly('slate',[[D0,81.8,12.4],[D1,81.8,12.4],[D1,DV,12.4],[D0,DV,12.4]],22)
for x0,x1,c in((22.9,29.6,'post1'),(12.6,19.3,'post2')):w.bx('black',x0-.06,x1+.06,0,.1,9.7,11.5);w.fl(c,x0,x1,.11,9.75,11.45)
for x0 in(24.2,21):
    for i in range(8):pass
for s in(-1,1):w.bx('redb',BC+s*1.75-.5,BC+s*1.75+.5,-.6,.55,8.6,13.0,44);w.bx('dgran',BC+s*1.75-.6,BC+s*1.75+.6,-.7,.65,13.0,14.4);T.ball('dgran',BC+s*1.75,DV+.0,14.7,.4,8)
w.bx('dgran',BC-2.4,BC+2.4,-.6,.6,13.0,13.6);w.bx('ink',BC-1.25,BC+1.25,-.2,.25,8.6,12.2);w.fl('warm',BC-1.2,BC+1.2,.26,12.2,12.7,40);arc(w,BC,12.7,.0,1.25,.27,'dgran',8);T.ball('dgran',BC,DV-.1,14.3,1.15,12,23,1.5)
for i in range(5):
    for s in(-1,1):w.fl('mould',BC+s*.6-.42,BC+s*.6+.42,.262,8.8+i*.66,9.3+i*.66)
# ================= roofs, drum and dome
for u0,u1,v0,v1 in((.8,41.5,45.6,62.7),(2.6,39.7,62.7,67.8),(7,35.4,67.8,70.2),(11.3,31.1,70.2,81.2)):T.box('slate',u0,u1,v0,v1,23.6,24.15,22)
T.box('slate',7,36.2,11.5,21.8,21.5,22.3,22)
for u0,u1 in((1.9,8),(35,40.4)):T.box('slate',u0,u1,39.5,45.75,22.0,22.5,22)
for u in(18.2,25.6):
    T.poly('zinc',[[u+1.9,64.5,24.6],[u+1.9,79,24.6],[u,79,27.5],[u,64.5,27.5]],21);T.poly('zinc',[[u-1.9,79,24.6],[u-1.9,64.5,24.6],[u,64.5,27.5],[u,79,27.5]],21)
    T.poly('yel',[[u+1.9,79,24.1],[u-1.9,79,24.1],[u-1.9,79,24.6],[u,79,27.5],[u+1.9,79,24.6]],44)
U0,U1,VV0,VV1=9.3,33.2,44.3,63.2;DC=(U0+U1)/2;VC=(VV0+VV1)/2;DT=30.6
for f,b,a0,a1 in(('S',VV0,U0,U1),('N',VV1,U0,U1),('W',U0,VV0,VV1),('E',U1,VV0,VV1)):
    w=Wall(T,f,b);m=(a0+a1)/2;w.bx('yel',a0,a1,-1,0,22,28.0,44);w.bx('lite',a0-.05,a1+.05,-1,.05,26.0,26.25);cornice(w,a0,a1,28.7,1,1,fr=False)
    w.bx('yel',a0+.5,a1-.5,-1.3,-.5,28.6,30.0,44);w.bx('mould',a0+.3,a1-.3,-1.3,-.3,30.0,30.35);w.bx('zinc',a0+.2,a1-.2,-1.4,-.2,30.35,DT)
    for k in(-7,-4.5,4.5,7):w.fl('black',m+k-.4,m+k+.4,-.49,28.95,29.8)
    if f in'WE':
        g=Wall(T,f,b);g.bx('yel',m-5.2,m+5.2,-1.2,-.1,28.7,30.6,44);cornice(g,m-5.4,m+5.4,30.7,1,1,k=.6,fr=False);ped(g,m-5.6,m+5.6,30.75,33.0,'yel',-.1,.7);p=g.at(m,-.5);T.ball('dgran',p[0],p[1],33.6,.4,8,23,.7);[T.poly('dgran',(lambda q_:q_ if s>0 else q_[::-1])([[p[0],p[1]+s*.1,33.4],[p[0],p[1]+s*1.0,34.3],[p[0],p[1]+s*.3,33.9]])) for s in(-1,1)]
        for y in(.0,):pass
for u in(U0+1.1,U1-1.1):
    for v in(VV0+1.1,VV1-1.1):T.box('gran',u-1.15,u+1.15,v-1.15,v+1.15,28.6,31.2);T.box('mould',u-1.3,u+1.3,v-1.3,v+1.3,31.2,31.45);T.box('gran',u-.62,u+.62,v-.62,v+.62,31.45,33.3);T.box('mould',u-.85,u+.85,v-.85,v+.85,33.3,33.55);T.box('mould',u-.7,u+.7,v-.7,v+.7,33.55,33.8)
HX,HY,DB,DH=10.9,8.6,DT-.2,8.7;n=9;ring=[]
for i in range(n+1):t=math.radians(82)*i/n;c_=math.cos(t)**.92;ring.append((HX*c_,HY*c_,DB+DH*math.sin(t)))
for i in range(n):
    a,b,z0=ring[i];c_,d,z1=ring[i+1];P=[[-a,-b],[a,-b],[a,b],[-a,b]];Q=[[-c_,-d],[c_,-d],[c_,d],[-c_,d]]
    for j in range(4):k=(j+1)%4;T.poly('slate',[[DC+P[j][0],VC+P[j][1],z0],[DC+P[k][0],VC+P[k][1],z0],[DC+Q[k][0],VC+Q[k][1],z1],[DC+Q[j][0],VC+Q[j][1],z1]],20);T.tube('zinc',[DC+P[j][0],VC+P[j][1],z0],[DC+Q[j][0],VC+Q[j][1],z1],.22,.22,6)
    for s in(-1,1):
        for x in(-.33,.33):T.tube('zinc',[DC+a*x,VC+s*b,z0],[DC+c_*x,VC+s*d,z1],.1,.1,5);T.tube('zinc',[DC+s*a,VC+b*x,z0],[DC+s*c_,VC+d*x,z1],.1,.1,5)
zt=ring[-1][2];T.box('zinc',DC-2.4,DC+2.4,VC-2.2,VC+2.2,zt-.8,zt+.15)
for f,b in(('S',VC-HY+.35),('N',VC+HY-.35)): # round windows in the dome
    w=Wall(T,f,b);w.bx('zinc',DC-1.1,DC+1.1,-2.4,.1,31.4,34.0);arc(w,DC,33.1,.0,.62,.14,'black',12,0,360);arc(w,DC,33.1,.6,1.0,.18,'orn2',12,0,360);p=w.at(DC,-.3);T.lathe('zinc',p[0],p[1],[[.9,34],[.5,34.7],[.2,35.2],[0,35.8]],8)
z=zt+.15;T.lathe('zinc',DC,VC,[[1.9,z],[1.9,z+.5],[1.5,z+.6],[1.5,z+.9]],8)
for i in range(8):t=math.pi/4*(i+.5);x,y=DC+1.15*math.cos(t),VC+1.15*math.sin(t);T.tube('zinc',[x,y,z+.9],[x,y,z+3.1],.17,.15,6)
T.lathe('ink',DC,VC,[[.7,z+.9],[.7,z+3.1]],8);T.lathe('zinc',DC,VC,[[1.5,z+3.1],[1.55,z+3.4],[1.0,z+3.7],[1.05,z+4.2],[.55,z+4.7],[.75,z+5.3],[.6,z+5.8],[.25,z+6.2],[.35,z+6.7],[.2,z+7.0],[.1,z+8.3],[0,z+9.2]],10)
# ================= the two poets in front, on rough granite
def poet(u,v,back):
    z=T.g(u,v);T.lathe('gran',u,v,[[1.5,z-.4],[1.5,z+.35],[1.25,z+.4]],8,45);rustic(u,v,z+.4,z+3.0,.85);T.box('gran',u-.85,u+.85,v-.85,v+.85,z+3.0,z+3.25);figure(T,u,v,z+3.25,1,1.05);T.solid([[u-1.2,v-1.2],[u+1.2,v-1.2],[u+1.2,v+1.2],[u-1.2,v+1.2]])
    if back:T.lathe('verd',u,v+.05,[[.62,z+3.6],[.56,z+4.8],[.5,z+5.6],[.42,z+5.9]],12,23,.75)
    else:T.lathe('verd',u,v+.05,[[.5,z+3.7],[.44,z+5.0],[.46,z+5.8],[.3,z+6.0]],12,23,.7)
poet(9.8,-8.6,False);poet(32.2,-8.7,True)
# ---- everything together
mid=pickle.load(open('/home/claude/build/mid.pkl','rb'))['out'];F='/home/claude/site3/data/homes.json';H=[h for h in json.load(open(F)) if h.get('n')!='nt']
cen=lambda i:[round(float(v),2) for v in np.array(mid[i]['p'].exterior.coords)[:-1].mean(0)]
# paving: under the house and its porches, a walk along the park side, and the square behind the house
C['pave']='#a8a59d';PAL=list(C);ci=PAL.index
for q_ in([[-1.5,-3],[44,-3],[47,40],[47,107],[-1,107],[-1.5,40]],):T.ground_('pave',q_,39)
# five parts share one centre, so they are taken away by `gone`, and the recipe hangs on the front wing
T.solid([[1.9,39.5],[40.4,39.5],[40.4,45.1],[1.9,45.1]])
MID5=[135451,135701,135702,135703,135711,135714,135715]
H.append(dict(n='nt',t='6_8',c=cen(135710),o=[round(float(x),3) for x in T.o],a=round(T.a,3),pal=[C[k] for k in PAL],low=8.0,parts=T.P,gone=[cen(i) for i in MID5]))
H+=[dict(n='nt',t='6_8',c=cen(i)) for i in[*range(135697,135701),*range(135704,135710),135712,135713]]
s=json.dumps(H,separators=(',',':'));open(F,'w').write(s);print(len(T.P),'parts',len(s)//1000,'kB')
