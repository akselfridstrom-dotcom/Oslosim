# Stortinget, measured in sixteen photos and in the height scan. u from the left as seen from Eidsvolls plass, v from the front to the back, z above the sea
import json,math,random,pickle,numpy as np
from stground import OUT,INN,zroad,zup,f as interp
src=open('/home/claude/city/ntgen.py').read();exec(src[:src.index("MU=21.6")])
C.update(yb='#c1b190',yb2='#b2a282',pale='#cdc4ab',stone='#7d685f',stone2='#69574f',plin='#9c8276',plin2='#877065',blk='#23262a',conc='#8d8b86',span='#2b2e33',walk='#b5b0a6',pave='#a39e95',mb='#baa98a',blind2='#b4b1a7',rf='#454a50',rf2='#59646b',door='#4a2527',oak='#a57f4c',frame='#4b3226',lion='#988470',mane='#7f6b58',lamp2='#ffd38a',flr='#c8202f',flw='#f2f2f0',flb='#14285a',cob='#7d7a76',yel='#c1b190',lite='#7d685f',lite2='#7d685f',mould='#69574f',orn2='#7d685f',wood='#4b3226')
PAL=list(C);ci=PAL.index
def arc(w,k,zc,r0,r1,d,c,n=8,a0=0,a1=180,m=23):
    n=max(4,round(n*.7)) if a1-a0<200 else n
    for i in range(n):
        A,B=[math.radians(a0+(a1-a0)*(i+j)/n) for j in(0,1)];P=[(k+math.cos(A)*r0,zc+math.sin(A)*r0),(k+math.cos(A)*r1,zc+math.sin(A)*r1),(k+math.cos(B)*r1,zc+math.sin(B)*r1),(k+math.cos(B)*r0,zc+math.sin(B)*r0)]
        Q=[w.at(a,d,z) for a,z in P];w.h.poly(c,Q if w.f in'SE' else Q[::-1],m)
        if r1>.95 and d>0:Q=[w.at(P[1][0],d,P[1][1]),w.at(P[1][0],d-.15,P[1][1]),w.at(P[2][0],d-.15,P[2][1]),w.at(P[2][0],d,P[2][1])];w.h.poly(c,Q if w.f in'SE' else Q[::-1],m)
def group(places,draw): # draw(house) once, shown at every place (u,v,turn)
    g=House((0,0),0);draw(g);T.P.append(['I',[[r(x) for x in p] for p in places],g.P])
T=House((-566.36281684,378.06181018),-119.7615131);random.seed(11);LIT=lambda p=.17:random.random()<p
class FW: # a flat wall in any direction: p0 where a=0, e along it, seen from outside a runs to the right
    f='S'
    def __init__(s,h,p0,ang):s.h,s.p=h,p0;t=math.radians(ang);s.e=(math.cos(t),math.sin(t));s.n=(s.e[1],-s.e[0])
    def at(s,a,d,z=0):return[s.p[0]+s.e[0]*a+s.n[0]*d,s.p[1]+s.e[1]*a+s.n[1]*d,z]
    fl=Wall.fl
    def bx(s,c,a0,a1,d0,d1,z0,z1,m=23):
        d0,d1=min(d0,d1),max(d0,d1);q=lambda a,d,z:s.at(a,d,z);P=s.h.poly
        P(c,[q(a0,d1,z0),q(a1,d1,z0),q(a1,d1,z1),q(a0,d1,z1)],m)
        if d1-d0>.02:
            d=max(d0,d1-.7);P(c,[q(a1,d1,z0),q(a1,d,z0),q(a1,d,z1),q(a1,d1,z1)],m);P(c,[q(a0,d,z0),q(a0,d1,z0),q(a0,d1,z1),q(a0,d,z1)],m);P(c,[q(a0,d1,z1),q(a1,d1,z1),q(a1,d,z1),q(a0,d,z1)],m);P(c,[q(a0,d,z0),q(a1,d,z0),q(a1,d1,z0),q(a0,d1,z0)],m)
def Q(w,c,P,d,m=23):w.h.poly(c,[w.at(a,d,z) for a,z in(P if w.f in'SE' else P[::-1])],m)
def corb(w,a0,a1,z,den=.62,c='yb'): # small round arches under the cornice, z = top of the cornice
    w.bx(c,a0,a1,-.3,.3,z-.62,z-.28);w.bx('stone',a0-.05,a1+.05,-.3,.42,z-.28,z-.12);w.bx('rf',a0-.08,a1+.08,-.3,.5,z-.12,z)
    n=max(1,round((a1-a0)/den))
    for i in range(n+1):x=a0+(a1-a0)*i/n;w.bx(c,x-.12,x+.12,0,.27,z-1.05,z-.62)
def teeth(w,a0,a1,z,den=.5,c='yb2'):
    n=max(1,round((a1-a0)/den));w.bx(c,a0,a1,-.1,.13,z-.14,z)
    for i in range(n):x=a0+(a1-a0)*(i+.5)/n;w.bx(c,x-.09,x+.09,0,.12,z-.38,z-.14)
def quoin(w,a,z0,z1,s,c='stone'): # s=1: the stones reach to the right of the corner, -1 to the left, 0 to both sides
    n=max(1,round((z1-z0)/.47));h=(z1-z0)/n
    for i in range(n):l=.88 if i%2 else .58;w.bx(c,a-(l if s<1 else .1),a+(l if s>-1 else .1),-.05,.1,z0+i*h+.02,z0+(i+1)*h,45)
def crest(w,a,z,s=1.,c='stone2'):
    x,y,_=w.at(a,.05);T.lathe(c,x,y,[[.62*s,z-.15],[.62*s,z+.05],[.4*s,z+.15],[.5*s,z+.5*s],[.33*s,z+.85*s],[0,z+1.0*s]],8)
