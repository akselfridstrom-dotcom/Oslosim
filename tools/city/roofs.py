# measured roofs: planes from Kartverket's 1 m surface model, cut to the building outlines
import numpy as np,pickle,shapely,math,sys,time,collections,warnings
from shapely.geometry import box,Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,polygonize
from shapely import STRtree
from scipy.ndimage import label as cc,binary_erosion,binary_dilation
from numba import njit
from multiprocessing import Pool
from pyproj import Transformer
warnings.filterwarnings('ignore')
from base import PRJ,ground,E0,N0,NH,X0,Y0,W,H as HH
T=Transformer.from_crs(PRJ,'EPSG:25832',always_xy=True);Ti=Transformer.from_crs('EPSG:25832',PRJ,always_xy=True)
S=np.load('/home/claude/city/dom_utm.npy',mmap_mode='r');N1=N0+NH
@njit(cache=True)
def fit(X,Y,Z,n):
    sx=sy=sz=0.
    for i in range(n):sx+=X[i];sy+=Y[i];sz+=Z[i]
    sx/=n;sy/=n;sz/=n;a=b=c=d=e=0.
    for i in range(n):
        x=X[i]-sx;y=Y[i]-sy;z=Z[i]-sz;a+=x*x;b+=x*y;c+=y*y;d+=x*z;e+=y*z
    q=a*c-b*b
    if q<1e-9*max(a*c,1e-9):return 0.,0.,sz
    p=(d*c-e*b)/q;r=(e*a-d*b)/q
    return p,r,sz-p*sx-r*sy
