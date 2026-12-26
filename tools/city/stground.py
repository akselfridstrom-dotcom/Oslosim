# The terrace in front of Stortinget: the height scan's ground model smooths away the retaining walls, so the ground is set from the surface scan instead
import numpy as np,os
from PIL import Image
from base import *
O=(-566.36281684,378.06181018);A=np.radians(-119.7615131);C_,S_=np.cos(A),np.sin(A)
OUT=[(10.6,-15.2),(14,-14.1),(18,-13),(22,-12.1),(25.6,-11.7),(31.2,-11.5),(36.8,-11.7),(40.4,-12.1),(44.4,-13),(48.4,-14.1),(52,-15.2)]
INN=[(12.2,.9),(16,-.9),(20.5,-2.5),(25.4,-4.6),(37.6,-4.6),(42.4,-2.5),(46.9,-.9),(50.7,.9)]
f=lambda P:(lambda u:np.interp(u,*zip(*P)))
zroad=f([(0,9.85),(10,10.0),(14,10.3),(18,10.85),(22,11.3),(26,11.6),(37,11.5),(42,10.95),(46,10.4),(50,9.95),(54,9.45),(60,8.8)])
zup=f([(0,9.95),(10,10.15),(12,10.25),(16,10.65),(20,11.2),(24,11.75),(28,11.9),(35,11.85),(39,11.5),(44,10.8),(48,10.3),(50.7,10.05),(54,9.65),(60,8.85)])
plaza=f([(4,9.55),(10,9.5),(18,9.28),(26,9.1),(34,8.98),(42,8.85),(52,8.72),(58,8.5)])
yard=f([(-5,12.0),(-2,12.2),(2,12.4),(8,12.75),(18,12.85)])
if __name__=='__main__':
    g=np.load('grid.npy',mmap_mode='r+');i0,i1=int((-640-X0)/SP),int((-530-X0)/SP);j0,j1=int((300-Y0)/SP),int((400-Y0)/SP)
    if not os.path.exists('st_grid0.npy'):np.save('st_grid0.npy',np.array(g[j0:j1,i0:i1]))
    h=np.load('st_grid0.npy')/25.-20;y,x=np.meshgrid(Y0+np.arange(j0,j1)*SP,X0+np.arange(i0,i1)*SP,indexing='ij')
    u=(x-O[0])*C_+(y-O[1])*S_;v=-(x-O[0])*S_+(y-O[1])*C_;n=h.copy();a,b=f(OUT)(u),f(INN)(u)+1.9
    a=a+1.9*np.clip(np.minimum(u-11,51.6-u)/3,0,1);k=(u>9)&(u<53.5)&(v<=a)&(v>-19);w=np.clip((v+19)/2.5,0,1);n[k]=(h*(1-w)+plaza(u)*w)[k]
    t=np.clip((v+12)/6,0,1);rd=zroad(u)*(1-t)+zup(u)*t;ed=np.clip(np.minimum(u-7,56-u)/3.5,0,1)
    k=(u>7)&(u<56)&(v>a)&(v<3)&((v<=b)|(u<12.2)|(u>50.7))&(v<2);n[k]=(h*(1-ed)+rd*ed)[k]
    k=(((u>11.6)&(u<51.2))|((v>4)&(u>9)&(u<53.5)))&(v>b)&(v<22);n[k]=12.2
    q=np.clip(np.round((n+20)*25),0,65535).astype('u2');g[j0:j1,i0:i1]=q;g.flush();print('changed',int((abs(n-h)>.05).sum()),'nodes, max',round(float(abs(n-h).max()),2))
    F='/home/claude/site3/data/h2_2.webp';I=np.array(Image.open(F).convert('RGB'));r,c=j0-2*1536,i0-2*1536
    old=np.load('st_grid0.npy');cur=I[r:r+j1-j0,c:c+i1-i0];print('same place in the file:',np.abs((cur[...,0].astype(int)*256+cur[...,1])-old).max() if not os.path.exists('st_done') else 'done before')
    I[r:r+j1-j0,c:c+i1-i0,0]=q>>8;I[r:r+j1-j0,c:c+i1-i0,1]=q&255;Image.fromarray(I).save(F,lossless=True,quality=80,method=5,exact=True);open('st_done','w').write('1');print(os.path.getsize(F))