def bud(w,a,z,s=.42):x,y,_=w.at(a,.12);T.lathe('stone2',x,y,[[s*.8,z-.35],[s,z-.1],[s*.9,z+.15],[0,z+.55]],6)
def pgab(w,a0,a1,ze,zt,z0,c='yb',cr=1.,den=.62): # a gable with corbels that follow the slope
    m=(a0+a1)/2;Q(w,c,[(a0,z0),(a1,z0),(a1,ze-.3),(m,zt-.3),(a0,ze-.3)],.0,44);n=max(2,round((a1-a0)/den))
    for i in range(n+1):x=a0+(a1-a0)*i/n;z=ze+(zt-ze)*(1-abs(x-m)/(m-a0));w.bx(c,x-.12,x+.12,0,.25,z-1.05,z-.55)
    for x0 in(a0-.1,a1+.1):
        for k,h0,h1,o in((c,-.66,-.28,.28),('stone',-.3,-.1,.42),('rf',-.12,.04,.5)):
            p=[w.at(x0,o,ze+h0),w.at(m,o,zt+h0),w.at(m,o,zt+h1),w.at(x0,o,ze+h1)];b0=w.at(0,0);b1=w.at(0,-(o+.35));T.prism(k,p if (x0<m)==(w.f in'SE') else p[::-1],[b1[0]-b0[0],b1[1]-b0[1],0])
    if cr:crest(w,m,zt,cr)
def hood(w,k,R,zc,c='yb2'):arc(w,k,zc,R+.06,R+.24,.08,c,8)
def win(w,k,wd,b,t,ar=True,lit=None,fr='frame',nx=1):glass(w,k,wd,b,t,ar,lit=lit,fr=fr,nx=nx,bar=.64)
def lancet(w,k,wd,b,t,lit=None,hoodc='yb2',d=.012,h=True): # six-sided narrow window
    R=wd/2;P=[(k-R,b+R),(k,b),(k+R,b+R),(k+R,t-R),(k,t),(k-R,t-R)];lit=LIT() if lit is None else lit
    G_=[(k+(x-k)*1.28,z+(.09 if z>(b+t)/2 else -.09)) for x,z in P];Q(w,'frame',G_,d);Q(w,'warm' if lit else 'glass',P,d+.012,40 if lit else 24);Q(w,'frame',[(k-.03,b),(k+.03,b),(k+.03,t),(k-.03,t)],d+.02)
    if h:
        for s in(-1,1):Q(w,hoodc,[(k+s*(R+.32),t-R-.1),(k,t+.36),(k,t+.16),(k+s*(R+.14),t-R-.1)][::1 if s<0 else -1],.07)
def diam(w,k,z,s=.22,c='blk',d=.015):Q(w,c,[(k-s,z),(k,z-s),(k+s,z),(k,z+s)],d)
def cross(w,k,wd,z0,z1): # the pale panel with a star of brick
    w.fl('pale',k-wd/2,k+wd/2,.02,z0,z1);m=(z0+z1)/2;h=(z1-z0)*.36
    for s in(-1,1):
        for q in(-1,1):Q(w,'stone',[(k+s*.05-.05,m+q*h),(k+s*wd*.42-.05,m),(k+s*wd*.42+.05,m),(k+s*.05+.05,m+q*h)][::(1 if s*q<0 else -1)],.032)
def big(w,k,wd,b,t,lit=0): # two lights and a rose in one arch
    win(w,k,wd,b,t,True,lit,'stone',0);R=wd/2;zc=t-R;x,y,_=w.at(k,-.14);T.tube('stone',[x,y,b],[x,y,zc-.05],.1,.09,8);T.box('stone',x-.17,x+.17,y-.17,y+.17,zc-.2,zc)
    arc(w,k,zc+R*.42,R*.22,R*.44,-.2,'stone',10,0,360)
    for s in(-1,1):arc(w,k+s*R*.5,zc-.12,R*.36,R*.52,-.2,'stone',6)
    hood(w,k,R,zc);arc(w,k,zc,R+.3,R+.46,.06,'pale',8);w.bx('stone',k-R-.12,k+R+.12,-.3,.14,b-.16,b)
    for s in(-1,1):w.bx('stone',k+s*(R+.02)-.07,k+s*(R+.02)+.07,-.3,.03,b,zc)
def base(w,a0,a1,foot,joint=True,top=14.0):
    w.bx('plin',a0,a1,-.6,.14,foot,top)
    if joint:
        z=top-.62
        while z>foot+.2:w.fl('plin2',a0,a1,.146,z,z+.03);z-=.62
    w.bx('stone',a0-.02,a1+.02,-.5,.24,top,top+.2);w.bx('pale',a0,a1,-.5,.06,top+.2,top+1.0,44);w.bx('stone',a0,a1,-.5,.12,top+1.0,top+1.15)
def fill(w,a0,a1,z0,z1,c='yb'):w.bx(c,a0,a1,-.6,0,z0,z1,44)
def mids(w,a0,a1): # the band between the storeys
    fill(w,a0,a1,20.3,22.2);teeth(w,a0,a1,21.6);w.bx('stone',a0,a1,-.3,.15,21.68,21.84);w.bx('pale',a0,a1,-.3,.07,21.84,22.02);w.bx('stone',a0,a1,-.3,.18,22.02,22.2)
def bays(w,a0,a1,cs,foot,plw='win',off=.77,wd=1.15,top=27.5,single=False):
    ks=[c+s*off for c in cs for s in(-1,1)] if not single else cs;W2=wd-.05
    base(w,a0,a1,foot)
    pierce(w,'yb',a0,a1,15.15,17.05,[(k,W2,15.32,16.95,False) for k in ks]);fill(w,a0,a1,17.05,18.05)
    pierce(w,'yb',a0,a1,18.05,20.3,[(k,W2,18.12,20.05,True) for k in ks]);mids(w,a0,a1)
    pierce(w,'yb',a0,a1,22.2,25.2,[(k,wd,22.28,25.0,True) for k in ks]);fill(w,a0,a1,25.2,26.9);corb(w,a0,a1,top)
    for i,k in enumerate(ks):
        win(w,k,W2,15.32,16.95,False);w.bx('stone',k-W2/2-.05,k+W2/2+.05,-.3,.07,15.2,15.32);w.bx('yb2',k-W2/2-.06,k+W2/2+.06,-.1,.05,16.95,17.13)
        cross(w,k,W2,17.2,17.98);win(w,k,W2,18.12,20.05);hood(w,k,W2/2,20.05-W2/2);win(w,k,wd,22.28,25.0);hood(w,k,wd/2,25.0-wd/2);diam(w,k,25.0-wd/2-.35,.15,'frame',-.2)
        if plw=='win':w.fl('blk',k-.42,k+.42,.15,12.0,13.55);w.fl('glass',k-.33,k+.33,.156,12.08,13.45,24)
        elif plw=='blind':w.fl('plin2',k-.7,k+.7,.15,foot+.55,13.5)
    if not single:
        for x in[(p+q)/2 for p,q in zip(cs,cs[1:])]+[a0+.18,a1-.18]:
            r=.24 if a0+.3<x<a1-.3 else .16
            w.bx('yb',x-r,x+r,-.1,.1,15.15,21.25,44);w.bx('yb',x-r,x+r,-.1,.1,22.2,26.6,44);w.bx('stone',x-r-.06,x+r+.06,0,.3,26.0,26.5)
            if r>.2:bud(w,x,27.6,.32)
