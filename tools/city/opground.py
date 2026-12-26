# The marble roof of the Opera House as ground that can be walked on: heights from the surface scan, one smooth surface for each part of the roof
import numpy as np,pickle,os
from shapely.geometry import Polygon,Point,box as sbox
from shapely import contains_xy
from scipy.spatial import cKDTree
from scipy.ndimage import median_filter,gaussian_filter
from PIL import Image
from base import *
mid=pickle.load(open('/home/claude/build/mid.pkl','rb'))['out']
PC=dict(F=136437,T=136065,R=135530,U=135421,H=135420,NE=135422,SE=136061,MID=136062,CRT=136063,YARD=136064,TW=135424,ST=135423,X1=75621,X2=75622,BAY=136066)
P={k:mid[i]['p'] for k,i in PC.items()};WALK='FTRUH'
_b=(15,-395,290,-160);_d=np.array(np.load('dom_l.npy',mmap_mode='r')[int(_b[1]-Y0):int(_b[3]-Y0),int(_b[0]-X0):int(_b[2]-X0)],float)/20;_d=median_filter(_d,3)
_x,_y=np.meshgrid(np.arange(_b[0],_b[2])+.5,np.arange(_b[1],_b[3])+.5)
PROM=Polygon([(172,-338),(78,-293),(70,-312),(168,-356)])
S={}
for k in WALK:
    e=P[k].buffer(-2.0)
    if k in 'UH':
        for t in('ST','TW'):e=e.difference(P[t].buffer(2))
    m=contains_xy(e,_x,_y)
    q=np.c_[_x[m],_y[m],_d[m]]
    # leave out lamps, people and railings: points well off the plane of their neighbours
    t=cKDTree(q[:,:2]);_,n=t.query(q[:,:2],40);z=np.median(q[n,2],1);A=np.abs(q[:,2]-z)<(1.6 if k!='F' else .7);q=q[A];S[k]=(cKDTree(q[:,:2]),q)
def z(k,x,y,n=46):
    x,y=np.atleast_1d(np.asarray(x,float)),np.atleast_1d(np.asarray(y,float));t,q=S[k];d,i=t.query(np.c_[x,y],n);o=np.zeros(len(x))
    for j in range(len(x)):
        a=q[i[j]];w=1/(1+(d[j]/3)**2);M=np.c_[a[:,:2]-[x[j],y[j]],np.ones(n)]*w[:,None];c=np.linalg.lstsq(np.vstack([M,np.diag([.6,.6,0])]),np.r_[a[:,2]*w,0,0,0],rcond=None)[0];o[j]=c[2]
    if k=='F':o=np.maximum(o,-.3)
    if k=='F':o=np.where(contains_xy(PROM,x,y),np.minimum(o,3.1),o) # trees and awnings along the south side are not ground
    return o if len(o)>1 else float(o[0])
