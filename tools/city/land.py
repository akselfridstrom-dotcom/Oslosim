# heights and open sky as pictures of 3 x 3 tiles, plus a rough grid of the whole city
from base import *
from PIL import Image
import glob,os
D='/home/claude/site3/data';g=np.load('grid.npy');im=np.load('imp.npy');s=np.load('sky.npy')
for f in glob.glob(D+'/h*.webp')+glob.glob(D+'/s*.webp'):os.remove(f)
A=B=0
for I in range(7):
    for J in range(6):
        y0,x0=J*1536,I*1536;q=g[y0:y0+1537,x0:x0+1537];o=np.zeros((*q.shape,3),'u1');o[...,0]=q>>8;o[...,1]=q&255;o[...,2]=(im[y0:y0+1537,x0:x0+1537]>0)*255
        a,b=f'{D}/h{I}_{J}.webp',f'{D}/s{I}_{J}.webp';Image.fromarray(o).save(a,lossless=True,quality=80,method=5,exact=True);Image.fromarray(s[y0:y0+1537,x0:x0+1537]).convert('RGB').save(b,quality=82,method=5);A+=os.path.getsize(a);B+=os.path.getsize(b)
q=g[::16,::16];o=np.zeros((*q.shape,3),'u1');o[...,0]=q>>8;o[...,1]=q&255;Image.fromarray(o).save(D+'/rough.webp',lossless=True,exact=True);print('heights MB',A/1e6,'sky MB',B/1e6,'rough',q.shape,os.path.getsize(D+'/rough.webp'))
