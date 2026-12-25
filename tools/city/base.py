# shared grid for the whole city: 19 x 16 tiles of 1 km, heights on 512 steps per tile
import numpy as np,os
X0,Y0,NX,NY=-7000,-8000,19,16;W,H=NX*1000,NY*1000;SP=1000/512;GX,GY=NX*512+1,NY*512+1
E0,N0,EW,NH=590600,6634400,19602,16704
PRJ='+proj=tmerc +lat_0=59.91 +lon_0=10.75 +k=1 +ellps=WGS84 +units=m'
def mm(n,mode='r'):return np.load(f'/home/claude/city/{n}.npy',mmap_mode=mode)
def new(n,shape,t):return np.lib.format.open_memmap(f'/home/claude/city/{n}.npy',mode='w+',dtype=t,shape=shape)
_G=None
def G2():
    global _G
    if _G is None:_G=np.load('/home/claude/city/grid.npy',mmap_mode='r')
    return _G
def ground(x,y):
    g=G2();a=np.clip((np.asarray(x,'f8')-X0)/SP,0,GX-1.001);b=np.clip((np.asarray(y,'f8')-Y0)/SP,0,GY-1.001);i=a.astype(int);j=b.astype(int);u=a-i;v=b-j
    q=lambda J,I:g[J,I].astype('f8')/25-20
    return (q(j,i)*(1-u)+q(j,i+1)*u)*(1-v)+(q(j+1,i)*(1-u)+q(j+1,i+1)*u)*v