def tower(w,a0,a1,foot,top,big_=False,gx=.8,q=(1,1)): # a corner or stair tower, plain brick between corner stones
    base(w,a0,a1,foot);fill(w,a0,a1,15.15,top-.9);
    if q[0]:quoin(w,a0,14.2,top-1.0,1)
    if q[1]:quoin(w,a1,14.2,top-1.0,-1)
    m=(a0+a1)/2
    if big_:
        lancet(w,m,.56,22.3,25.2);lancet(w,m,.56,17.0,19.5);diam(w,m,16.55)
        for i in(-1,0,1):lit=LIT(.3);w.fl('frame',m+i*.62-.24,m+i*.62+.24,.01,27.35,28.65);w.fl('warm' if lit else 'glass',m+i*.62-.18,m+i*.62+.18,.02,27.42,28.6,40 if lit else 24);x,y,_=w.at(m+i*.62+.31,.08);T.tube('stone',[x,y,27.35],[x,y,28.6],.06,.06,6)
        for s in(-.35,.35):w.fl('blk',m+s-.2,m+s+.2,.07,14.3,14.95)
    pgab(w,a0,a1,top,top+gx,top-1.1,cr=.75)
    for a in(a0,a1):bud(w,a,top+.05,.4)
S_,E_,W_=lambda b:Wall(T,'S',b),lambda b:Wall(T,'E',b),lambda b:Wall(T,'W',b)
# ============ the two front wings and the long sides
mir=lambda a:62.4-a
for side in(0,1):
    k=(lambda a:a) if not side else mir;w=S_(0);a0,a1=sorted((k(.5),k(11.5)));m=k(6.0);foot=8.0
    w.bx('plin',a0,a1,-.6,.16,foot,14.0)
    for z in(9.05,9.67,10.3,10.92,11.55,12.17,12.8,13.42):w.fl('plin2',a0,a1,.166,z,z+.03)
    w.bx('stone',a0-.2,a1+.2,-.5,.28,14.0,14.2);fill(w,a0,a1,14.2,22.2)
    for x0,x1,z in((a0,m-3.2,14.95),(m-3.2,m-1.9,15.3),(m-1.9,m+1.9,15.75),(m+1.9,m+3.2,15.3),(m+3.2,a1,14.95)):w.bx('stone',x0,x1,-.2,.1,z,z+.2)
    ws=[(m+x,1.12,22.32,24.95,True) for x in(-1.55,0,1.55)];pierce(w,'yb',a0,a1,22.2,25.2,ws);fill(w,a0,a1,25.2,26.4)
    for x in(-1.55,0,1.55):win(w,m+x,1.12,22.32,24.95,True,0,'blk');hood(w,m+x,.56,24.39);diam(w,m+x,24.0,.15,'blk',-.2)
    w.bx('stone',m-2.45,m+2.45,-.2,.2,22.05,22.3);w.bx('pale',m-2.4,m+2.4,-.1,.05,21.55,22.05);teeth(w,m-2.4,m+2.4,21.5,.42,'yb2')
    for x in(-1.42,0,1.42):lancet(w,m+x,.56,17.3,19.55,0,'stone');diam(w,m+x,16.75)
    pgab(w,a0,a1,27.55,28.7,26.3,cr=1.05)
    quoin(w,a0,14.2,26.6,1);quoin(w,a1,14.2,26.6,-1);bud(w,a0,27.6,.45);bud(w,a1,27.6,.45)
    for x in(a0+1.6,a1-1.6):w.fl('blk',x-.18,x+.18,.02,26.35,26.7)
    # portal
    gz=T.g(m,-.8);w.bx('plin',m-2.0,m+2.0,0,.5,foot,13.55);w.bx('plin2',m-2.1,m+2.1,0,.6,13.45,13.7);Q(w,'plin',[(m-2.05,13.7),(m+2.05,13.7),(m+.7,15.05),(m-.7,15.05)],.5);Q(w,'plin2',[(m-1.25,gz),(m+1.25,gz),(m+1.25,12.9),(m+.7,13.5),(m-.7,13.5),(m-1.25,12.9)],.515)
    Q(w,'door',[(m-.98,gz+.2),(m+.98,gz+.2),(m+.98,12.6),(m+.5,13.15),(m-.5,13.15),(m-.98,12.6)],.53);w.fl('blk',m-.015,m+.015,.54,gz+.2,13.1);w.bx('plin2',m-1.7,m+1.7,.4,1.1,gz-.5,gz+.18)
    for s in(-1,1):p=[w.at(m+s*2.1,.6,13.65),w.at(m+s*.7,.6,15.0),w.at(m+s*.7,.6,15.3),w.at(m+s*2.1,.6,13.95)];T.prism('stone',p if s<0 else p[::-1],[0,.6,0])
    crest(w,m,15.2,.45)
    for x in(-3.4,3.4):lit=x*(1 if not side else -1)<0;w.fl('stone2',m+x-.45,m+x+.45,.17,12.55,13.55);w.fl('warm' if lit else 'glass',m+x-.36,m+x+.36,.176,12.65,13.45,40 if lit else 24)
    # the outer long side: corner tower, four bays, tower, gable, tower, four bays, corner tower
    w=(W_ if not side else E_)(k(.9));wt=(W_ if not side else E_)(k(.35));o=(W_ if not side else E_)(k(.0));ft=9.0 if side else 9.7
    tower(wt,.0,5.0,ft-1,27.55);bays(w,5.0,24.4,[7.42,12.27,17.12,21.97],ft-1,'win')
    bays(w,41.1,60.9,[43.6,48.55,53.45,58.4],ft,'blind' if not side else None);tower(wt,60.9,64.8,ft+1,27.6)
    for a,b in((24.4,28.3),(37.0,41.1)):tower(o,a,b,ft,29.35,True)
    mm=32.65;a,b=28.3,37.0;ks=[mm+x for x in(-2.95,0,2.95)]
    pierce(w,'yb',a,b,22.2,26.7,[(c,1.95,22.3,26.35,True) for c in ks]);mids(w,a,b)
    for c in ks:big(w,c,1.95,22.3,26.35,0)
    six=[mm+x for x in(-3.45,-2.07,-.69,.69,2.07,3.45)] if side else [mm+x for x in(-3.5,-2.4,-.55,.55,2.4,3.5)]
    if side:
        base(w,a,b,ft);pierce(w,'yb',a,b,15.15,17.05,[(c,1.0,15.3,16.9,False) for c in six]);fill(w,a,b,17.05,18.05);pierce(w,'yb',a,b,18.05,20.3,[(c,1.0,18.1,20.0,True) for c in six])
        for c in six:win(w,c,1.0,15.3,16.9,False);cross(w,c,1.0,17.15,17.98);win(w,c,1.0,18.1,20.0);hood(w,c,.5,19.5)
        w.bx('plin2',mm-2.1,mm+2.1,0,.3,ft,13.2);Q(w,'door',[(mm-1.35,ft)]+[(mm+1.35,ft)]+[(mm+1.35*math.cos(t*math.pi/8),12.6+.95*math.sin(t*math.pi/8)) for t in range(9)],.32);arc(w,mm,12.4,1.4,1.95,.34,'stone',8)
        for x in(-3.6,-2.7,2.7,3.6):w.fl('blk',mm+x-.2,mm+x+.2,.15,12.6,13.4)
    else:
        w.bx('plin',a,b,-1.4,-.7,ft,17);pr=[(mm+x,1.95,ft,15.95,True) for x in(-3.05,0,3.05)];pierce(w,'plin',a,b,ft,16.9,pr,23,.16,.9);w.bx('stone',a,b,-.5,.26,16.9,17.1)
        fill(w,a,b,17.1,17.7);pierce(w,'yb',a,b,17.7,20.3,[(c,.86,17.8,19.5,True) for c in six])
        for c in six:win(w,c,.86,17.8,19.5);hood(w,c,.43,19.07)
        for c,*_ in pr:
            Q(w,'door',[(c-.98,ft),(c+.98,ft),(c+.98,14.85),(c-.98,14.85)],-.5);Q(w,'warm',[(c+.98*math.cos(t*math.pi/8),14.95+.98*math.sin(t*math.pi/8)) for t in range(9)],-.5,40);w.bx('door',c-.98,c+.98,-.6,-.35,14.8,14.98);arc(w,c,14.97,.98,1.5,.24,'stone',8)
            for t in(45,90,135):Q(w,'door',[(c-.02,14.97),(c+.02,14.97),(c+.95*math.cos(math.radians(t))+.02,14.97+.95*math.sin(math.radians(t))),(c+.95*math.cos(math.radians(t))-.02,14.97+.95*math.sin(math.radians(t)))],-.49)
            for s in(-.49,.49):w.fl('stone2',c+s-.35,c+s+.35,-.49,12,14.4)
        for x in(-1.52,1.52):
            X=w.at(mm+x,.35);T.tube('plin',[X[0],X[1],ft],[X[0],X[1],14.2],.24,.2,10);T.box('stone',X[0]-.3,X[0]+.3,X[1]-.3,X[1]+.3,14.2,14.5)
        w.bx('iron',mm-1.35,mm+1.35,0,.95,17.12,17.24);w.bx('iron',mm-1.35,mm+1.35,.9,.95,18.0,18.07)
        for i in range(15):x=mm-1.3+i*2.6/14;w.bx('iron',x-.02,x+.02,.9,.94,17.24,18.0)
        for s in(-1.33,1.33):w.bx('iron',mm+s-.03,mm+s+.03,0,.94,17.24,18.04)
    fill(w,a,b,26.7,27.6);tri=[(mm+x,.72,27.6,28.95,True) for x in(-1.0,0,1.0)];pierce(w,'yb',a,b,27.6,29.0,tri)
    for c,*_ in tri:win(w,c,.72,27.6,28.95,True,0,'blk',0)
    z=29.35;t=31.3;Q(w,'yb',[(a,29.0),(b,29.0),(b,z-.3),(mm,t-.3),(a,z-.3)],0,44);pgab(w,a,b,z,t,29.0,cr=1.3)
    # rain pipes
    for a in(5.15,24.2,41.3,60.7):X=w.at(a,.16);T.tube('frame',[X[0],X[1],ft],[X[0],X[1],26.6],.07,.07,6)
    # the inner side towards the court of honour
    w=(E_ if not side else W_)(k(11.2));wt=(E_ if not side else W_)(k(11.55));base(wt,0,4.6,11);fill(wt,0,4.6,15.15,26.5);corb(wt,0,4.6,27.5);quoin(wt,4.6,14.2,26.5,-1);quoin(wt,0,14.2,26.5,1);wt.fl('blk',1.9,2.9,.02,15.4,17.3);wt.fl('glass',1.98,2.82,.03,15.48,17.2,24)
    bays(w,4.6,18.8,[7.1,11.75,16.4],11,None)
    # the wall between the wing and the rotunda
    w=S_(18.8);a0,a1=sorted((k(11.2),k(17.6)));bays(w,a0,a1,[k(x) for x in(12.05,13.65,15.25,16.8)],11.8,None,wd=1.1,single=True)
    # link to the office block
    w=(W_ if not side else E_)(k(1.9));w.bx('plin2',64.8,66.9,-.6,0,ft+1,26.0);w.bx('mb',64.8,66.9,-.6,.04,26.0,27.8,44);w.bx('rf',64.8,66.9,-.6,.2,27.8,27.95)
    # the courtyards behind, only seen from the air
    for f,b,a0,a1 in((('E' if not side else 'W'),k(11.2),46.5,61.0),('N',46.5,*sorted((k(11.2),k(20.9))))):
        w=Wall(T,f,b);w.bx('yb2',a0,a1,-.5,0,12.5,28.6,44)
        for i in range(int((a1-a0)/2.6)):
            for z in(15.2,18.6,22.6):x=a0+1.6+i*2.6;w.fl('glass',x-.5,x+.5,.02,z,z+1.9,24)
    # roofs
    A,B=k(.35),k(11.7);R=k(6.0);q=[[A,-.4,27.55],[R,-.4,28.75],[R,25,28.75],[A,25,27.55]];q2=[[R,-.4,28.75],[B,-.4,27.55],[B,25,27.55],[R,25,28.75]]
    for p in(q,q2):T.poly('rf',p[::-1] if (p[0][0]<p[1][0]) == False else p,21)
    q=[[A,40.5,27.55],[R,40.5,28.9],[R,66.9,28.9],[A,66.9,27.55]];q2=[[R,40.5,28.9],[B,40.5,28.7],[B,66.9,28.7],[R,66.9,28.9]]
    for p in(q,q2):T.poly('rf',p[::-1] if (p[0][0]<p[1][0]) == False else p,21)
    a0,a1=sorted((k(11.2),k(20)));T.poly('rf',[[a0,18.5,27.5],[a1,18.5,27.5],[a1,24.6,29.2],[a0,24.6,29.2]],21)
    T.box('yb2',*sorted((k(15.6),k(16.8))),21.2,22.1,27.8,30.3);T.box('stone2',*sorted((k(15.5),k(16.9))),21.1,22.2,30.3,30.5)