# the ground turns steeply down a little inside the edges, so that the slope stays hidden behind the walls: these strips count as the lower level
from shapely.geometry import LineString
A_,R1,Rm,S3,WN=(165.5,-224.5),(65.2,-257.6),(117.7,-240.0),(170,-340),(99.7,-201.9);R0=(58.5,-286.4)
on=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
PT=dict(P);NN=LineString([on(A_,R1,-.03),on(A_,R1,.88)]).buffer(2.1,cap_style=2);SS=LineString([on(S3,R0,-.03),on(S3,R0,.9)]).buffer(2.1,cap_style=2);HI=P['H'].buffer(-2.3)
cut=NN.intersection(P['R'].union(P['U']));UPR=LineString([on(A_,R1,-.03),on(A_,R1,.475)]).buffer(6,cap_style=2);PT['T']=P['T'].union(cut.intersection(UPR));PT['F']=P['F'].union(cut.difference(UPR)).union(SS.intersection(P['R']));PT['R']=P['R'].difference(cut).difference(SS).union(P['H'].difference(HI).intersection(Polygon([(90,-255),(180,-255),(180,-262),(192,-332),(192,-345),(90,-300)])));PT['U']=P['U'].difference(cut);PT['H']=HI
CAN=[LineString([on(A_,WN,-.02),WN,(93.6,-199.8)]),LineString([(79.6,-194.9),(61,-188.6)])]
EDG=LineString([(219.9,-243.5),A_]).buffer(1.3).union(LineString([S3,(192.6,-350.8),(214.1,-361.1)]).buffer(1.3))
if __name__=='__main__':
    g=np.load('grid.npy',mmap_mode='r+');i0,i1=int((20-X0)/SP),int((275-X0)/SP);j0,j1=int((-380-Y0)/SP),int((-180-Y0)/SP)
    if not os.path.exists('op_grid0.npy'):np.save('op_grid0.npy',np.array(g[j0:j1,i0:i1]))
    old=np.load('op_grid0.npy');h=old/25.-20;y,x=np.meshgrid(Y0+np.arange(j0,j1)*SP,X0+np.arange(i0,i1)*SP,indexing='ij');n=h.copy();lit=np.zeros(h.shape,bool)
    s=np.linspace(-SP,SP,9);du,dv=np.meshgrid(s,s);du,dv=du.ravel(),dv.ravel()
    allp=P['F'].union(P['T']).union(P['R']).union(P['U']).union(P['H']).buffer(.05);allq=allp.difference(EDG);blocks={k:P[k] for k in('NE','SE','MID','CRT','YARD','X1','X2')}
    for a,b in zip(*np.nonzero(contains_xy(allp.buffer(3),x,y))):
        X,Y=x[a,b]+du,y[a,b]+dv;share={k:contains_xy(PT[k],X,Y).mean() for k in WALK};out=1-contains_xy(allq,X,Y).mean()
        if min(c.distance(Point(x[a,b],y[a,b])) for c in CAN)<3.0 and contains_xy(P['T'].union(P['F']).buffer(.5),x[a,b],y[a,b]):n[a,b]=-.7;continue
        R=[k for k in WALK if share[k]>.02]
        if not R:continue
        if out>.03:
            if R==['F'] or set(R)=={'F'}:continue        # the quay keeps its old edge
            low=[k for k in R if k in 'F'];n[a,b]=min(h[a,b],*[z(k,x[a,b],y[a,b]) for k in low]) if low else h[a,b];continue
        n[a,b]=min(z(k,x[a,b],y[a,b]) for k in R);lit[a,b]=True
    q=np.clip(np.round((n+20)*25),0,65535).astype('u2');g[j0:j1,i0:i1]=q;g.flush();print('changed',int((abs(n-h)>.05).sum()),'nodes, up to',round(float((n-h).max()),1),'m')
    F='/home/claude/site3/data/h2_2.webp';I=np.array(Image.open(F).convert('RGB'));r,c=j0-2*1536,i0-2*1536;I[r:r+j1-j0,c:c+i1-i0,0]=q>>8;I[r:r+j1-j0,c:c+i1-i0,1]=q&255;I[r:r+j1-j0,c:c+i1-i0,2][lit]=255;Image.fromarray(I).save(F,lossless=True,quality=80,method=5,exact=True)
    # open sky: the roof lies in the open, a little darker close to the glass hall and the towers
    s_=np.load('sky.npy',mmap_mode='r');y0=x0=2*1536;k=np.array(s_[y0:y0+1537,x0:x0+1537]);hall=P['H'];v=k[r:r+j1-j0,c:c+i1-i0].copy()
    for a,b in zip(*np.nonzero(lit)):
        pt=Point(x[a,b],y[a,b]);d=min([P['ST'].distance(pt),P['TW'].distance(pt)+3]+([hall.distance(pt)] if not hall.contains(pt) else []));v[a,b]=int(np.clip(150+d*8,150,248))
    k[r:r+j1-j0,c:c+i1-i0]=v;Image.fromarray(k).convert('RGB').save('/home/claude/site3/data/s2_2.webp',quality=82,method=5)
    for f in('h2_2','s2_2'):print(f,os.path.getsize(f'/home/claude/site3/data/{f}.webp'))
