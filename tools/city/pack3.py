# builds the map tiles of the whole city with measured roofs, trees and decks
import numpy as np,pickle,json,math,base64,os,collections,shapely,cv2
from shapely.geometry import box,LineString,Point,Polygon
from shapely.geometry.polygon import orient
from scipy.ndimage import maximum_filter,gaussian_filter,label,uniform_filter
import landmarks
src=open('/home/claude/build/pack.py').read()
src=src.replace("for f in glob.glob(D+'/*'):os.remove(f)","").replace("'raw.pkl'","'/home/claude/build/raw.pkl'").replace("'mid.pkl'","'/home/claude/build/mid.pkl'").replace("'roads.pkl'","'roads2.pkl'").replace("'skout.jsonl'","'/home/claude/build/skout.jsonl'").replace("D='../site/data'","D='/home/claude/site3/data'")
head,tail=src.split("STY=lambda o:o['s']")
head=head.replace("p=o['p'];c=p.representative_point()","o['_k']=k;p=o['p'];c=p.representative_point()");exec(head)
from base import ground,mm,W as WID,H as HEI
X0,Y0,NX,NY=-7000,-8000,19,16
roofs=pickle.load(open('roofs.pkl','rb'));dom=mm('dom_l');dtm=mm('dtm_l');AX0,AY0,AX1,AY1=X0,Y0,X0+WID,Y0+HEI;print('roofs',len(roofs))
GONE,CUT,NEW=pickle.load(open('cut.pkl','rb'));roofs.update(CUT)
for k in NEW|GONE:roofs.pop(k,None)
for a_ in range(NX):
    for b_ in range(NY):tiles[a_][b_]['b']=[q_ for q_ in tiles[a_][b_]['b'] if q_[0]['_k'] not in GONE]
print('measured',len(roofs),'left out',len(GONE),'newer than the survey',len(NEW))
IN=box(AX0+4,AY0+4,AX1-4,AY1-4)
# ---- looks: which kind of front and roof each building has
import random
names=pickle.load(open('names.pkl','rb'));raw=pickle.load(open('/home/claude/build/raw.pkl','rb'));shops=pickle.load(open('shops.pkl','rb'))
pal0=[c.lower() for c in json.load(open('meta0.json'))['pal']][:246];used=np.zeros(246)
for o in mid['out']:used[o['w']]+=1;used[o['r']]+=1
# close shades of the first palette are joined, to make room for the measured city's own colours
rgb=np.array([[int(c[k:k+2],16) for k in(1,3,5)] for c in pal0],float);to=np.arange(246);live=list(range(246))
while len(live)>138:
    q=rgb[live];d=((q[:,None]-q[None])**2@np.array([.3,.59,.11]));d+=np.eye(len(live))*1e9;d*=np.minimum(used[live][:,None],used[live][None])+3;a,b=np.unravel_index(d.argmin(),d.shape);a,b=live[a],live[b]
    if used[a]<used[b]:a,b=b,a
    to[to==b]=a;used[a]+=used[b];live.remove(b)
print('palette joined, largest shift',np.sqrt(((rgb-rgb[to])**2).sum(1)).max().round())
for o in mid['out']:o['w']=int(to[o['w']]);o['r']=int(to[o['r']])
pal=pal0+['#808080']*10;free=[i for i in range(256) if i not in live];CI={}
for i in range(246):
    if i not in live:pal[i]='-'
def ci(h):
    if h in CI:return CI[h]
    if h in pal:i=pal.index(h)
    else:i=free.pop(0);pal[i]=h
    CI[h]=i;return i
kk=list(roofs);pc=shapely.STRtree([mid['out'][k]['p'].representative_point() for k in kk]);LK={}
for i,g,p in raw[0]:
    if i in landmarks.OUT and landmarks.OUT[i]:
        for q in pc.query(p.buffer(.5),'contains'):LK[kk[q]]=dict(landmarks.OUT[i])
        for a,x,y,d,l in landmarks.PART:
            if a==i:
                for q in pc.query(Point(x,y).buffer(d),'contains'):
                    if kk[q] in LK:LK[kk[q]].update(l)
