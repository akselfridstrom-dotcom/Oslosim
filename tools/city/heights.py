# terrain under the city: calm streets, level water with quay edges, smoother woodland
from base import *
import pickle,cv2,shapely,time,sys
from scipy.ndimage import gaussian_filter as G,map_coordinates
from shapely.geometry import box,LineString
from multiprocessing import Pool
R=pickle.load(open('/home/claude/build/roads.pkl','rb'));mid=pickle.load(open('/home/claude/build/mid.pkl','rb'))
polys=lambda g:[g] if g.geom_type=='Polygon' else [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon']
dtm=mm('dtm_l');GR=[(m,g) for pr,m,g in mid['G']];GT=shapely.STRtree([g for m,g in GR])
WAT=[p for m,g in GR if m==9 for p in polys(g)]
RL=[]
for e in R['E']:
    if e['f']&6 or e['k']>10 or len(e['c'])<2:continue
    l=LineString(e['c']);
    if l.length>.1:RL.append((l,e['w']/2+e['s']))
RT=shapely.STRtree([l for l,_ in RL]);BP=[o['p'] for o in mid['out'] if o['m']<3 and o['s']!=7];BT=shapely.STRtree(BP)
M=64
def rast(ps,ox,oy,n,sc=1):
    m=np.zeros((n,n),'u1')
    for p in ps:
        if p.is_empty:continue
        cv2.fillPoly(m,[np.int32(np.round((np.array(r.coords)-[ox,oy])*sc*16)) for r in [p.exterior,*p.interiors]],1,shift=4)
    return m
def level(p):
    x0,y0,x1,y1=p.bounds;st=max(1,int(np.sqrt(p.area)/160));xs=np.arange(max(X0,x0)+.5,min(X0+W,x1),st);ys=np.arange(max(Y0,y0)+.5,min(Y0+H,y1),st)
    if len(xs)*len(ys)==0 or len(xs)*len(ys)>3e7:return None
    gx,gy=np.meshgrid(xs,ys);k=shapely.contains_xy(p,gx,gy);
    if k.sum()<4:return None
    v=dtm[(gy[k]-Y0).astype(int),(gx[k]-X0).astype(int)]/20.;lo,hi=np.percentile(v,[8,60]);flat=hi-lo<.9 or lo<.05
    return (0. if lo<.45 else round(float(np.median(v)),2)) if flat else None
def tile(t):
    ti,tj=t;ox,oy=X0+ti*1000-M,Y0+tj*1000-M;n=1000+2*M;B=box(ox,oy,ox+n,oy+n)
    r0,c0=oy-Y0,ox-X0;ry=np.clip(np.arange(r0,r0+n),0,H-1);rx=np.clip(np.arange(c0,c0+n),0,W-1);d=dtm[ry[0]:ry[-1]+1][:,rx[0]:rx[-1]+1][ry-ry[0]][:,rx-rx[0]].astype('f8')/20
    clip=lambda g:polys(shapely.clip_by_rect(g,ox,oy,ox+n,oy+n)) if not B.contains(g) else polys(g)
    rm=rast([q for k in RT.query(B.buffer(12)) for q in clip(RL[k][0].buffer(RL[k][1],cap_style='flat'))],ox,oy,n).astype('f8')
    cl=np.full((n,n),1,'u1');wat=[]
    for k in sorted(GT.query(B)):
        m,g=GR[k]
        if m==9:continue
        cl[rast(clip(g),ox,oy,n)>0]=m
    green=np.isin(cl,(0,1,2,7,10,13,14,17));wood=cl==2;plain=np.isin(cl,(0,13,14,17))
    H_=G(d,1.7);kw=G(wood.astype('f8'),2.5);kp=G(plain.astype('f8'),2.);H_=H_*(1-kw-kp*.8)+G(d,4.)*kw+G(d,1.9)*kp*.8
    w=G(rm,3.2);rs=G(d*rm,3.2)/np.maximum(w,1e-6);a=np.clip(G(rm,1.0)*1.25-.12,0,1);H_=H_*(1-a)+rs*a
    WM=np.zeros((n,n),'u1')
    for k in WTT.query(B):
        mk=rast(clip(WAT[k]),ox,oy,n)>0;L=LV[k]
        if not mk.any():continue
        WM[mk]=1
        if L is None:H_[mk]-=.25
        else:H_[mk]=np.minimum(H_[mk],L-.7)
    if WM.any():
        ds=cv2.distanceTransform((WM==0).astype('u1'),cv2.DIST_L2,5);inl=((WM==0)&(ds>4.2)&(ds<14)).astype('f8');wq=G(inl,3.);v=G(H_*inl,3.)/np.maximum(wq,1e-9)
        fix=(WM==0)&(ds<=4.2)&~green&(wq>.01)&(v>H_+.12)&(v<H_+4);H_[fix]=v[fix]
    hs=rast([q for k in BT.query(B) for q in clip(BP[k])],ox,oy,n)
    imp=(rm>0)|(hs>0)|~green|(cl==10);imp|=cv2.morphologyEx(WM,cv2.MORPH_GRADIENT,np.ones((3,3),'u1'))>0;imp=cv2.dilate(imp.astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    g=M+np.arange(513)*SP;yy,xx=np.meshgrid(g,g,indexing='ij');h=map_coordinates(H_,[yy-.5,xx-.5],order=1,mode='nearest');ii=np.clip(np.round(g-.5).astype(int),0,n-1)
    return t,np.clip(np.round((h+20)*25),0,65535).astype('u2'),(imp[ii][:,ii]>0).astype('u1')
WTT=shapely.STRtree(WAT)
if __name__=='__main__':
    t0=time.time();LV=[level(p) for p in WAT];pickle.dump([(p.representative_point().x,p.representative_point().y,p.area,L) for p,L in zip(WAT,LV)],open('lev.pkl','wb'))
    big=sorted(zip([p.area for p in WAT],LV,[p.representative_point().coords[0] for p in WAT]),key=lambda q:-q[0])[:12];print(len(WAT),'water',round(time.time()-t0),'s',[(round(a/1e4),L,round(c[0]),round(c[1])) for a,L,c in big])
    J=[(i,j) for j in range(NY) for i in range(NX)]
    if len(sys.argv)>1:J=eval(sys.argv[1])
    g=new('grid',(GY,GX),'u2') if len(sys.argv)<2 else mm('grid','r+');im=new('imp',(GY,GX),'u1') if len(sys.argv)<2 else mm('imp','r+')
    with Pool(2) as P:
        for k,(t,h,w) in enumerate(P.imap_unordered(tile,J)):g[t[1]*512:t[1]*512+513,t[0]*512:t[0]*512+513]=h;im[t[1]*512:t[1]*512+513,t[0]*512:t[0]*512+513]=w
    g.flush();im.flush();print('heights',g.min()/25-20,g.max()/25-20,'important',np.mean(im[::7,::7]).round(2),round(time.time()-t0),'s')
