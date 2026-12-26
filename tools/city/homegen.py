# The recipe for a house: simple parts in the house's own axes. u along the street front from the left corner, v into the plot, z above the sea
import json
C=dict(wall='#ad7269',low='#a4675f',trim='#b0766d',dark='#6e403b',frame='#e4e6e6',glass='#2a3238',slate='#7f8785',green='#66806a',black='#1d1d1f',orn='#a9adb4',brick='#9a7568',chim='#7d6d6a',metal='#7e8589',iron='#17171a',door='#46627d',stone='#6b6763',gdoor='#b9b5ab',lamp='#ffc873',ridge='#6b4f49',plain='#97a09d')
PAL=list(C);P=[];ci=lambda c:PAL.index(c);r=lambda v:round(v,3)
def box(c,u0,u1,v0,v1,z0,z1,m=23):P.append([ci(c),m,r(u0),r(u1),r(v0),r(v1),r(z0),r(z1)])
def poly(c,pts,m=23):P.append([ci(c),m,[[r(a) for a in p] for p in pts]])
def prism(c,pts,off,m=23): # a flat shape with thickness
    q=[[a+b for a,b in zip(p,off)] for p in pts];poly(c,pts,m);poly(c,q[::-1],m)
    for i in range(len(pts)):j=(i+1)%len(pts);poly(c,[pts[j],pts[i],q[i],q[j]],m)
E=59.85;RZ=64.1;RV=6.1;R0,R1=5.9,14.4;U=20.3;WL,WR=5.75,14.6;D=14.4;BK=12.0;AP=61.45;OH=.35;Z0=49.6;sf=(RZ-E)/(RV+OH)
# walls
box('wall',0,U,.14,BK,Z0,E);box('wall',0,WL,0,.2,Z0,E);box('wall',WR,U,0,.2,Z0,E);box('wall',0,7.5,BK-.1,D,Z0,E);box('wall',13.1,U,BK-.1,D,Z0,E)
# a face of the house: a runs along it, d is how far a part stands out
def on(f,c,a0,a1,z0,z1,d,m=23,base=None):
    if f=='S':b=base if base is not None else(0 if a1<=WL+.05 or a0>=WR-.05 else .14);box(c,a0,a1,b-d,b+.02,z0,z1,m)
    elif f=='W':box(c,-d,.02,a0,a1,z0,z1,m)
    elif f=='E':box(c,U-.02,U+d,a0,a1,z0,z1,m)
    elif f=='N':box(c,a0,a1,D-.02 if base is None else base-.02,(D if base is None else base)+d,z0,z1,m)
on_=on
def ring(c,z0,z1,d,m=23):
    on('S',c,-d,WL+d,z0,z1,d,m,0);on('S',c,WL,WR,z0,z1,d,m,.14);on('S',c,WR-d,U+d,z0,z1,d,m,0)
    for f in'WE':on(f,c,-d,D+d,z0,z1,d,m)
ring('low',Z0,52.45,.05)                                  # plinth
ring('trim',52.52,52.62,.12);ring('trim',53.2,53.36,.13)    # bands under the windows
ring('trim',55.95,56.10,.20);ring('trim',56.10,56.18,.12);ring('trim',56.68,56.86,.13)
ring('trim',59.40,59.62,.12);ring('trim',59.62,59.80,.26)   # cornice
for f,a,b in(('S',WL,WR),('W',0,D),('E',0,D)):               # joints between the courses
    for k in range(6):on(f,'dark',a,b,53.75+k*.37,53.775+k*.37,.006)
    for k in range(7):on(f,'dark',a,b,57.12+k*.37,57.145+k*.37,.006)
# corner stones: long courses below, short and long above
for a,b in((0,1.72),(4.28,WL),(WR,16.12),(18.68,U)):
    for k in range(8):on('S','wall',a+.02,b-.02,53.44+k*.31,53.69+k*.31,.07)
for f in'WE':
    for k in range(8):on(f,'wall',.0,1.5,53.44+k*.31,53.69+k*.31,.07)
for k in range(7):
    w=.62 if k%2 else .42;z=56.95+k*.345
    for a,s in((0,1),(WL,-1),(WR,1),(U,-1)):on('S','wall',min(a,a+s*w),max(a,a+s*w),z,z+.28,.05,23,0)
    for f in'WE':on(f,'wall',0,w,z,z+.28,.05)