st_=shapely.STRtree([Point(q[0],q[1]) for q in shops if q[3] in('0','0;1','1','')]);LOOK={};cnt=collections.Counter()
FORT=box(-830,-640,-380,-40)
for k in kk:
    o=mid['out'][k];q=roofs[k];t=names.get(o['id'],{});R_=random.Random(k*7919);a=st=0.
    if not q['lathe']:
        for f,L in q['faces']:
            A_,B_,_=q['planes'][f];sl=math.hypot(A_,B_);ar=sum(g.area for g in L);a+=ar;st+=ar*(.27<sl<3)
    steep=st/max(a,1);h=q['g'];top=o['e'];s=o['s'];w,rf=o['w'],o['r'];l={}
    old=steep>.33 and o['p'].area<3200
    if s==3 and (old or (o['p'].area<900 and steep>.18)):s=2;l['w']=R_.choice(landmarks.PLASTER)
    if s==4 and old:s=2
    if s==2 and not old and o['p'].area>900 and R_.random()<.35:s=3
    if s==2 and not t.get('building:colour') and not l.get('w') and R_.random()<.7:l['w']=R_.choice(landmarks.PLASTER)
    if s in(2,3,1) and len(st_.query(o['p'].buffer(2.5),'intersects')) and (s!=3 or steep>.1):s=6
    if not(t.get('roof:colour') or t.get('roof:material')=='roof_tiles'):
        if steep>.3:
            cx_,cy_=o['p'].centroid.coords[0];red=.88 if FORT.contains(o['p'].representative_point()) else .13 if -1800<cx_<430 and -900<cy_<900 else .27 if math.hypot(cx_+300,cy_-900)<2600 else .38;z=R_.random()
            l['r']=R_.choice(landmarks.TILE if z<red else landmarks.COPPER if z<red+.06 else landmarks.METAL if z<red+.28 else landmarks.SLATE)
        else:l['r']=R_.choice(landmarks.FLAT)
    rm_=t.get('roof:material','');bm=t.get('building:material','')
    if not t.get('roof:colour'):
        if rm_ in('metal','steel','zinc','aluminium'):l['r']=R_.choice(landmarks.METAL)
        elif rm_ in('concrete','tar_paper','gravel','eternit'):l['r']=R_.choice(landmarks.FLAT)
        elif rm_ in('slate','stone'):l['r']=R_.choice(landmarks.SLATE)
        elif rm_=='copper':l['r']=R_.choice(landmarks.COPPER)
    if not t.get('building:colour'):
        if bm=='brick':l['w']=R_.choice(['#99604e','#87523f','#a8765c','#8d5f4d'])
        elif bm in('metal','steel','concrete','cement_block'):l['w']=R_.choice(['#b4b7b8','#a6a8a7','#c3bfb2'])
    if t.get('man_made') in('ski_jump','spectator_stand') or k in range(136364,136376) or k in(136432,136433):q['boxes']=[]
    if t.get('building')=='stadium' or t.get('man_made') in('ski_jump','spectator_stand') or bm in('metal','steel'):s=0;l['w']='#b4b7b8';l['r']=R_.choice(landmarks.METAL)
    if s in(1,2,6) and not l.get('w') and not t.get('building:colour'):
        c_=pal[w];
        if int(c_[5:7],16)>int(c_[1:3],16)+4:l['w']=R_.choice(landmarks.PLASTER)
    l['s']=s;l.update(LK.get(k,{}));l={a:(ci(b) if a!='s' else b) for a,b in l.items()};LOOK[k]=l;cnt[l['s']]+=1
print('looks',cnt,'landmark pieces',len(LK),'colours added',256-len(free))
STAT=shapely.STRtree([Point(*p) for i,g,p in raw[2] if g.get('tourism')=='artwork' or g.get('historic') in('memorial','monument','statue')])
WTR=shapely.STRtree([g for pr,m,g_ in mid['G'] if m==9 for g in polys(g_)])
# ---- trees
from numba import njit
from multiprocessing import Pool
BB=shapely.buffer(np.array([o['p'] for o in mid['out']]),1.3);BBT=shapely.STRtree(BB);EG=[]
for e in R['E']:
    if len(e['c'])<2:continue
    l=LineString(e['c'])
    if l.length<.2:continue
    if e['f']&2 or max(e['z'])>.3:EG.append((0,l.buffer(e['w']/2+e['s']+2.5)))
    elif e['k']<=7 and not e['f']&4:EG.append((1,l.buffer(e['w']/2-.5,cap_style='flat')))
    elif e['k'] in(11,12):EG.append((1,l.buffer(1.9)))