# the cross building
T.box('yb',.4,62.0,24.4,24.8,27.4,29.35,44);T.box('yb',.4,62.0,40.7,41.1,27.4,29.35,44)
for v,s in((24.1,1),(41.4,-1)):
    p=[[-.1,v,29.3],[62.5,v,29.3],[62.5,32.65,31.35],[-.1,32.65,31.35]];T.poly('rf',p if s>0 else p[::-1],21)
T.box('rf',11,51.4,40.9,46.6,28.3,28.8,22)
# ============ the rotunda
CX,CV,RR=31.2,19.0,13.75;HW=RR*math.sin(math.radians(10));AP=RR*math.cos(math.radians(10));vx=lambda r,a:(CX+r*math.sin(math.radians(a)),CV-r*math.cos(math.radians(a)))
def upper(T):
    w=Wall(T,'S',0);X=HW
    w.bx('yb',-X,X,-.6,0,27.0,27.95,44)
    trio=[(x,.86,28.12,30.02,True) for x in(-1.38,0,1.38)];pierce(w,'yb',-X,X,27.95,30.3,trio)
    for c,*_ in trio:win(w,c,.86,28.12,30.02,True,0,'stone',0);hood(w,c,.43,29.59)
    for x in(-.69,.69):P=w.at(x,.06);T.tube('stone',[P[0],P[1],28.1],[P[0],P[1],29.5],.08,.08,6)
    w.bx('stone',-X,X,-.3,.13,27.75,27.95);corb(w,-X-.05,X+.05,31.0,.6);P=w.at(X,0);T.lathe('stone',P[0],P[1],[[.0,26.7],[.2,27.1],[.26,27.9],[.2,28.2],[.2,29.9],[.32,30.3]],6);T.lathe('stone2',P[0],P[1],[[.42,30.9],[.45,31.2],[0,31.7]],6)
    p=lambda q,a:(q*math.sin(math.radians(a)),AP-q*math.cos(math.radians(a)));T.poly('rf',[[*p(RR+.55,-10),31.0],[*p(RR+.55,10),31.0],[0,AP,34.6]],21)