def win(f,a0,a1,z0,z1,kind='std',c='frame',base=None,o=0):
    on=lambda f,c,a0,a1,z0,z1,d,*r_:on_(f,c,a0,a1,z0,z1,d+o,*r_)
    k=dict(base=base);on(f,'dark',a0-.05,a1+.05,z1-.02,z1+.07,.05,23,base);on(f,c,a0,a1,z0,z1,.03,23,base);on(f,'trim',a0-.07,a1+.07,z0-.09,z0-.01,.09,23,base);w=.07
    G=lambda x0,x1,y0,y1:on(f,'glass',x0,x1,y0,y1,.045,24,base)
    if kind=='slim':G(a0+w,a1-w,z0+w,z1-w);return
    t=z0+(z1-z0)*.66
    if kind=='big':
        x=[a0,a0+(a1-a0)*.29,a0+(a1-a0)*.71,a1]
        for i in range(3):G(x[i]+w*.8,x[i+1]-w*.8,t+w*.6,z1-w);G(x[i]+w*.8,x[i+1]-w*.8,z0+w,t-w*.6)
    elif kind=='door':G(a0+.12,a1-.12,t+.06,z1-w);G(a0+.16,a1-.16,z0+.55,t-.1)
    else:m=(a0+a1)/2;G(a0+w,a1-w,t+w*.6,z1-w);G(a0+w,m-w*.5,z0+w,t-w*.6);G(m+w*.5,a1-w,z0+w,t-w*.6)
for a in(6.5,8.22,11.1,12.88):win('S',a,a+1.08,56.95,58.98);win('S',a,a+1.08,53.42,55.45)
win('S',1.78,2.86,56.5,59.02,o=.12);win('S',3.38,4.46,56.5,59.02,'door',o=.12);win('S',15.95,17.02,56.5,59.02,'door',o=.12);win('S',17.55,18.62,56.95,59.02)
win('S',1.88,4.10,53.45,55.5,'big');win('S',16.28,18.50,53.45,55.5,'big')
for a in(6.42,8.2):on('S','dark',a,a+.92,51.32,52.05,.055);on('S','glass',a+.08,a+.42,51.38,51.98,.062,24);on('S','glass',a+.5,a+.84,51.38,51.98,.062,24)
for a in(2.35,11.15,12.98,17.0):
    on('S','trim',a-.12,a+1.04,51.35,52.2,.065);on('S','low',a,a+.92,51.42,52.06,.07);on('S','dark',a,a+.92,52.03,52.07,.075)
# sides
win('E',5.45,6.45,56.2,58.95,o=.12);on('E','dark',5.3,6.75,51.7,55.0,.14);on('E','door',5.42,6.62,51.7,54.55,.17);on('E','glass',5.5,6.54,54.6,54.95,.17,24);on('E','trim',5.15,6.9,55.02,55.25,.16)
for a in(5.0,7.05):on('E','iron',a-.08,a+.08,54.05,54.5,.2);on('E','lamp',a-.06,a+.06,54.12,54.42,.22,24)
win('E',8.5,8.95,57.55,58.5,'slim');win('E',8.5,8.95,54.3,55.2,'slim');win('E',10.8,11.75,56.95,58.98);win('E',10.8,11.75,53.42,55.45)
win('W',6.1,7.2,56.95,58.98,'big');win('W',6.1,7.2,53.42,55.45,'big');win('W',9.4,9.85,57.3,58.6,'slim');win('W',9.4,9.85,53.8,55.1,'slim');win('W',11.1,12.1,56.95,58.98);win('W',11.1,12.1,53.42,55.45)
# back: not photographed, so only plain windows
for a in(1.5,4.4,14.6,17.6):win('N',a,a+1.05,56.95,58.9)
for a in(8.2,11.0):win('N',a,a+1.05,56.95,58.9,'std','frame',BK)
# roof: a hipped main roof, a low gable over each wing
F=[-OH,-OH,E];S='slate'
poly(S,[F,[U+OH,-OH,E],[R1,RV,RZ],[R0,RV,RZ]],20)
bv=RV+(RZ-E)/sf;poly(S,[[U+OH,bv,E],[-OH,bv,E],[R0,RV,RZ],[R1,RV,RZ]],20)
poly(S,[[-OH,bv,E],F,[R0,RV,RZ]],20);poly(S,[[U+OH,-OH,E],[U+OH,bv,E],[R1,RV,RZ]],20)
for a,b in((-.32,WL+.3),(WR-.3,U+.32)):
    m=(a+b)/2;q=(AP-E)/sf-OH;f=-.42
    for c,z,k in(('slate',.02,21),):
        poly(c,[[a,q,E+z],[a,f,E+z],[m,f,AP+z],[m,q,AP+z]],20);poly(c,[[m,q,AP+z],[m,f,AP+z],[b,f,E+z],[b,q,E+z]],20)
    poly('wall',[[a+.3,-.01,E-.02],[b-.3,-.01,E-.02],[m,-.01,AP-.16]])
    # sloping cornices, with the green sheet on top
    import math
    for x0,x1 in((a,m),(b,m)):
        for c,h0,h1,v0 in(('trim',-.34,-.2,-.16),('trim',-.22,-.03,-.36),('green',-.05,.09,-.46)):
            p=[[x0,v0,E+h0],[x1,v0,AP+h0],[x1,v0,AP+h1],[x0,v0,E+h1]];p=p if x0<x1 else p[::-1]
            prism(c,p,[0,.5 if c!='green' else .62,0])
    on('S','trim',a,b,E-.12,E+.02,.34,23,0)
    # the grey relief: a square plate with leaves to both sides
    on('S','orn',m-.33,m+.33,60.22,60.84,.10,23,0);on('S','plain',m-.24,m+.24,60.30,60.76,.13,23,0);on('S','orn',m-.12,m+.12,60.38,60.68,.24,23,0);on('S','orn',m-.12,m+.12,60.84,61.0,.07,23,0)
    for s in(-1,1):
        t=[[m+s*.33,-.07,60.26],[m+s*.95,-.07,60.22],[m+s*.62,-.07,60.52],[m+s*.33,-.07,60.72]];poly('orn',t if s>0 else t[::-1])
