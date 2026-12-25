import numpy as np,cv2
from scipy.spatial import cKDTree
S=512;R=np.random.default_rng(3)
fx=np.fft.fftfreq(S)*S;KX,KY=np.meshgrid(fx,fx);K=np.hypot(KX,KY);K[0,0]=1
def nz(beta=1.,lo=1,hi=256,ax=1,ay=1):
    k=np.hypot(KX*ax,KY*ay);k[0,0]=1
    f=np.fft.fft2(R.normal(size=(S,S)))*k**-beta*((k>=lo)&(k<=hi));v=np.fft.ifft2(f).real;return v/v.std()
def cells(n,jit=1,grid=None):
    if grid:
        gx,gy=grid;P=np.array([[(i+.5*(j%2)+R.uniform(-.5,.5)*jit)/gx,(j+.5+R.uniform(-.5,.5)*jit)/gy] for j in range(gy) for i in range(gx)])%1
    else:P=R.random((n,2))
    Q=np.vstack([P+[a,b] for a in(-1,0,1) for b in(-1,0,1)]);y,x=np.mgrid[0:S,0:S]/S
    d,i=cKDTree(Q).query(np.column_stack([x.ravel(),y.ravel()]),k=2);return d[:,0].reshape(S,S),d[:,1].reshape(S,S),(i[:,0]%len(P)).reshape(S,S),R.random(len(P))
def g(v,c=(1,1,1),con=.12,b=.5):return np.stack([(b+v*con)*k for k in c],-1)
L=[]
# 0 grass
a=nz(.4,12)+.8*nz(.9,2,60);h=nz(1.2,1,12);im=g(a,con=.075);im[...,0]+=.035*h;im[...,2]-=.02*h
blades=nz(.1,60);im+=(.05*np.clip(blades-1,0,3))[...,None];L.append(im)
# 1 forest floor
d1,d2,i,r=cells(900);a=nz(.8,3);im=g(a,con=.09)+((r[i]-.5)*.22*(d1<.012))[...,None];im[...,0]+=.04*nz(1,2,30);L.append(im)
# 2 asphalt
a=nz(.05,40);im=g(a,con=.05)+.03*nz(1.3,1,20)[...,None];d1,d2,i,r=cells(26);cr=np.exp(-((d2-d1)*S/1.1)**2)*(nz(1,1,6)>.6);im-=(.13*cr)[...,None];L.append(im)
# 3 paving slabs: 16 x 16 on the tile, running bond
y,x=np.mgrid[0:S,0:S];q=32;row=y//q;xx=(x+(row%2)*q)%S;u,v=(xx%(2*q)),(y%q);e=np.minimum(np.minimum(u,2*q-1-u),np.minimum(v,q-1-v));id_=(row*8+xx//(2*q))
r=R.random(1024);im=g((r[id_]-.5)*2,con=.05)+.025*nz(.4,8)[...,None];im-=(.17*np.clip(1-e/1.6,0,1))[...,None];L.append(im)
# 4 cobble
d1,d2,i,r=cells(0,.45,(32,32));e=(d2-d1)*S;im=g((r[i]-.5)*2,con=.11)-(.22*np.clip(1-e/3,0,1))[...,None]+(.07*np.clip(1-d1*S/6,0,1))[...,None];L.append(im)
# 5 gravel
d1,d2,i,r=cells(9000);im=g((r[i]-.5)*2,con=.13)-(.1*np.clip(1-(d2-d1)*S/2,0,1))[...,None]+.04*nz(1.2,1,14)[...,None];L.append(im)
# 6 sand
im=g(nz(.1,50),con=.03)+.035*nz(1.4,1,30)[...,None]+.02*np.sin(2*np.pi*(y/16+.6*nz(1.6,1,8)))[...,None];L.append(im)
# 7 rock
a=nz(1.15,1);r1=1-np.abs(nz(1.1,2,90));im=g(a,con=.09)+.05*r1[...,None];d1,d2,i,r=cells(40);im-=(.2*np.exp(-((d2-d1)*S/2)**2)*(nz(.8,1,20)>0))[...,None];L.append(im)
# 8 planks
q=32;row=y//q;e=np.minimum(y%q,q-1-y%q);r=R.random(64);im=g((r[row]-.5)*2,con=.09)+.05*nz(.7,2,200,.12,1)[...,None]-(.28*np.clip(1-e/1.8,0,1))[...,None];L.append(im)
# 9 roof tiles : v up slope, 16 rows x 16 cols
q=32;row=y//q;xx=(x+(row%2)*q//2)%S;u=(xx%q)/q;v=(y%q)/q;r=R.random((S//q,S//q));im=g((r[row,(xx//q)]-.5)*2,con=.07)+(.10*np.sin(np.pi*u)-.05)[...,None]+(.13*(v-.5))[...,None]-(.22*(v>.92))[...,None]*1.+.02*nz(1,2,40)[...,None];L.append(im)
# 10 standing seam (vertical ribs)
q=64;u=x%q;im=g(.03*nz(1.2,1,30,1,.2)/.03*.25,con=.06)+(.16*np.exp(-((u-30)/2.)**2)-.18*np.exp(-((u-35)/2.5)**2))[...,None]-(.04*((y%256)<2))[...,None];L.append(im)
# 11 flat roof membrane
im=g(nz(.1,50),con=.035)+.045*nz(1.4,1,20)[...,None];im-=(.09*((x%128)<2))[...,None]*1.;d1,d2,i,r=cells(14);im-=(.05*np.exp(-(d1*S/26)**2))[...,None];L.append(im)
# 12 plaster/brick course
q=16;row=y//q;xx=(x+(row%2)*16)%S;r=R.random((S//q,S//32));e=np.minimum(y%q,xx%32);im=g((r[row,xx//32]-.5)*2,con=.07)+(.09*(e<2))[...,None]+.02*nz(.8,3)[...,None];L.append(im)
# 13 ballast
d1,d2,i,r=cells(5200);im=g((r[i]-.5)*2,con=.19)-(.16*np.clip(1-(d2-d1)*S/2.5,0,1))[...,None];L.append(im)
# 14 field rows
im=g(np.sin(2*np.pi*(x/16+.15*nz(1.5,1,8))),con=.05)+.05*nz(.9,2,80)[...,None];L.append(im)
# 15 noise: RG = water normal, B = fbm
hh=nz(1.5,2,70)*.7+nz(1.1,14,120)*.3;gx=np.roll(hh,-1,1)-np.roll(hh,1,1);gy=np.roll(hh,-1,0)-np.roll(hh,1,0);s=gx.std()
im=np.stack([.5+gx/s*.14,.5+gy/s*.14,.5+nz(1.35,1,80)*.16],-1);L.append(im)
L=[np.clip(a+((0.5-a.mean((0,1))) if k!=15 else 0),0,1) for k,a in enumerate(L)]
at=(np.vstack(L)*255).astype(np.uint8);cv2.imwrite('../site/data/tex.webp',at[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
sh=np.vstack([np.hstack([(a*255).astype(np.uint8)[:384,:384] for a in L[r:r+4]]) for r in(0,4,8,12)]);cv2.imwrite('texs.jpg',cv2.resize(sh[...,::-1],None,fx=.7,fy=.7,interpolation=cv2.INTER_AREA))
