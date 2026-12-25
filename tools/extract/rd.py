# road / tram / rail graph
import pickle,shapely,math,re,json,collections,heapq,time,numpy as np
from shapely import STRtree,Point,LineString,box
A,W,N=pickle.load(open('raw.pkl','rb'));mid=pickle.load(open('mid.pkl','rb'))
X0,Y0,NX,NY,TS=-7000,-8000,19,16,1000;BB=box(X0,Y0,X0+NX*TS,Y0+NY*TS)
def num(s,d=None):
    m=re.search(r'-?\d+(?:[.,]\d+)?',str(s)) if s is not None else None
    return float(m.group().replace(',','.')) if m else d
CL={'motorway':0,'motorway_link':1,'trunk':1,'trunk_link':2,'primary':2,'primary_link':3,'secondary':3,'secondary_link':3,'tertiary':4,'tertiary_link':4,'unclassified':5,'residential':5,'living_street':6,'service':7,'pedestrian':8,'busway':9,'track':10}
SP={0:80,1:70,2:50,3:50,4:40,5:30,6:15,7:20,8:10,9:40,10:15}
ndt={n[0]:n[1] for n in N}
ways=[]
for i,t,refs,c,cl in W:
    hw,rw=t.get('highway'),t.get('railway')
    k=CL.get(hw)
    if k is None:
        if rw=='tram':k=11
        elif rw=='rail' or rw=='narrow_gauge' or rw=='light_rail':k=12
        elif rw=='subway':k=13
        else:continue
    if t.get('area')=='yes':continue
    if hw=='service' and t.get('location')=='underground':continue
    if t.get('indoor')=='yes':continue
    ways.append((i,t,refs,c,k))
print('ways',len(ways))
use=collections.Counter()
for i,t,refs,c,k in ways:
    for r in refs:use[(k>10,r)]+=1
    use[(k>10,refs[0])]+=1;use[(k>10,refs[-1])]+=1
bp=[o['p'] for o in mid['out'] if o['s']!=7 and o['m']<3.5 and o['p'].area>25];bt=STRtree(bp)
bigp=[o['p'] for o in mid['out'] if o['c'] in(2,3,7) and o['p'].area>250];bigt=STRtree(bigp)
surf=[(LineString(c),k,num(t.get('layer'),0),t) for i,t,r,c,k in ways if t.get('tunnel') is None]
surft=STRtree([s[0] for s in surf])
names=[''];nidx={'':0};E=[];nodes={};nxy=[];nz=[];nf=[]
def node(key,xy):
    if key not in nodes:
        nodes[key]=len(nxy);nxy.append(xy);nz.append(0.);nf.append(0)
    return nodes[key]
bz={}
for i,t,refs,c,k in ways:
    if not BB.intersects(LineString(c)):continue
    lay=num(t.get('layer'),0);br='bridge' in t and t['bridge']!='no'
    tn=t.get('tunnel');tun=tn in('yes','avalanche_protector') ; pas=tn=='building_passage' or t.get('covered')=='yes'
    if lay<0 and not tun and not pas and k>10 and t.get('location')=='underground':tun=True
    ls=LineString(c);h=0
    if br and not tun:
        h=.35
        for j in surft.query(ls,'crosses'):
            s=surf[j]
            if s[2]<lay and s[1] not in(8,) and s[3].get('service')not in('driveway',):h=max(h,5.6*min(lay,2) if lay>0 else 5.6)
        if h<1 and ls.length>90 and k<6:h=3
    one=t.get('oneway');rv=one=='-1';ow=one in('yes','true','1','-1') or k==0 or t.get('junction')in('roundabout','circular') or k==11
    if one=='no':ow=False
    if rv:refs=refs[::-1];c=c[::-1]
    hw=t.get('highway','')
    lanes=num(t.get('lanes'));w=num(t.get('width'))
    if lanes is None:lanes=(2 if k<=1 else 1) if ow else 2
    if k<=10:
        if w is None or w<2 or w>30:
            if k==7:w={'driveway':3.,'parking_aisle':5.5,'alley':3.4}.get(t.get('service'),4.2)
            elif k==8:w=7
            elif k==9:w=3.6*max(1,lanes if 'lanes' in t else (1 if ow else 2))
            elif k==10:w=3
            elif k==6:w=5
            else:
                lw={0:3.7,1:3.6,2:3.4,3:3.3,4:3.2,5:3.}[k];w=lanes*lw+{0:2,1:1.4,2:1,3:.8,4:.6,5:.4}[k]
    else:w={11:2.6,12:3.2,13:3.}[k]
    side=0
    # fit between buildings
    if k<=10 and not tun and not pas and k not in(0,1):
        L=ls.length;m=max(2,int(L/12));P=shapely.line_interpolate_point(ls,np.linspace(.08,.92,m),normalized=True)
        ix,ds=bt.query_nearest(P,max_distance=20,return_distance=True,all_matches=False)
        if len(ds):
            q=np.quantile(ds,.12)
            if q<.3:pas=pas or (ds<.3).mean()>0
            else:
                w=max(min(w,2*q-.6),2.4)
        if 2<=k<=6 and t.get('sidewalk')not in('no','none') :
            ib,db=bigt.query_nearest(P,max_distance=32,return_distance=True,all_matches=False)
            if len(ib[0] if ib.ndim>1 else ib)>m*.35 or k<5:
                av=(np.quantile(ds,.2) if len(ds) else 20)-w/2-.15
                side=max(0,min(2.6 if k<5 else 2.2,av))
                if side<.6:side=0
    nm=t.get('name','') or ''
    if nm not in nidx:nidx[nm]=len(names);names.append(nm)
    spd=num(t.get('maxspeed'),SP.get(k,50))
    fl=(1 if ow else 0)|(2 if br else 0)|(4 if tun else 0)|(8 if pas else 0)|(16 if t.get('surface')in('sett','cobblestone','unhewn_cobblestone') else 0)|(32 if t.get('surface')in('gravel','fine_gravel','unpaved','dirt','ground','compacted') else 0)|(64 if t.get('service') in('driveway','parking_aisle','yard','siding','spur') or t.get('access')in('private','no') else 0)|(128 if hw.endswith('_link') else 0)
    # split at junctions
    rail=k>10;st=0
    for q in range(1,len(refs)):
        if q==len(refs)-1 or use[(rail,refs[q])]>1:
            a,b=node((rail,refs[st]),c[st]),node((rail,refs[q]),c[q])
            cr=[r-st for r in range(st,q+1) if ndt.get(refs[r],{}).get('highway')=='crossing' and ndt[refs[r]].get('crossing:markings')!='no' and ndt[refs[r]].get('crossing')!='unmarked']
            for r in(st,q):
                if ndt.get(refs[r],{}).get('highway')=='traffic_signals':nf[node((rail,refs[r]),c[r])]|=1
            E.append(dict(a=a,b=b,k=k,w=w,s=side,l=int(lanes),n=nidx[nm],v=spd,f=fl,c=c[st:q+1],h=h,cr=cr))
            st=q