group([(*vx(AP,20*i),20*i) for i in range(18)],upper)
def plain(T):w=Wall(T,'S',0);fill(w,-HW,HW,12,27)
group([(*vx(AP,A),A) for A in(-100,100)],plain)
def facet(A):
  def low(T):
    w=Wall(T,'S',0);X=HW
    w.bx('stone',-X,X,-.5,.12,12.0,12.75);pierce(w,'yb',-X,X,12.75,19.3,[(0,2.3,12.75,18.85,True)]);fill(w,-X,X,19.3,22.2)
    # doors
    if A==0:Q(w,'oak',[(-1.15,12.75),(1.15,12.75),(1.15,17.2),(-1.15,17.2)],-.35);[w.fl('frame',s*.55-.4,s*.55+.4,-.34,z,z+1.5) for s in(-1,1) for z in(13.1,15.1)];[w.fl('oak',s*.55-.33,s*.55+.33,-.33,z+.07,z+1.43) for s in(-1,1) for z in(13.1,15.1)]
    else:
        Q(w,'blk',[(-1.15,12.75),(1.15,12.75),(1.15,17.2),(-1.15,17.2)],-.35)
        for s in(-.75,-.25,.25,.75):[w.fl('warm',s-.12,s+.12,-.34,z,z+.75,40) for z in(13.9,15.4)]
    w.bx('stone',-1.15,1.15,-.5,-.25,17.15,17.4);zc=17.7;Q(w,'warm',[(-1.15,17.4),(1.15,17.4)]+[(1.15*math.cos(t*math.pi/8),zc+1.15*math.sin(t*math.pi/8)) for t in range(9)],-.35,40)
    for t in range(1,6):h_=math.radians(30*t);Q(w,'blk',[(-.025,17.45),(.025,17.45),(1.1*math.cos(h_)+.025,zc+1.1*math.sin(h_)),(1.1*math.cos(h_)-.025,zc+1.1*math.sin(h_))],-.34)
    arc(w,0,zc,1.15,1.38,.1,'stone',10);arc(w,0,zc,1.45,1.7,.07,'yb2',10);arc(w,0,zc,1.78,1.95,.05,'pale',10)
    arc(w,0,20.12,0,.36,.03,'glass',10,0,360,24);arc(w,0,20.12,.36,.55,.08,'stone',10,0,360)
    teeth(w,-X,X,21.05,.45);w.bx('stone',-X,X,-.3,.26,21.05,21.25);w.bx('pale',-X,X,-.3,.16,21.25,21.85);w.bx('stone',-X,X,-.3,.26,21.85,22.02)
    for s in(-1,1):w.bx('stone',s*(X-.2)-.2,s*(X-.2)+.2,-.1,.34,20.95,22.2)
    pierce(w,'yb',-X,X,22.2,27.0,[(0,1.95,22.3,26.4,True)]);big(w,0,1.95,22.3,26.4,0)
  return low
group([(*vx(AP,0),0)],facet(0))
group([(*vx(AP,A),A) for A in(-80,-60,-40,-20,20,40,60,80)],facet(1))
T.tube('orn',[CX,CV,34.4],[CX,CV,39.8],.07,.04,6)
def flag(u,v,z,L=3.2,H=2.1): # the state flag with its three tails
    X=lambda a:u-a*L;Z=lambda b:z+b*H
    for s in(-1,1):
        P=lambda c,q,d:T.poly(c,[[X(a),v+s*d,Z(b)] for a,b in(q if s>0 else q[::-1])],23)
        for y0,y1,t in((0,.375,0),(.625,1,1)):P('flr',[(0,y0),(.73,y0),(1,.0),(.73,y1)] if not t else [(0,y0),(.73,y0),(1,1),(.73,y1)],.01);
        P('flw',[(0,.31),(1.0,.31),(1.0,.69),(0,.69)],.012);P('flw',[(.22,0),(.44,0),(.44,1),(.22,1)],.013);P('flb',[(0,.4),(1.0,.4),(1.0,.6),(0,.6)],.016);P('flb',[(.275,0),(.385,0),(.385,1),(.275,1)],.017)