EGT=shapely.STRtree([g for _,g in EG]);WOOD=[g for pr,m,g_ in mid['G'] if m==2 for g in polys(g_)];WDT=shapely.STRtree(WOOD)
@njit(cache=True)
def choose(X,Y,H_,WD,MX,MY,n):
    # tallest first; every tree keeps its distance to the others
    G=60;gr=np.full((G*G,40),-1);gn=np.zeros(G*G,np.int64);cell=lambda x,y:max(0,min(G-1,int(y/20)+5))*G+max(0,min(G-1,int(x/20)+5));PX=np.empty(len(X)+n);PY=np.empty(len(X)+n);k=0
    def put(x,y,k):
        c=cell(x,y)
        if gn[c]<40:gr[c,gn[c]]=k;gn[c]+=1
    for i in range(n):PX[k]=MX[i];PY[k]=MY[i];put(MX[i],MY[i],k);k+=1
    keep=np.zeros(len(X),np.bool_)
    for i in range(len(X)):
        dm_=max(5.2,H_[i]*.34) if WD[i] else max(3.4,H_[i]*.29);ok=True;cx=max(0,min(G-1,int(X[i]/20)+5));cy=max(0,min(G-1,int(Y[i]/20)+5))
        for a in range(max(0,cy-1),min(G,cy+2)):
            for b in range(max(0,cx-1),min(G,cx+2)):
                c=a*G+b
                for q in range(gn[c]):
                    z=gr[c,q]
                    if (PX[z]-X[i])**2+(PY[z]-Y[i])**2<dm_*dm_:ok=False;break
                if not ok:break
            if not ok:break
        if ok:keep[i]=True;PX[k]=X[i];PY[k]=Y[i];put(X[i],Y[i],k);k+=1
    return keep