# elevation: bridge decks, ramped down along connected roads
SL=lambda e:.05 if e['k']>10 else .03 if e['f']&2 else .085
adj=collections.defaultdict(list)
for j,e in enumerate(E):
    e['L']=float(np.hypot(*np.diff(e['c'],axis=0).T).sum());adj[e['a']].append(j);adj[e['b']].append(j)
z=np.zeros(len(nxy))
pq=[]
for e in E:
    if e['h']>0:
        for n in(e['a'],e['b']):
            if e['h']>z[n]:z[n]=e['h'];heapq.heappush(pq,(-e['h'],n))
while pq:
    d,n=heapq.heappop(pq);d=-d
    if d<z[n]-1e-6:continue
    for j in adj[n]:
        e=E[j]
        if e['f']&4 or e['h']>=d:continue
        m=e['b'] if e['a']==n else e['a'];nzv=max(e['h'],d-e['L']*SL(e))
        if nzv>z[m]+.02:z[m]=nzv;heapq.heappush(pq,(-nzv,m))
tot=0
for e in E:
    c=e['c']
    if e['k']<=10 or True:
        # simplify but keep crossings
        keep=set([0,len(c)-1]+e['cr']);ks=sorted(keep);idx=[]
        for a,b in zip(ks[:-1],ks[1:]):
            seg=c[a:b+1];s=np.array(shapely.simplify(LineString(seg),.22).coords) if len(seg)>2 else seg
            sel=[a+int(np.argmin(np.hypot(*(seg-p).T))) for p in s];idx+=sel[:-1]
        idx.append(len(c)-1);idx=sorted(set(idx));e['cr']=[idx.index(r) for r in e['cr']];c=e['c']=c[idx]
    sl=SL(e)
    # insert points on ramps so height profile is right
    za,zb=z[e['a']],z[e['b']]
    if e['f']&4:za=zb=0;e['h']=0
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];L=s[-1]
    if True:
        h=e['h'];cuts=[q for q in((za-h)/sl,L-(zb-h)/sl,(za-zb+sl*L)/2/sl) if 1<q<L-1 and (za>h+.1 or zb>h+.1)]
        for q in cuts:
            j=int(np.searchsorted(s,q))
            if min(abs(s-q))<1:continue
            f=(q-s[j-1])/(s[j]-s[j-1]);c=np.insert(c,j,c[j-1]+f*(c[j]-c[j-1]),0);s=np.insert(s,j,q);e['cr']=[r+(r>=j) for r in e['cr']]
        Z=np.maximum(e['h'],np.maximum(za-s*sl,zb-(L-s)*sl))
    e['c']=c;e['z']=Z;tot+=len(c)
# trams follow the deck of the road they run in
rl=[(LineString(e['c']),e) for e in E if e['k']<=9 and not e['f']&4 and len(e['c'])>1];rt=STRtree([r[0] for r in rl])
def zat(e,p):
    ls=LineString(e['c']);s=ls.project(p);cs=np.r_[0,np.cumsum(np.hypot(*np.diff(e['c'],axis=0).T))];return float(np.interp(s,cs,e['z']))
for e in E:
    if e['k']==11 and not e['f']&4:
        for q,pt in enumerate(e['c']):
            p=Point(pt);ix=rt.query(p,'dwithin',distance=3.5)
            if len(ix):e['z'][q]=max(e['z'][q] if e['h']>1 else 0,max(zat(rl[j][1],p) for j in ix))
print('edges',len(E),'nodes',len(nxy),'pts',tot,'names',len(names),'elevated',sum(1 for e in E if max(e['z'])>1),'passages',sum(1 for e in E if e['f']&8),collections.Counter(e['k'] for e in E))
for q in('Karl Johans gate','Trondheimsveien','Dronning Eufemias gate','Bygdøy allé'):
    s=[e for e in E if names[e['n']]==q];print(q,len(s),np.round(np.mean([e['w'] for e in s]),1),np.round(np.mean([e['s'] for e in s]),1))
pickle.dump(dict(E=E,nxy=np.array(nxy),nf=nf,names=names),open('roads.pkl','wb'),4)