flag(CX,CV,37.5)
# ============ the second hall, in the courtyard
hp=lambda q,a:(31.3+q*math.sin(math.radians(a)),46.5-q*math.cos(math.radians(a)));HA=10.5*math.cos(math.radians(10));HX=10.5*math.sin(math.radians(10))
def hall(T):
    w=Wall(T,'S',0);w.bx('yb',-HX,HX,-.5,0,27.6,29.4,44);corb(w,-HX,HX,29.8,.6);p=lambda q,a:(q*math.sin(math.radians(a)),HA-q*math.cos(math.radians(a)));T.poly('rf',[[*p(10.9,-10),29.8],[*p(10.9,10),29.8],[0,HA,33.0]],21)
def hall2(T):
    w=Wall(T,'S',0);w.bx('yb2',-HX,HX,-.5,0,12.5,27.6,44)
    for z in(14.5,22.3):w.fl('glass',-.7,.7,.02,z,z+3.2,24)
group([(*hp(HA,20*i),20*i) for i in range(18)],hall);group([(*hp(HA,20*i),20*i) for i in range(5,14)],hall2)
T.box('yb2',29.4,33.2,56.3,61,12.5,21,44)
# ============ the office block behind (1950s): fins of concrete in front of windows
U0,U1,VF,VB=1.6,60.9,66.85,77.0
T.box('mb',U0,U1,VF,VB-.75,12.5,29.55,44);T.box('mb',11.2,51.2,61.0,VF,12.5,29.4,44)
N=Wall(T,'N',VB);
for z0,z1 in((28.75,29.7),):N.bx('mb',U0,U1,-.8,0,z0,z1,44)
N.bx('rf2',U0-.05,U1+.05,-.8,.12,29.7,29.8);N.bx('conc',U0,U1,-.75,.02,12.8,13.95)
nb=39;a0,a1=U0+.55,U1-.55;p=(a1-a0)/nb;fz=[(14.95,17.55),(18.65,21.25),(22.35,24.95),(26.05,28.6)]
for s in(U0,a1):N.bx('mb',s,s+.55,-.8,0,12.5,28.75,44)
en=(18.0,27.0) # the entrance, by bay
C0=a0+round((28.0-a0)/p)*p;ein=lambda x:abs(x-C0)<3*p
for j,(b,t) in enumerate(fz):
    N.bx('conc',a0,a1,-.75,-.02,t+.02,t+.2);N.fl('span',a0,a1,-.62,b-(1.0 if j else 1.0)+.05,b);N.bx('door',a0,a1,-.66,-.56,b,b+.12);N.fl('door',a0,a1,-.6,b+.55,b+.61)
    for i in range(nb):
        x0,x1=a0+i*p,a0+(i+1)*p
        if j==0 and ein((x0+x1)/2):continue
        lit=random.random()<(.28 if j==0 else .07);N.fl('warm' if lit else 'glass',x0+.12,x1-.12,-.63,b,t,40 if lit else 24)
for i in range(nb+1):
    x=a0+i*p;b=17.75 if ein(x) and abs(x-C0)<2.9*p else 13.8;N.bx('conc',x-.075,x+.075,-.72,.0,b,28.75)
N.bx('conc',C0-3*p-.1,C0+3*p+.1,-.5,1.9,17.35,17.65);N.bx('rf2',C0-3*p-.15,C0+3*p+.15,-.5,1.95,17.65,17.75);N.fl('span',C0-3*p,C0+3*p,-.6,13.9,17.35);[N.fl('warm',C0+x-.55,C0+x+.55,-.58,14.2,16.9,40) for x in(-2.4,-.8,.8,2.4)];N.bx('stone',C0-3*p,C0+3*p,-.5,2.2,13.0,14.05,30);N.bx('stone2',C0-3*p,C0+3*p,2.2,2.6,13.0,13.88,30)
for f,b in(('W',U0),('E',U1)):
    w=Wall(T,f,b);w.bx('mb',VF,VB,-.8,0,12.5,29.7,44);w.bx('rf2',VF,VB,-.8,.1,29.7,29.8);w.bx('mb',VF,VB,-.1,.09,28.5,29.7,44);w.bx('mb',VF,VF+.35,-.1,.09,12.5,28.5,44);w.bx('mb',VB-.6,VB,-.1,.09,12.5,28.5,44);w.bx('plin',VF,VB,-.1,.12,12.5,13.9)
    for i in range(3):
        for j in range(6):
            x,z=VF+1.05+i*.86,16.7+j*2.02;R=.33;Q(w,'conc',[(x-R-.09,z-.62),(x,z-1.04),(x+R+.09,z-.62),(x+R+.09,z+.62),(x,z+1.04),(x-R-.09,z+.62)],.03);lit=random.random()<.35;Q(w,'warm' if lit else 'blind2',[(x-R,z-.56),(x,z-.9),(x+R,z-.56),(x+R,z+.56),(x,z+.9),(x-R,z+.56)],.045,40 if lit else 23)
    x=VF+1.6;Q(w,'conc',[(x-1.25,12.8),(x+1.25,12.8),(x+1.25,15.2),(x,15.6),(x-1.25,15.2)],.13);Q(w,'oak',[(x-1.05,12.8),(x+1.05,12.8),(x+1.05,15.05),(x,15.38),(x-1.05,15.05)],.14)
# its roof: low slopes with glass towards the street
z0=29.7
for p_ in([[U0,VB,z0],[U0+9,71.3,33.4],[U1-9,71.3,33.4],[U1,VB,z0]],[[U0+9,71.3,33.4],[U0+9,66,33.8],[U1-9,66,33.8],[U1-9,71.3,33.4]],[[U0+9,66,33.8],[U0+11,61,29.4],[U1-11,61,29.4],[U1-9,66,33.8]],[[U0,VF,z0],[U0+9,66,33.8],[U0+9,71.3,33.4],[U0,VB,z0]],[[U1,VB,z0],[U1-9,71.3,33.4],[U1-9,66,33.8],[U1,VF,z0]],[[U0,VF,z0],[U0+11,61,29.4],[U0+9,66,33.8]],[[U1,VF,z0],[U1-9,66,33.8],[U1-11,61,29.4]]):
    x=[np.array(q) for q in p_];nz=np.cross(x[1]-x[0],x[2]-x[0])[2];T.poly('rf2',p_ if nz>0 else p_[::-1],21)