MG=26
def trees(t):
    i,j=t;ox,oy=X0+i*1000,Y0+j*1000;wx,wy=ox-MG,oy-MG;n=1000+2*MG;r=np.clip(np.arange(n)+wy-Y0,0,HEI-1);c=np.clip(np.arange(n)+wx-X0,0,WID-1);sl=lambda a:a[r[0]:r[-1]+1,c[0]:c[-1]+1][r-r[0]][:,c-c[0]].astype('f4')/20
    chm=sl(dom)-sl(dtm);wb=box(wx,wy,wx+n,wy+n);mk=np.zeros((n,n),'u1');RD=np.zeros((n,n),'u1');WM_=np.zeros((n,n),'u1')
    def fl(m,g):
        for p in polys(g):cv2.fillPoly(m,[np.int32(np.round((np.array(q.coords)-[wx,wy])*16)) for q in [p.exterior,*p.interiors]],1,shift=4)
    for k in BBT.query(wb):fl(mk,BB[k])
    for k in EGT.query(wb):fl(RD if EG[k][0] else mk,EG[k][1])
    for k in PIT.query(wb):fl(mk,PITG[k])
    for k in WTR.query(wb):fl(mk,shapely.clip_by_rect(WTG[k],wx,wy,wx+n,wy+n).buffer(1.2))
    for k in WDT.query(wb):fl(WM_,shapely.clip_by_rect(WOOD[k],wx,wy,wx+n,wy+n))
    C=np.where(mk>0,0,chm);C[(C>42)|(C<0)]=0;lo=uniform_filter(C,3);rough=np.sqrt(np.clip(uniform_filter(C*C,3)-lo*lo,0,None))
    can=C>2.6;lb,m_=label(can);sz=np.bincount(lb.ravel());ro=np.bincount(lb.ravel(),rough.ravel())/np.maximum(sz,1);on=np.bincount(lb.ravel(),(RD>0).ravel())/np.maximum(sz,1)
    good=(sz>=5)&(ro>.45)&(on<.55)&((sz>20)|(on<.25));good[0]=False;can&=good[lb];Gs=gaussian_filter(np.where(can,C,0),.8);pk=[]
    for w,a,b in((5,2.6,7),(7,7,13),(9,13,45)):
        q=(Gs==maximum_filter(Gs,w))&(Gs>a)&(Gs<=b)&can;pk+=[(float(C[max(0,y-1):y+2,max(0,x-1):x+2].max()),x+wx+.5,y+wy+.5,int(WM_[y,x])) for y,x in zip(*np.nonzero(q))]
    top=lambda x,y:float(C[max(0,int(y-wy)-2):int(y-wy)+3,max(0,int(x-wx)-2):int(x-wx)+3].max())
    mp=[q for a in range(max(0,i-1),min(NX,i+2)) for b in range(max(0,j-1),min(NY,j+2)) for q in tiles[a][b]['t'] if wx<q[0]<wx+n and wy<q[1]<wy+n]
    mp=[q for q in mp if not len(STAT.query(Point(q[0],q[1]).buffer(3),'intersects'))];o=[];nm=len(mp)
    P=np.array([(x,y) for x,y,c in mp]) if mp else np.zeros((0,2));kt=cKDTree(P) if nm>1 else None
    for x,y,c in mp:
        if not(ox<=x<ox+1000 and oy<=y<oy+1000):continue
        h=top(x,y);d=kt.query((x,y),2)[0][1] if kt else 20;s_=max(1.1,h/(3.05 if c else 2.35)) if h>=2.5 else 1.1;s_=min(s_,max(1.6,.62*d+1.3)) if c==0 else s_;o.append((x,y,c,s_))
    a0=len(o);pk.sort(reverse=True);pk=[q for q in pk if not len(STAT.query(Point(q[1],q[2]).buffer(5),'intersects'))] if pk else pk
    if pk:
        A=np.array(pk);kp=choose(A[:,1]-ox,A[:,2]-oy,A[:,0],A[:,3]>0,P[:,0]-ox,P[:,1]-oy,nm)
        A=A[kp];near=cKDTree(A[:,1:3]).query(A[:,1:3],2)[0][:,1] if len(A)>1 else [20]*len(A);far=math.hypot(ox+800,oy-700)
        for (h,x,y,wd),d in zip(A,near):
            if not(ox<=x<ox+1000 and oy<=y<oy+1000):continue
            q=random.Random(int(x*7)*100003+int(y*7));u=random.Random((int(x//70)*31+int(y//70)*7717)).random();con=(u<(.07 if far<4200 else .62)) if wd else u<(.02 if far<3000 else .16)
            if wd and q.random()<.15:con=not con
            s_=h/3.05 if con else min(h/2.35,.66*min(d,12)+1.9);o.append((x,y,1 if con else 0,min(s_,10.5)))
    return t,o,a0,len(o)-a0
from scipy.spatial import cKDTree
PITG=[g.buffer(-1.5) for pr,m,g_ in mid['G'] if m==10 for g in polys(g_)];PIT=shapely.STRtree(PITG)
WTG=[g for pr,m,g_ in mid['G'] if m==9 for g in polys(g_)];TT={};q0=q1=0
with Pool(2) as Pl:
    for t,o,a,b in Pl.imap_unordered(trees,[(i,j) for i in range(NX) for j in range(NY)],chunksize=4):TT[t]=o;q0+=a;q1+=b
print('mapped trees',q0,'measured trees added',q1,'most in a tile',max(map(len,TT.values())))
# ---- footbridges on measured height
FE=collections.Counter((round(p[0]),round(p[1])) for i in range(NX) for j in range(NY) for ty,w,fl,c in tiles[i][j]['l'] if fl&1 for p in(c[0],c[-1]))
def deckz(c):
    # deck height above the sea: ground at both ends, measured in between, never a dip
    l=LineString(c);S=np.arange(0,l.length+3.9,4.);S=np.unique(np.minimum(S,l.length));P=np.array([l.interpolate(q).coords[0] for q in S]);A=[]
    for x,y in P:
        i,j=int(y-AY0),int(x-AX0);A.append(float(np.percentile(dom[i-1:i+2,j-1:j+2],40))/20)
    A=np.array(A);g=np.asarray(ground(P[:,0],P[:,1]));A=np.array([np.median(A[max(0,i-2):i+3]) for i in range(len(A))])
    # an end lies on the ground, unless another piece of bridge or open water follows
    def end(p,a,gd):return min(a,gd+9) if FE[round(p[0]),round(p[1])]>1 and a-gd>.5 else None if len(WTR.query(Point(*p),'intersects')) else float(gd)
    ea,eb=end(P[0],A[0],g[0]),end(P[-1],A[-1],g[-1]);ea,eb=(ea if ea is not None else eb if eb is not None else A[0]),(eb if eb is not None else ea if ea is not None else A[-1]);Ln=max(l.length,.1);lin=ea+(eb-ea)*S/Ln
    h=np.clip(A,lin-.3,lin+1.+.06*Ln);m=min(6,Ln/2);h=h+np.interp(S,[0,m,Ln-m,Ln],[ea-h[0],0,0,eb-h[-1]]);return P,np.clip(h-g,0,20)
ns=collections.Counter();chg=[]
LEV=pickle.load(open('lev.pkl','rb'));WAT=[g for pr,m,g in mid['G'] if m==9 for g in polys(g)];WT=shapely.STRtree(WAT);WL_={}
for x,y,ar,L in LEV:
    for k in WT.query(Point(x,y),'intersects'):WL_[k]=L
def wlev(p):
    # 0 = follow the terrain, otherwise level in centimetres + 1000
    q=p.representative_point();k=[k for k in WT.query(q,'intersects')]
    if not k:return 0
    if k[0] in WL_:return 0 if WL_[k[0]] is None else int(round(WL_[k[0]]*100))+1000
    return 1000 if WAT[k[0]].area>30000 else 0
def zc(v):return max(0,int(round((v+30)*20)))
out_={}
for i in range(NX):
    for j in range(NY):
        T=tiles[i][j];b=B();ox,oy=X0+i*TS,Y0+j*TS
        b.u(len(T['g']))
        for m,p in T['g']:
            b.c(m);
            if m==9:b.u(wlev(p))
            b.u(1+len(p.interiors))
            for r in [p.exterior,*p.interiors]:ring(b,list(r.coords),ox,oy)
        b.x=b.y=0;b.u(len(T['b']))
        for o,roof,rings,skv,faces in T['b']:
            q=roofs.get(o['_k']);lm=LOOK.get(o['_k'],{})
            if q:roof=5
            wi=lm.get('w',o['w']);ri=lm.get('r',o['r']);s=lm.get('s',o['s']);b.c(s);b.c(roof);b.c(wi);b.c(ri);b.u(dm(o['e']));b.u(dm(o['m']));b.u(dm(o['rh']))
            b.u(len(rings))
            for r in rings:
                cc=list(r.coords)[:-1];b.u(len(cc))
                for x,y in cc:b.p(dm(x-ox),dm(y-oy))
            ns[roof]+=1
            if roof==5:
                dx,dy=q['ox']-ox,q['oy']-oy;P=lambda x,y:b.p(dm(x+dx),dm(y+dy))
                b.c(int(round(q['main']/(math.pi/2)*250)));la=q['lathe'];b.c(1 if la else 0)
                if la:
                    for z in la:b.u(zc(z))
                    chg.append(max(la)-q['g']-o['e'])
                else:
                    b.u(len(q['planes']))
                    for A_,B_,C_ in q['planes']:b.z(round(A_*1000));b.z(round(B_*1000));b.z(round((C_-A_*dx-B_*dy)*100)) # height in centimetres at the tile corner
                    fc=[(k,orient(g,1.)) for k,L in q['faces'] for g in L];b.u(len(fc))
                    for k,g in fc:
                        b.u(k);rr=[g.exterior,*g.interiors];b.u(len(rr))
                        for r in rr:
                            cc=list(r.coords)[:-1];b.u(len(cc))
                            for x,y in cc:P(x,y)
                    # wall pieces: join straight runs
                    nxt=collections.defaultdict(list);E_=[]
                    for a,c,l0,l1,f in q['walls']:
                        if not f:a,c=c,a
                        E_.append((a,c,l0,l1));nxt[a,l0,l1].append(len(E_)-1)
                    used=set();prev={}
                    for t,(a,c,l0,l1) in enumerate(E_):
                        for u in nxt.get((c,l0,l1),()):prev.setdefault(u,t)
                    WL=[]
                    for t in sorted(range(len(E_)),key=lambda t:t in prev):
                        if t in used:continue
                        a,c,l0,l1=E_[t];used.add(t)
                        while True:
                            n_=[u for u in nxt.get((c,l0,l1),()) if u not in used]
                            if not n_:break
                            d=E_[n_[0]][1];cr=(c[0]-a[0])*(d[1]-a[1])-(c[1]-a[1])*(d[0]-a[0]);ln=math.dist(a,d)
                            if abs(cr)>.04*max(ln,.1) or (c[0]-a[0])*(d[0]-c[0])+(c[1]-a[1])*(d[1]-c[1])<0:break
                            c=d;used.add(n_[0])
                        WL.append((a,c,l0,l1))
                    b.u(len(WL))
                    for a,c,l0,l1 in WL:P(*a);P(*c);b.u(l0+1);b.u(l1+1)
                    chg.append(float(np.max([A_*(x-q['ox'])+B_*(y-q['oy'])+C_ for (k,g) in fc for x,y in [(g.representative_point().x+q['ox'],g.representative_point().y+q['oy'])] for A_,B_,C_ in [q['planes'][k]]]))-q['g']-o['e']-o['rh']*.5)
                b.u(len(q['boxes']))
                for x,y,hl,hw,z,z0 in q['boxes']:P(x,y);b.u(dm(hl));b.u(dm(hw));b.u(zc(z));b.u(zc(min(z0,z-.3)-.3))
            elif roof==1:
                b.u(len(skv))
                for x,y,h in skv:b.p(dm(x-ox),dm(y-oy));b.u(max(0,dm(h)))
                for q_,g in faces:
                    b.u(len(q_)*2+(1 if g else 0))
                    for z in q_:b.u(z)
            elif roof==2:
                d=o['rd'];d=CARD.get(str(d).upper(),num(d,None)) if d else None;b.c(255 if d is None else int(d%360/2))
        b.x=b.y=0;b.u(len(T['l']))
        for ty,w,fl,c in T['l']:
            zz=None
            if fl&1 and IN.contains(LineString(c)):c,zz=deckz(c);fl|=2
            b.c(ty);b.u(max(1,dm(w)));b.c(fl);b.u(len(c))
            for t,(x,y) in enumerate(c):
                b.p(dm(x-ox),dm(y-oy))
                if zz is not None:b.u(dm(zz[t]))
        t_=TT[i,j]
        b.x=b.y=0;t_.sort(key=lambda q:(int((q[1]-oy)//60),q[0]));b.u(len(t_))
        for x,y,c,s in t_:b.p(dm(x-ox),dm(y-oy));b.c(c+(8 if s else 0));s and b.u(round(s*20))
        b.x=b.y=0;b.u(len(T['a']))
        for x,y in T['a']:b.p(dm(x-ox),dm(y-oy))
        out_[f'{i}_{j}']=base64.b64encode(bytes(b.b)).decode()
print(ns,'tile MB',round(sum(map(len,out_.values()))/1e6,2));chg=np.array(chg);print('height changed by more than 3 m:',(np.abs(chg)>3).mean().round(2),'median abs',np.median(np.abs(chg)).round(1),len(chg))
import glob
for f in glob.glob(D+'/b*_*.json'):os.remove(f)
mxs=0
for I in range(7):
    for J in range(6):
        o={f'{i}_{j}':out_[f'{i}_{j}'] for i in range(I*3,min(NX,I*3+3)) for j in range(J*3,min(NY,J*3+3))};z='[\n'+',\n'.join(json.dumps([k,v]) for k,v in o.items())+'\n]';mxs=max(mxs,len(z));open(f'{D}/b{I}_{J}.json','w').write(z)
print('largest file MB',mxs/1e6)
exec("# roads"+tail.split("# roads")[1].split("pl=[[t['name']")[0])
os.system(f'ls -la {D}; du -sh {D}')

mt=json.load(open('meta0.json'));mt['pal']=[c if c!='-' else '#808080' for c in pal];json.dump(mt,open(D+'/meta.json','w'),ensure_ascii=False,separators=(',',':'))
