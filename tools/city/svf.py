# how much open sky every node sees between buildings and hills
from base import *
import pickle,cv2,shapely,time
from numba import njit
from scipy.ndimage import distance_transform_edt,gaussian_filter
from multiprocessing import Pool
mid=pickle.load(open('/home/claude/build/mid.pkl','rb'));BP=[o['p'] for o in mid['out'] if o['s']!=7 and o['m']<3];BT=shapely.STRtree(BP);dom=mm('dom_l');grid=mm('grid')
M=96
@njit(cache=True)
def run(S,G,M,SP):
    A=16;ca=np.cos(np.arange(A)*2*np.pi/A);sa=np.sin(np.arange(A)*2*np.pi/A);o=np.zeros(G.shape)
    for i in range(G.shape[0]):
        for j in range(G.shape[1]):
            x=j*SP+M;y=i*SP+M;z=G[i,j]+.5;t=0.
            for a in range(A):
                mx=0.;d=1.5
                while d<90:
                    q=(S[int(y+sa[a]*d),int(x+ca[a]*d)]-z)/d
                    if q>mx:mx=q
                    d*=1.13;d+=.4
                t+=1/(1+mx*mx)
            o[i,j]=t/A
    return o
def tile(t):
    ti,tj=t;ox,oy=X0+ti*1000-M,Y0+tj*1000-M;n=1000+2*M+4;xs=ox+np.arange(n)+.5;ys=oy+np.arange(n)+.5
    a=np.clip((xs-X0)/SP,0,GX-1.001);b=np.clip((ys-Y0)/SP,0,GY-1.001);sub=grid[int(b[0]):int(b[-1])+2,int(a[0]):int(a[-1])+2].astype('f4');g=cv2.remap(sub,*np.meshgrid((a-int(a[0])).astype('f4'),(b-int(b[0])).astype('f4')),cv2.INTER_LINEAR)/25-20
    m=np.zeros((n,n),'u1')
    for k in BT.query(shapely.box(ox,oy,ox+n,oy+n)):cv2.fillPoly(m,[np.int32(np.round((np.array(r.coords)-[ox,oy])*16)) for r in [BP[k].exterior,*BP[k].interiors]],1,shift=4)
    r=np.clip(np.arange(n)+oy-Y0,0,H-1);c=np.clip(np.arange(n)+ox-X0,0,W-1);D=dom[r[0]:r[-1]+1,c[0]:c[-1]+1][r-r[0]][:,c-c[0]]/20.
    S=np.where(m>0,np.maximum(D,g),g).astype('f8');h=grid[tj*512:tj*512+513,ti*512:ti*512+513]/25.-20;o=run(S,h,M,SP);k=(M+np.arange(513)*SP).astype(int);Q=m[k][:,k]>0
    if Q.any() and not Q.all():ix=distance_transform_edt(Q,return_distances=False,return_indices=True);o=o[ix[0],ix[1]]
    return t,np.round(np.clip(gaussian_filter(o,.7),0,1)*255).astype('u1')
if __name__=='__main__':
    t0=time.time();s=new('sky',(GY,GX),'u1')
    with Pool(2) as P:
        for t,o in P.imap_unordered(tile,[(i,j) for j in range(NY) for i in range(NX)]):s[t[1]*512:t[1]*512+513,t[0]*512:t[0]*512+513]=o
    s.flush();print('sky',np.percentile(s[::9,::9],[1,5,25,50]),round(time.time()-t0),'s')