for i in range(13):x=14+i*2.9;T.poly('span',[[x+1.3,75.6,30.68],[x,75.6,30.68],[x,73.6,32.0],[x+1.3,73.6,32.0]],24)
T.box('span',53.2,56.4,63.6,66.8,28,32.8);T.poly('rf2',[[53,63.4,32.8],[56.6,63.4,32.8],[56.6,67,33.0],[53,67,33.0]],21)
# ============ the terrace, the ramps and the lions
def along(P,step):
    P=[np.array(p,float) for p in P];L=[0];[L.append(L[-1]+np.hypot(*(b-a))) for a,b in zip(P,P[1:])];n=max(1,round(L[-1]/step));return[tuple(np.interp(L[-1]*i/n,L,[p[k] for p in P]) for k in(0,1)) for i in range(n+1)]
ho=lambda u,v:float(zroad(u));hi=lambda u,v:12.3
def baluster(T):T.lathe('stone',0,0,[[.09,.26],[.12,.5],[.07,.85],[.1,1.02]],5)
BAL=[]
def parapet(P,top,foot,wall='plin'):
    S=along(P,1.5)
    for a,b in zip(S,S[1:]):
        L=math.dist(a,b);w=FW(T,a,math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])));za,zb=top(*a),top(*b)
        def slab(c,d0,d1,h0,h1,m=23):
            q=lambda x,d,z:w.at(x,d,z)
            for d,k in((d1,1),(d0,-1)):p=[q(0,d,za+h0),q(L,d,zb+h0),q(L,d,zb+h1),q(0,d,za+h1)];T.poly(c,p if k>0 else p[::-1],m)
            T.poly(c,[q(0,d1,za+h1),q(L,d1,zb+h1),q(L,d0,zb+h1),q(0,d0,za+h1)],m)
        for k,e in((1,.24),(-1,-.24)):p=[w.at(0,e,foot-.4),w.at(L,e,foot-.4),w.at(L,e,zb+.12),w.at(0,e,za+.12)];T.poly(wall,p if k>0 else p[::-1],30)
        slab('stone',-.32,.32,.1,.26);slab('stone',-.24,.24,1.02,1.2);n=max(1,round(L/.45))
        for i in range(n):x=w.at(L*(i+.5)/n,0);BAL.append((x[0],x[1],za+(zb-za)*(i+.5)/n))
        T.solid([w.at(0,.35)[:2],w.at(L,.35)[:2],w.at(L,-.35)[:2],w.at(0,-.35)[:2]])
def kerb(P,top,wd): # the raised pavement inside the parapet
    S=along(P,1.5);N_=[]
    for i,p in enumerate(S):a,b=S[max(0,i-1)],S[min(len(S)-1,i+1)];l=math.dist(a,b);N_.append((-(b[1]-a[1])/l,(b[0]-a[0])/l))
    for i in range(len(S)-1):
        (a,b),(na,nb)=S[i:i+2],N_[i:i+2];wa,wb=[wd*min(1,(j+.0)/3,(len(S)-1-j)/3) for j in(i,i+1)];A,B=(a[0]+na[0]*wa,a[1]+na[1]*wa),(b[0]+nb[0]*wb,b[1]+nb[1]*wb);za,zb=top(*a)+.17,top(*b)+.17
        T.poly('walk',[[*a,za],[*b,zb],[*B,zb],[*A,za]],30);T.poly('walk',[[*B,zb-.5],[*A,za-.5],[*A,za],[*B,zb]]);T.solid([a,b,B,A])
parapet(OUT,ho,8.6);kerb(OUT,ho,2.3)
gl,gr=INN[:4],INN[4:]
parapet(gl,hi,9.8,'plin2');parapet(gr,hi,9.4,'plin2');kerb(gl,hi,2.2);kerb(gr,hi,2.2)
def pier(u,v,z0,z1,bowl=True,s=.46):
    T.box('plin',u-s,u+s,v-s,v+s,z0,z1,30);T.box('stone',u-s-.12,u+s+.12,v-s-.12,v+s+.12,z0,z0+.5);T.box('stone',u-s-.12,u+s+.12,v-s-.12,v+s+.12,z1,z1+.18)
    if bowl:T.lathe('blk',u,v,[[.2,z1+.18],[.25,z1+.35],[.68,z1+.62],[.72,z1+.78],[.45,z1+.88],[0,z1+.98]],12)
for u,v in((24.5,-11.85),(26.6,-11.7),(35.8,-11.7),(37.9,-11.85)):pier(u,v,8.6,13.35)
for u in(25.4,37.6): # gate posts with five lanterns
    pier(u,-4.6,11,13.4,False,.5);T.lathe('stone2',u,-4.6,[[.42,13.55],[.42,13.9],[.27,14.1],[.22,16.2],[.36,16.4],[.36,16.55],[.1,16.7],[.08,17.5]],10)
    for a in range(4):x,y=u+.6*math.cos(a*math.pi/2+.78),-4.6+.6*math.sin(a*math.pi/2+.78);T.tube('iron',[u,-4.6,16.75],[x,y,16.95],.05,.04,5);T.lathe('lamp2',x,y,[[.1,16.98],[.2,17.4],[.12,17.5]],6,40);T.lathe('iron',x,y,[[.2,17.5],[0,17.75]],6)
    T.lathe('lamp2',u,-4.6,[[.12,17.55],[.24,18.05],[.14,18.15]],6,40);T.lathe('iron',u,-4.6,[[.24,18.15],[0,18.45]],6);T.solid([[u-.6,-5.2],[u+.6,-5.2],[u+.6,-4],[u-.6,-4]])
for i in range(47):
  x=26.05+i*.24
  if abs(x-31.4)>1.7:T.box('iron',x-.02,x+.02,-4.62,-4.58,11.8,13.3)
for z in(12.1,13.15):
  for x0,x1 in((25.9,29.7),(33.1,37.1)):T.box('iron',x0,x1,-4.63,-4.57,z,z+.06)