@njit(cache=True)
def grow(Z,M,ex,ey,tol,mincells):
    h,w=Z.shape;L=np.full((h,w),-1,np.int64);n=h*w;res=np.full((h,w),9.);PA=np.zeros((h,w,3))
    X=np.empty(n);Y=np.empty(n);V=np.empty(n)
    for i in range(h):
        for j in range(w):
            if not M[i,j]:continue
            k=0
            for a in range(-1,2):
                for b in range(-1,2):
                    if 0<=i+a<h and 0<=j+b<w and M[i+a,j+b]:X[k]=ex[i+a,j+b];Y[k]=ey[i+a,j+b];V[k]=Z[i+a,j+b];k+=1
            if k<6:continue
            p,q,c=fit(X,Y,V,k);r=0.
            for t in range(k):r+=abs(V[t]-p*X[t]-q*Y[t]-c)
            res[i,j]=r/k;PA[i,j,0]=p;PA[i,j,1]=q;PA[i,j,2]=c
    order=np.argsort(res.ravel());P=[];sz=[];lab=0
    qi=np.empty(n,np.int64);qj=np.empty(n,np.int64)
    for o in order:
        i=o//w;j=o%w
        if res[i,j]>.35:break
        if L[i,j]>=0:continue
        p,q,c=PA[i,j,0],PA[i,j,1],PA[i,j,2]
        if p*p+q*q>9.:continue
        qi[0]=i;qj[0]=j;L[i,j]=lab;m=1;t=0;last=1
        while t<m:
            a=qi[t];b=qj[t];t+=1
            for da,db in((0,1),(1,0),(0,-1),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
                y=a+da;x=b+db
                if y<0 or x<0 or y>=h or x>=w or not M[y,x] or L[y,x]>=0:continue
                if abs(Z[y,x]-p*ex[y,x]-q*ey[y,x]-c)>tol:continue
                L[y,x]=lab;qi[m]=y;qj[m]=x;m+=1
            if m>=last*1.6+4 or t==m and m>last:
                last=m
                for k in range(m):X[k]=ex[qi[k],qj[k]];Y[k]=ey[qi[k],qj[k]];V[k]=Z[qi[k],qj[k]]
                if m>=6:p,q,c=fit(X,Y,V,m)
        if m<mincells:
            for k in range(m):L[qi[k],qj[k]]=-1
            for k in range(m):res[qi[k],qj[k]]=res[qi[k],qj[k]]
        else:
            P.append((p,q,c));sz.append(m);lab+=1
    return L,P,sz
def dirs(p):
    c=np.array(p.exterior.coords);v=np.diff(c,axis=0);l=np.hypot(*v.T);a=np.arctan2(v[:,1],v[:,0])%(math.pi/2)
    # dominant direction modulo 90 degrees
    b=np.zeros(90)
    for q,w in zip(a,l):b[int(q/(math.pi/2)*90)%90]+=w
    b=b+np.roll(b,1)+np.roll(b,-1);k=int(b.argmax());m=[(q,w) for q,w in zip(a,l) if abs((q/(math.pi/2)*90-k-.5+45)%90-45)<2.5]
    s=sum(w*np.exp(4j*q) for q,w in m);return (np.angle(s)/4)%(math.pi/2)
def snapdir(th,main):
    for k in(0,math.pi/2,math.pi/4,-math.pi/4):
        d=(th-main-k+math.pi/2)%math.pi-math.pi/2
        if abs(d)<math.radians(9 if k in(0,math.pi/2) else 6):return th-d
    return th
def extend(l,poly,by):
    (x0,y0),(x1,y1)=l;L=math.hypot(x1-x0,y1-y0) or 1;u=(x1-x0)/L;v=(y1-y0)/L;return LineString([(x0-u*by,y0-v*by),(x1+u*by,y1+v*by)])
def work(a):
    k,p,m0=a
    try:return k,recon(p,m0)
    except Exception as e:return k,('ERR '+repr(e)[:160])
def recon(p,m0):
    p=p.buffer(0)
    if p.geom_type!='Polygon':p=max(p.geoms,key=lambda q:q.area)
    x0,y0,x1,y1=p.bounds;e,n=T.transform([x0,x1,x0,x1],[y0,y0,y1,y1]);c0=int(min(e)-E0)-2;c1=int(max(e)-E0)+3;r0=int(N1-max(n))-2;r1=int(N1-min(n))+3
    if c0<0 or r0<0 or c1>=S.shape[1] or r1>=S.shape[0]:return None
    ce,cn=np.meshgrid(E0+np.arange(c0,c1)+.5,N1-np.arange(r0,r1)-.5);X,Y=Ti.transform(ce,cn);Z=S[r0:r1,c0:c1].astype('f8')/20
    M=shapely.contains_xy(p.buffer(-.25),X,Y)
    if M.sum()<4:M=shapely.contains_xy(p.buffer(.2),X,Y)
    n=int(M.sum())
    if n<4:return None
    ox,oy=x0,y0;X=X-ox;Y=Y-oy
    hi=np.percentile(Z[M],90);M2=M&(Z<hi+(14 if p.area>400 else 7)) # cranes and masts
    tol=.28;mc=6 if p.area<400 else 8 if p.area<2500 else 12
    L,P,sz=grow(Z,M2,X,Y,tol,mc)
    if not P:
        z=float(np.median(Z[M]));P=[(0.,0.,z)];sz=[n];L=np.where(M,0,-1)
    # near-flat becomes flat, coplanar neighbours merge
    P=[list(q) for q in P];
    def refit(i):
        q=L==i
        if q.sum()<3:return
        a,b,c=fit(X[q],Y[q],Z[q],int(q.sum()))
        if math.hypot(a,b)<.055:a=b=0.;c=float(np.median(Z[q]))
        P[i]=[a,b,c]
    for i in range(len(P)):refit(i)
    ch=True
    while ch and len(P)>1:
        ch=False;pairs=collections.Counter()
        for A,B in((L[:,:-1],L[:,1:]),(L[:-1],L[1:])):
            q=(A>=0)&(B>=0)&(A!=B)
            for u,v in zip(A[q],B[q]):pairs[(min(u,v),max(u,v))]+=1
        for (u,v),_ in pairs.most_common():
            a,b=P[u],P[v]
            if math.hypot(a[0]-b[0],a[1]-b[1])<.07:
                q=(L==u)|(L==v);xm,ym=X[q].mean(),Y[q].mean()
                if abs((a[0]-b[0])*xm+(a[1]-b[1])*ym+a[2]-b[2])<.22:L[L==v]=u;refit(u);ch=True;break
    use=[i for i in range(len(P)) if (L==i).sum()>=3]
    if not use:return None
    main=dirs(p);LN=[]
    pl=p if ox==0 else shapely.affinity.translate(p,-ox,-oy)
    # candidate lines: where two planes meet, or where one stands above the other
    adj=collections.defaultdict(list)
    Lf=L.copy()
    for _ in range(2): # close one-cell gaps between regions
        g=(Lf<0)&M
        for da,db in((0,1),(1,0),(0,-1),(-1,0)):
            s=np.roll(Lf,(da,db),(0,1));q=g&(Lf<0)&(s>=0);Lf[q]=s[q]
    for A,B,xa,xb,ya,yb in((Lf[:,:-1],Lf[:,1:],X[:,:-1],X[:,1:],Y[:,:-1],Y[:,1:]),(Lf[:-1],Lf[1:],X[:-1],X[1:],Y[:-1],Y[1:])):
        q=(A>=0)&(B>=0)&(A!=B)
        for u,v,s,t in zip(A[q],B[q],(xa[q]+xb[q])/2,(ya[q]+yb[q])/2):adj[(min(u,v),max(u,v))].append((s,t))
    for (u,v),pt in adj.items():
        pt=np.array(pt)
        if len(pt)<3:continue
        a,b=P[u],P[v];ga,gb,gc=a[0]-b[0],a[1]-b[1],a[2]-b[2];gn=math.hypot(ga,gb);done=False
        if gn>.12:
            dd=np.abs(pt[:,0]*ga+pt[:,1]*gb+gc)/gn;near=dd<1.6
            if near.mean()>.55 and near.sum()>=3:
                th=math.atan2(ga,-gb);d=np.array([math.cos(th),math.sin(th)]);nr=np.array([ga,gb])/gn;o=-gc/gn*nr;t=(pt[near]-o)@d
                th2=snapdir(th,main)
                if abs(th2-th)<math.radians(5):
                    mdt=(t.min()+t.max())/2;cpt=o+d*mdt;d=np.array([math.cos(th2),math.sin(th2)]);o=cpt-d*mdt
                LN.append((len(t),(tuple(o+d*(t.min()-.8)),tuple(o+d*(t.max()+.8)))));done=near.mean()>.8;pt=pt[~near] if not done else pt
        if done:continue
        rem=pt
        for _ in range(4):
            if len(rem)<3:break
            best=None
            for th in(main,main+math.pi/2,None):
                if th is None:
                    if len(rem)<5:continue
                    q=rem-rem.mean(0);w,vv=np.linalg.eigh(q.T@q);th=math.atan2(vv[1,1],vv[0,1]);th=snapdir(th,main)
                nx,ny=-math.sin(th),math.cos(th);o=rem@[nx,ny];
                for z in np.unique(np.round(o*2)/2):
                    q=np.abs(o-z)<.62;s=q.sum()
                    if best is None or s>best[0]:best=(s,th,q)
            s,th,q=best
            if s<3:break
            d=np.array([math.cos(th),math.sin(th)]);nn=np.array([-math.sin(th),math.cos(th)]);t=rem[q]@d;z=(rem[q]@nn).mean()
            LN.append((int(s),(tuple(d*(t.min()-.6)+nn*z),tuple(d*(t.max()+.6)+nn*z))));rem=rem[~q]
    LN.sort(key=lambda q:-q[0])
    # drop near duplicates
    kept=[]
    for s,l in LN:
        a=np.array(l);dv=a[1]-a[0];ln=np.hypot(*dv) or 1;dv/=ln;nv=np.array([-dv[1],dv[0]]);dup=False
        for t,m in kept:
            b=np.array(m);dw=b[1]-b[0];lw=np.hypot(*dw) or 1;dw/=lw
            if abs(dv@dw)>.995 and np.abs((b-a[0])@nv).max()<.55:
                ta=sorted((a@dw));tb=sorted((b@dw))
                if ta[0]>tb[0]-1.2 and ta[1]<tb[1]+1.2:dup=True;break
        if not dup:kept.append((s,l))
        if len(kept)>=(14 if p.area<300 else 30 if p.area<1500 else 60):break
    def faces(ext):
        ls=[extend(l,pl,ext) for _,l in kept];u=unary_union([pl.boundary,*[l.intersection(pl) for l in ls]])
        return [f for f in polygonize(u) if pl.contains(f.representative_point()) and f.area>.02]
    # let every line run on until it meets the next one, as real ridges and edges do
    base=[extend(l,pl,.5) for _,l in kept];bt=STRtree(base) if base else None;grown=[]
    for i,l in enumerate(base):
        (xa,ya),(xb,yb)=l.coords;Lq=math.hypot(xb-xa,yb-ya) or 1;ux,uy=(xb-xa)/Lq,(yb-ya)/Lq;ends=[]
        for (px,py),sg in(((xa,ya),-1),((xb,yb),1)):
            back=min(1.6,Lq*.35);ray=LineString([(px-ux*sg*back,py-uy*sg*back),(px+ux*sg*9,py+uy*sg*9)]);bestd=None
            for j in [*bt.query(ray,'intersects'),-1]:
                if j==i:continue
                o=pl.boundary if j<0 else base[j]
                g=ray.intersection(o)
                if g.is_empty:continue
                for q in getattr(g,'geoms',[g]):
                    c=q.coords[0] if q.geom_type!='LineString' else None
                    if c is None:continue
                    t=(c[0]-px)*ux*sg+(c[1]-py)*uy*sg
                    if bestd is None or t<bestd:bestd=t
            t=0 if bestd is None else bestd+.02;ends.append((px+ux*sg*t,py+uy*sg*t))
        if math.dist(*ends)>.3:grown.append(LineString(ends))
    def faces2(g):
        u=unary_union([pl.boundary,*[l.intersection(pl) for l in g]]);return [f for f in polygonize(u) if pl.contains(f.representative_point()) and f.area>.02]
    # two passes: an end may stop at a line that itself was extended
    F=faces2(grown+base) if grown else [pl]
    # free line ends: polygonize only keeps closed faces, so lines that stop inside are ignored; extend further where needed
    if len(use)>1 and len(F)<len(use):
        for ex in(4.5,9,30):
            F2=faces(ex)
            if len(F2)>len(F):F=F2
            if len(F)>=len(use):break
    if len(F)>900:F=[pl]
    if not F:F=[pl]
    PP=np.array([P[i] for i in use]);nf=len(F);C=np.full((nf,len(use)),1.2);cnt=np.zeros(nf);A=np.array([f.area for f in F])
    xi,yi,zi=X[M2],Y[M2],Z[M2];li=L[M2];tr=STRtree(F);pts=shapely.points(xi,yi);qi=tr.query(pts,'within')
    own=np.full(len(xi),-1);own[qi[0]]=qi[1]
    R=np.minimum(np.abs(zi[:,None]-(PP[:,0]*xi[:,None]+PP[:,1]*yi[:,None]+PP[:,2])),1.2)
    # a plane should not be used far from where it was seen
    for f in range(nf):
        q=own==f;cnt[f]=q.sum()
        if cnt[f]:
            C[f]=R[q].mean(0)
            lb=li[q]
            for t,i in enumerate(use):C[f,t]-=.25*(lb==i).mean()
    # neighbours
    nb=collections.defaultdict(dict);ql=tr.query(F,'touches')
    for a,b in zip(*ql):
        if a<b:
            l=F[a].boundary.intersection(F[b].boundary).length
            if l>.05:nb[a][b]=l;nb[b][a]=l
    lab=C.argmin(1);lab[cnt==0]=-1
    for _ in range(12):
        ch=0
        for f in range(nf):
            e=C[f]*max(A[f],.3)*(1 if cnt[f] else 0)
            for g,l in nb[f].items():
                if lab[g]>=0:e=e+.42*l*(np.arange(len(use))!=lab[g])
            z=int(np.argmin(e)) if (cnt[f] or nb[f]) else 0
            if z!=lab[f]:lab[f]=z;ch+=1
        if not ch:break
    lab[lab<0]=0
    # a round building or tower gets a turned profile instead of planes
    lathe=None;pe=pl.exterior.length;circ=4*math.pi*pl.area/pe**2
    if circ>.93 and len(pl.exterior.coords)>9 and not len(pl.interiors) and n>=12:
        cx,cy=pl.centroid.x,pl.centroid.y;rr=np.hypot(xi-cx,yi-cy)/math.sqrt(pl.area/math.pi);pf=[]
        for f0,f1 in((.8,1.02),(.6,.8),(.4,.6),(.2,.4),(0,.2)):
            q=(rr>=f0)&(rr<f1);pf.append(float(np.median(zi[q])) if q.sum() else (pf[-1] if pf else float(np.median(zi))))
        lathe=[pf[0]+(pf[0]-pf[1])*.45 if abs(pf[0]-pf[1])<3 else pf[0],*pf]
    # output
    zg=float(ground(np.array(p.exterior.coords)[:,0],np.array(p.exterior.coords)[:,1]).mean())
    out=[];planes=[]
    for t in sorted(set(lab.tolist())):
        g=unary_union([F[f] for f in range(nf) if lab[f]==t]).buffer(0);g=[q for q in ([g] if g.geom_type=='Polygon' else g.geoms) if q.geom_type=='Polygon' and q.area>.05]
        if g:out.append((len(planes),g))
        planes.append(PP[t].tolist())
    lm={t:i for i,t in enumerate(sorted(set(lab.tolist())))}
    # walls: every edge of the partition whose two sides carry different planes
    ed={}
    F=[shapely.geometry.polygon.orient(f,1.0) for f in F]
    for f in range(nf):
        for r in [F[f].exterior,*F[f].interiors]:
            c=[(round(a,3),round(b,3)) for a,b in r.coords]
            for a,b in zip(c[:-1],c[1:]):
                if a==b:continue
                key=(min(a,b),max(a,b));ed.setdefault(key,[]).append((lm[lab[f]],a<b))
    W=[]
    for (a,b),v in ed.items():
        l=[q[0] for q in v]
        if len(l)==2 and l[0]==l[1]:continue
        if len(l)==1:W.append((a,b,l[0],-1,v[0][1]))
        else:W.append((a,b,l[0],l[1],v[0][1]))
    # what the planes do not explain: dormers, lift houses, chimneys
    fl=lab[own];ok=own>=0;pr=np.where(ok,PP[fl,0]*xi+PP[fl,1]*yi+PP[fl,2],np.nan);rz=zi-pr
    Rm=np.full(Z.shape,0.);Rm[M2]=np.nan_to_num(rz);bx=[]
    comp,nc=cc((Rm>.55)&(Rm<9),np.ones((3,3)))
    ca,sa=math.cos(main),math.sin(main)
    for i in range(1,nc+1):
        q=comp==i;s=int(q.sum())
        if s<2 or s>260:continue
        u=X[q]*ca+Y[q]*sa;v=-X[q]*sa+Y[q]*ca;lu,lv=u.max()-u.min()+1,v.max()-v.min()+1
        if s/(lu*lv)<.38 or min(lu,lv)<1 or max(lu,lv)/min(lu,lv)>9:continue
        cu,cv_=(u.max()+u.min())/2,(v.max()+v.min())/2;x,y=cu*ca-cv_*sa,cu*sa+cv_*ca;hl,hw=max(.5,(lu-.35)/2),max(.5,(lv-.35)/2)
        if not pl.buffer(.4).contains(Point(x,y)):continue
        if lathe:continue
        bx.append((x,y,hl,hw,float(np.percentile(Z[q],70)),float((pr_ if (pr_:=np.nanmin(np.where(q[M2],pr,np.nan)))==pr_ else Z[q].min()))))
    err=float(np.nanmedian(np.abs(rz)));err90=float(np.nanpercentile(np.abs(rz),90))
    return dict(lathe=lathe,ox=ox,oy=oy,main=main,planes=planes,faces=out,walls=W,boxes=bx,g=zg,err=err,err90=err90,n=n,nl=len(kept),nf=nf)
if __name__=='__main__':
    mid=pickle.load(open('/home/claude/build/mid.pkl','rb'))['out'];B=box(X0+15,Y0+15,X0+W-15,Y0+HH-15)
    J=[(k,o['p'],o['m']) for k,o in enumerate(mid) if B.contains(o['p']) and o['s']!=7 and o['p'].area>7]
    if len(sys.argv)>1:J=J[::int(sys.argv[1])]
    t=time.time()
    with Pool(2) as P:R_=dict(P.imap_unordered(work,J,chunksize=100))
    er=[v for v in R_.values() if isinstance(v,str)];ok={k:v for k,v in R_.items() if isinstance(v,dict)};print(len(J),'ok',len(ok),'none',sum(v is None for v in R_.values()),'err',len(er),collections.Counter(er).most_common(4),round(time.time()-t),'s')
    e=np.array([v['err'] for v in ok.values()]);e9=np.array([v['err90'] for v in ok.values()]);print('median error',np.median(e).round(3),'p90 of buildings',np.percentile(e,90).round(3),'| 90 % of cells within',np.median(e9).round(2),'planes',np.mean([len(v['planes']) for v in ok.values()]).round(1),'boxes',sum(len(v['boxes']) for v in ok.values()),'walls',sum(len(v['walls']) for v in ok.values()))
    if len(sys.argv)<2:pickle.dump(ok,open('roofs.pkl','wb'),protocol=5)
