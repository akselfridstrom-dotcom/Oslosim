# joins the downloaded tiles and turns them to the local 1 m grid (5 cm steps)
from base import *
import zipfile,io,tifffile,cv2,glob,sys
from pyproj import Transformer
U='/mnt/user-data/uploads/Downloads/';Z={}
for f in glob.glob(U+'Oslo hele byen*.zip'):
    z=zipfile.ZipFile(f)
    for n in z.namelist():Z[n]=z
print(len(Z),'tiles')
D=np.zeros((NH,EW),'i2');T_=np.zeros((NH//2,EW//2),'i2')
if Z:
    for i in range(6):
        for j in range(6):a=tifffile.imread(io.BytesIO(Z[f'dom_{i}_{j}.tif'].read(f'dom_{i}_{j}.tif')));assert a.shape==(2784,3267),a.shape;D[NH-(j+1)*2784:NH-j*2784,i*3267:(i+1)*3267]=a
    for i in range(3):
        for j in range(3):a=tifffile.imread(io.BytesIO(Z[f'dtm_{i}_{j}.tif'].read(f'dtm_{i}_{j}.tif')));T_[NH//2-(j+1)*2784:NH//2-j*2784,i*3267:(i+1)*3267]=a
else: # dry run with the centre only
    a=np.round(tifffile.imread('/home/claude/ter/dom.tif')*20).astype('i2');r=N0+NH-6644140;c=596000-E0;D[r:r+a.shape[0],c:c+a.shape[1]]=a
    b=np.round(tifffile.imread('/home/claude/ter/dtm.tif')*20).astype('f4');b=cv2.resize(b,(b.shape[1]//2,b.shape[0]//2),interpolation=cv2.INTER_AREA);T_[r//2:r//2+b.shape[0],c//2:c//2+b.shape[1]]=b
for n,a in(('surface',D),('terrain',T_)):print(n,a.min()/20,a.max()/20,'missing',(a<-1000).mean().round(5))
D[(D<-80)|(D>14000)]=0;T_[T_<-80]=0;np.save('dom_utm.npy',D)
P=Transformer.from_crs(PRJ,'EPSG:25832',always_xy=True);dom=new('dom_l',(H,W),'i2');dtm=new('dtm_l',(H,W),'i2')
for tj in range(NY):
    for ti in range(NX):
        ox,oy=X0+ti*1000,Y0+tj*1000;c=np.linspace(0,1000,9);gx,gy=np.meshgrid(ox+c,oy+c);e,n=P.transform(gx,gy)
        # the turn is almost a straight line: interpolate it from a 125 m net
        q=(np.arange(1000)+.5)/125;up=lambda a:cv2.remap(a.astype('f8').astype('f4'),*np.meshgrid(q.astype('f4'),q.astype('f4')),cv2.INTER_LINEAR)
        ec,nc=e.mean(),n.mean();e_=up(e-ec);n_=up(n-nc);col=e_+(ec-E0)-.5;row=(N0+NH-nc)-n_-.5
        def cutr(a,c,r,f):
            c0=max(0,int(c.min())-3);r0=max(0,int(r.min())-3);s=a[r0:int(r.max())+5,c0:int(c.max())+5];return cv2.remap(s,(c-c0).astype('f4'),(r-r0).astype('f4'),f,borderMode=cv2.BORDER_REPLICATE)
        dom[tj*1000:(tj+1)*1000,ti*1000:(ti+1)*1000]=cutr(D,col,row,cv2.INTER_LINEAR);dtm[tj*1000:(tj+1)*1000,ti*1000:(ti+1)*1000]=cutr(T_,(col+.5)/2-.5,(row+.5)/2-.5,cv2.INTER_CUBIC)
# the centre keeps its finer 1 m terrain, blended in over 25 m
c=np.load('/home/claude/ter/dtm_l.npy');y,x=-1000-Y0,-1800-X0;h,w=c.shape;yy,xx=np.mgrid[0:h,0:w];k=np.clip(np.minimum.reduce([yy,xx,h-1-yy,w-1-xx])/25,0,1);o=dtm[y:y+h,x:x+w];d=c*20-o
print('centre, old minus new terrain: median',np.median(d)/20,'95 %',np.percentile(np.abs(d),95)/20);s=np.load('/home/claude/ter/dom_l.npy')*20-dom[y:y+h,x:x+w];print('surface: median',np.median(s)/20,'95 %',np.percentile(np.abs(s),95)/20)
dtm[y:y+h,x:x+w]=np.round(o+d*k)
for n,x,y in(('Slottet',-1264,796),('Holmenkollen',-4691,6076),('Ekeberg',540,-1270),('Monolitten',-2858,1970),('Ullevaal',-878,4360),('Grorud',7404,5428),('Fjorden',-300,-700),('Maridalsvannet',1500,7300)):print(n,dtm[y-Y0,x-X0]/20,dom[y-Y0-12:y-Y0+12,x-X0-12:x-X0+12].max()/20)