for a,b in((-OH,7.5+OH),(13.1-OH,U+OH)):
    m=(a+b)/2;q=RV+(RZ-61.5)/sf;f=D+.35
    poly(S,[[a,f,E],[a,q,E],[m,q,61.5],[m,f,61.5]],20);poly(S,[[m,f,61.5],[m,q,61.5],[b,q,E],[b,f,E]],20);poly('wall',[[b-.3,D+.01,E-.02],[a+.3,D+.01,E-.02],[m,D+.01,61.36]])
# gutters, pipes and snow guard
box('iron',WL+.3,WR-.3,-OH-.1,-OH+.03,E-.1,E+.03);box('iron',-OH-.08,-OH+.05,-.3,D+.3,E-.1,E+.03);box('iron',U+OH-.05,U+OH+.08,-.3,D+.3,E-.1,E+.03)
for a in(WL+.1,WR-.1):box('trim',a-.05,a+.05,-.02,.1,51.2,E-.1)
zr=lambda v:E+(v+OH)*sf
for a in range(12):box('metal',6.1+a*.72,6.13+a*.72,.55,.58,zr(.55),zr(.55)+.32)
for z in(.12,.28):box('metal',5.9,14.4,.55,.575,zr(.55)+z,zr(.55)+z+.03)
box('ridge',R0-.1,R1+.1,RV-.12,RV+.12,RZ-.06,RZ+.07)
# two black dormers
for a,b in((5.75,9.62),(10.12,13.99)):
    v=1.35;zb=zr(v)-.05;zt=62.02;k=.40;ve=(zt+k*.0-E-OH*sf)/(sf-k) if False else 5.9
    side=lambda x,f:poly('black',(lambda q:q if f else q[::-1])([[x,v,zb],[x,v,zt],[x,ve,zt+k*(ve-v)],[x,ve,zr(ve)-.1]]))
    poly('black',[[a,v,zb],[b,v,zb],[b,v,zt],[a,v,zt]]);side(a,False);side(b,True)
    p=[[a-.18,v-.42,zt-.03],[b+.18,v-.42,zt-.03],[b+.18,ve,zt+k*(ve-v)+.14],[a-.18,ve,zt+k*(ve-v)+.14]];poly('metal',p,23);poly('black',[[a-.18,v-.42,zt-.2],[b+.18,v-.42,zt-.2],[b+.18,v-.42,zt-.03],[a-.18,v-.42,zt-.03]]);poly('black',[[a-.18,v-.42,zt-.2],[a-.18,v+.05,zt-.2],[b+.18,v+.05,zt-.2],[b+.18,v-.42,zt-.2]])
    L=b-a
    for c in(a+L*.27,a+L*.73):
        box('black',c-.62,c+.62,v-.05,v,zb+.16,zt-.12)
        for s in(-1,1):
            x=c+s*.29;box('frame',x-.25,x+.25,v-.06,v,zb+.24,zt-.2);box('glass',x-.21,x+.21,v-.07,v,zb+.28,zb+.53,24);box('glass',x-.21,x+.21,v-.07,v,zb+.57,zt-.24,24)