for x,k in((29.7,-1),(33.1,1)): # the gate stands open
  T.box('iron',x-.06,x+.06,-4.66,-4.54,11.7,13.5)
  for i in range(1,8):T.box('iron',x+k*.03*i-.02,x+k*.03*i+.02,-4.5+i*.2,-4.46+i*.2,12.0,13.3)
  for z in(12.1,13.15):p=[[x,-4.5,z],[x+k*.22,-2.9,z],[x+k*.22,-2.9,z+.06],[x,-4.5,z+.06]];T.poly('iron',p);T.poly('iron',p[::-1])
for x0,x1 in((25.9,29.75),(33.05,37.1)):T.solid([[x0,-4.7],[x1,-4.7],[x1,-4.5],[x0,-4.5]])
def lion(u,v,s): # lying, head towards the park
    z=float(zroad(u))-.3;T.box('plin',u-1.0,u+1.0,v-1.7,v+1.7,z-1.6,z+1.5,30);T.box('stone',u-1.15,u+1.15,v-1.85,v+1.85,z-1.6,z+.1);T.box('stone',u-1.12,u+1.12,v-1.82,v+1.82,z+1.5,z+1.72);z+=1.72
    b=lambda x,y,h,R,H,n=9:T.ball('lion',u+x*s,v+y,z+h,R,n,23,H)
    T.tube('lion',[u,v-.6,z+.48],[u,v+1.1,z+.46],.46,.46,12);b(0,1.15,.46,.5,.48,12)
    for h,R,y,c in((.62,.62,-.62,'mane'),(.98,.66,-.78,'mane'),(1.3,.55,-.82,'mane'),(1.58,.36,-.8,'mane')):T.ball(c,u,v+y,z+h,R,11,23,R*.8)
    for i in range(9):t=math.radians(-20+27.5*i);T.ball('mane',u+.56*math.cos(t),v-1.0,z+1.18+.52*math.sin(t),.19,6)
    b(0,-1.12,1.2,.36,.4,12);b(0,-1.42,1.08,.2,.17,9);T.ball('blk',u,v-1.6,z+1.14,.06,6)
    for q in(-1,1):T.tube('lion',[u+q*.34,v-.5,z+.15],[u+q*.36,v-1.65,z+.14],.17,.15,8);b(q*.36,-1.68,.15,.19,.15,8);b(q*.44,1.0,.33,.3,.36,8);b(q*.27,-1.0,1.6,.1,.11,6);T.ball('blk',u+q*.15,v-1.43,z+1.3,.04,5)
    T.tube('lion',[u+.55*s,v+1.4,z+.12],[u+.72*s,v+.2,z+.1],.08,.07,5);T.solid([[u-1.1,v-1.8],[u+1.1,v-1.8],[u+1.1,v+1.8],[u-1.1,v+1.8]])
lion(9.6,-15.6,1);lion(53.0,-15.6,-1)
def man(u,v): # the statue of W. F. K. Christie inside the gate
    z=12.4;T.box('plin2',u-.75,u+.75,v-.75,v+.75,z-.4,z+1.3,30);T.box('stone',u-.85,u+.85,v-.85,v+.85,z+1.3,z+1.42);figure(T,u,v,z+1.4,1,.95);T.solid([[u-.9,v-.9],[u+.9,v-.9],[u+.9,v+.9],[u-.9,v+.9]])
man(47.5,4.2)
# benches and the hedge towards the park
for u in(28.6,31.2,33.8):bench(T,u,-31.6)
hedge(T,22.5,40,-30.3,-28.6,.95)
# paving
Y=INN+[(51.2,1.2),(51.2,19),(11.3,19),(11.3,1.2)]
for a,b in zip(Y,Y[1:]+Y[:1]):T.poly('walk',[[31.2,4,12.32],[*a,12.32],[*b,12.32]],30)
T.ground_('pave',[[8,-19],[54.5,-19]]+[(u,v+1) for u,v in OUT[::-1]],39)
# solid walls: the outline from the map
OL=[p for p in pickle.load(open('/home/claude/build/raw.pkl','rb'))[0] if p[0]=='w29132806'][0][2]
def loc(x,y):x-=T.o[0];y-=T.o[1];return(x*T.c+y*T.s,-x*T.s+y*T.c)
OL=OL if OL.geom_type=='Polygon' else max(OL.geoms,key=lambda g:g.area)
T.solid([loc(*p) for p in list(OL.exterior.coords)[:-1]])
# ---- everything together
T.P.append(['B',BAL])
mid=pickle.load(open('/home/claude/build/mid.pkl','rb'))['out'];F='/home/claude/site3/data/homes.json';H=[h for h in json.load(open(F)) if h.get('n')!='st']
cen=lambda i:[round(float(v),2) for v in np.array(mid[i]['p'].exterior.coords)[:-1].mean(0)]
ids=[135716,135717,135718,135719,135720,135721,135722];print('centres',cen(76442),[cen(i) for i in ids])
for p in [q for q in T.P if q[0]=='B']: # balusters: one shape, many places at their own heights
    T.P.remove(p);by={}
    for u,v,z in BAL:by.setdefault(round(z*12.5)/12.5,[]).append((u,v,0))
    for z,pl in by.items():g=House((0,0),0);g.dz=z;baluster(g);T.P.append(['I',[[r(x) for x in q] for q in pl],g.P])
used=[]
def walk(L,fn):
    for p in L:
        if p[0]=='I':walk(p[2],fn);continue
        j=0 if isinstance(p[0],int) else 1 if p[0] in('C','L') else 2 if p[0]=='G' else None
        if j is not None:fn(p,j)
walk(T.P,lambda p,j:used.append(p[j]));used=sorted(set(used));new={k:i for i,k in enumerate(used)};walk(T.P,lambda p,j:p.__setitem__(j,new[p[j]]))
q=[T.w(u,v) for u,v in((18,-12),(31,-11),(44,-12),(17,-1),(45,-1))]
H.append(dict(n='st',t='6_8',c=cen(76442),o=[round(float(x),3) for x in T.o],a=round(T.a,3),pal=[C[PAL[k]] for k in used],low=8.0,bar=[[round(x,1),round(y,1),9] for x,y in q],parts=T.P,gone=[cen(i) for i in ids]))
s=json.dumps(H,separators=(',',':'));open(F,'w').write(s);print(len(T.P),'parts',len(s)//1000,'kB')