# skylights lie in the slope
for a in(3.95,15.7,16.8):
    for c,w,h,m in(('metal',.42,.055,23),('glass',.35,.075,24)):
        v0,v1=2.75+(.42-w),3.75-(.42-w);poly(c,[[a-w,v0,zr(v0)+h],[a+w,v0,zr(v0)+h],[a+w,v1,zr(v1)+h],[a-w,v1,zr(v1)+h]],m)
# chimneys and vents
for c,u,v,a,b,t in(('chim',9.95,6.5,.5,.36,65.15),('brick',1.15,4.7,.36,.5,62.75),('brick',19.15,4.7,.36,.5,62.75),('metal',3.4,10.4,.4,.4,63.7),('metal',17.0,10.0,.4,.4,63.6)):
    box(c,u-a,u+a,v-b,v+b,60.2,t,26 if c=='brick' else 23);box('black' if c!='chim' else 'chim',u-a-.07,u+a+.07,v-b-.07,v+b+.07,t,t+.1)
for u in(6.35,14.25):box('metal',u-.16,u+.16,5.7,6.02,63.4,64.5);box('iron',u-.27,u+.27,5.59,6.13,64.5,64.58)
# balconies with iron railings
for a,b in((.95,4.75),(15.6,19.4)):
    d=1.15;box('trim',a,b,-d,0,56.2,56.44);box('stone',a,b,-d-.01,-d+.01,56.36,56.44);box('iron',a-.02,b+.02,-d-.03,-d+.03,57.4,57.46);box('iron',a-.02,b+.02,-d-.015,-d+.015,56.55,56.58)
    for x in(a,b):
        box('iron',x-.03,x+.03,-d,0,57.4,57.46);box('iron',x-.015,x+.015,-d,0,56.55,56.58)
        for i in range(8):box('iron',x-.011,x+.011,-d+i*.145-.011,-d+i*.145+.011,56.44,57.42)
    n=int((b-a)/.135)
    for i in range(n+1):x=a+(b-a)*i/n;box('iron',x-.011,x+.011,-d-.011,-d+.011,56.44,57.42)
    for i in range(0,n,2):x=a+(b-a)*(i+1)/n;box('iron',x-.08,x+.08,-d-.013,-d+.013,57.16,57.19);box('iron',x-.08,x+.08,-d-.013,-d+.013,56.78,56.81)
    for x in(a+.45,b-.45):
        poly('iron',[[x+.04,-.02,55.55],[x+.04,-.75,56.2],[x-.04,-.75,56.2],[x-.04,-.02,55.55]]);poly('iron',[[x-.04,-.02,55.68],[x-.04,-.62,56.2],[x+.04,-.62,56.2],[x+.04,-.02,55.68]]);poly('iron',[[x+.04,-.02,55.55],[x+.04,-.02,55.68],[x+.04,-.62,56.2],[x+.04,-.75,56.2]]);poly('iron',[[x-.04,-.75,56.2],[x-.04,-.62,56.2],[x-.04,-.02,55.68],[x-.04,-.02,55.55]])
H=[{'t':'6_9','c':[-747.7,1894.7],'o':[-751,1880.6],'a':29.85,'pal':[C[k] for k in PAL],'parts':P}]
# the garage beside it
P2=P;P=[]
box('wall',-2.7,.6,16.45,21.6,49.8,54.55);box('metal',-2.85,.75,16.3,21.75,54.5,54.66);box('gdoor',-2.3,.2,16.38,16.5,51.6,53.95)
for k in range(5):box('stone',-2.3,.2,16.37,16.4,52.0+k*.4,52.03+k*.4)
H.append({'t':'6_9','c':[-761.3,1896.7],'o':[-751,1880.6],'a':29.85,'pal':[C[k] for k in PAL],'parts':P})
json.dump(H,open('/home/claude/site3/data/homes.json','w'),separators=(',',':'));print(len(P2),'parts',len(open('/home/claude/site3/data/homes.json').read()))
