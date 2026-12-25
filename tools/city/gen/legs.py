import pickle,math,heapq,collections,sys,json,numpy as np
from scipy.spatial import cKDTree
A,W,N=pickle.load(open('raw.pkl','rb'));lines,ent,bikes=pickle.load(open('lines.pkl','rb'));RD=pickle.load(open('roads.pkl','rb'))
ndt={n[0]:n[1] for n in N}
# names for unnamed stops
named=[(l['c'][0],0) for l in []];P=[];Q=[]
from shapely.geometry import LineString
for l in lines:
    ls=LineString(l['c']);l['xy']=[ls.interpolate(s).coords[0] for s,_ in l['st']]
    for (s,n),q in zip(l['st'],l['xy']):
        if n:P.append(q);Q.append(n)
kt=cKDTree(P)
for l in lines:
    for k,((s,n),q) in enumerate(zip(l['st'],l['xy'])):
        if not n:
            d,i=kt.query(q);l['st'][k][1]=Q[i] if d<350 else {'T':'Sognsvann' if k in(0,len(l['st'])-1) and l['r']=='5' else 'Oslo'}.get(l['m'],'Stop')
            if d>=350:print('unnamed',l['m'],l['r'],k,round(d),q)
    if l['m']=='T':
        for k,q in enumerate(l['xy']):
            for nm,x,y in(('Tåsen',None,None),('Østhorn',-40,5274),('Holstein',-553,5647),('Kringsjå',-847,6034),('Hovseter',-5363,4050),('Østhorn',29,5161),('Holstein',-468,5590),('Kringsjå',-835,5926),('Hovseter',-5256,4063)):
                if x is not None and math.dist(q,(x,y))<60:l['st'][k][1]=nm
            if l['st'][k][1]=='Tåsen senter':l['st'][k][1]='Tåsen'
    for z in l['st']:
        if z[1]=='Stop':z[1]='Fornebu'
        z[1]=z[1].replace(' (B)','').replace(' (A)','')
    l['to']=l['st'][-1][1]
PV={'T':(19,1.2,8,240),'t':(12,1.3,7,120),'b':(11,1.3,7,150)}
def tt(l,i):
    v,a,dw,H=PV[l['m']];t=0;o=[0]
    for p,q in zip(l['st'][:-1],l['st'][1:]):
        d=q[0]-p[0];t+=dw+(d/v+v/a if d>v*v/a else 2*math.sqrt(max(d,0)/a));o.append(t)
    l['A']=o;l['H']=H;l['ph']=(i*37)%H;l['dw']=dw
for i,l in enumerate(lines):tt(l,i)
# departures of lines that share stops are spread out, so that vehicles do not bunch up
_done=collections.defaultdict(list)
def _key(q,m):return m,round(q[0]/30),round(q[1]/30)
for i in sorted(range(len(lines)),key=lambda i:-len(lines[i]['st'])):
    l=lines[i];H=l['H'];oth=[]
    for q,a in zip(l['xy'],l['A']):
        m,x,y=_key(q,l['m'])
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                for (Q,T) in _done.get((m,x+dx,y+dy),()):
                    if math.dist(Q,q)<25:oth.append((T-a)%H)
    if oth:
        o=np.array(oth);best=None
        for ph in range(0,H,2):
            d=np.abs((o-ph+H/2)%H-H/2);c=float(np.sum(np.maximum(0,32-d)**2))
            if best is None or c<best[0]:best=(c,ph)
        l['ph']=best[1]
    for q,a in zip(l['xy'],l['A']):_done[_key(q,l['m'])].append((tuple(q),l['ph']+a))

K={'motorway','motorway_link','trunk','trunk_link'}
CARK={'motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','unclassified','residential','living_street','service'}
SPD={'motorway':80,'trunk':70,'primary':50,'secondary':50,'tertiary':40,'unclassified':30,'residential':30,'living_street':15,'service':20}
def num(s,d):
    try:return float(str(s).split()[0])
    except:return d
import shapely
from shapely import STRtree
_mid=pickle.load(open('mid.pkl','rb'));_bp=[o['p'].buffer(-.35) for o in _mid['out'] if o['s']!=7 and o['m']<2.5 and o['e']>1 and o['p'].area>12];_bt=STRtree(_bp)
_seg=[(tuple(p),tuple(q)) for i,t,refs,c,cl in W if t.get('highway') in('footway','path','cycleway','steps','pedestrian') and 'bridge' not in t for p,q in zip(c[:-1],c[1:])]
_ls=shapely.linestrings(np.array(_seg));_q=_bt.query(_ls,'intersects');_L=shapely.length(shapely.intersection(_ls[_q[0]],np.array(_bp,dtype=object)[_q[1]]));BAD={_seg[i] for i in set(_q[0][_L>.8])};print('path pieces inside buildings',len(BAD))
walk=collections.defaultdict(list);car=collections.defaultdict(list);xy={};deg=collections.Counter()
for i,t,refs,c,cl in W:
    h=t.get('highway')
    if t.get('tunnel')=='building_passage' or t.get('covered')=='yes' and h in('footway','path','steps','corridor'):continue
    if not h or h in('construction','proposed','corridor','elevator','platform','raceway','razed','abandoned'):continue
    if t.get('indoor')=='yes' or num(t.get('level'),0)<0 and h!='steps' :continue
    tun=t.get('tunnel')=='yes';foot=h not in K and not(tun and h not in('footway','path','cycleway','pedestrian','steps')) and t.get('access') not in('no',)
    f={'steps':'s','pedestrian':'p','footway':'f','path':'f','cycleway':'c'}.get(h,'r')
    if tun and foot:foot=False
    ow=t.get('oneway');v=num(t.get('maxspeed'),SPD.get(h.replace('_link',''),30))
    chk=foot and h in('footway','path','cycleway','steps','pedestrian','service') and 'bridge' not in t
    if foot and num(t.get('layer'),0)<0 and h in('footway','path','steps','cycleway') and not tun and 'bridge' not in t:chk=True
    for a,b,p,q in zip(refs[:-1],refs[1:],c[:-1],c[1:]):
        if chk and (a_:=(tuple(p),tuple(q))) in BAD:
            xy[a]=tuple(p);xy[b]=tuple(q)
            if h!='service':continue
        d=math.dist(p,q);xy[a]=tuple(p);xy[b]=tuple(q)
        if foot:walk[a].append((b,d,f));walk[b].append((a,d,f))
        if h in CARK and t.get('access') not in('no','private'):
            u=min(v+12,85)/3.6*.96
            if ow!='-1':car[a].append((b,d/u+.15,d,tun))
            if ow not in('yes','true','1') and h!='motorway' and t.get('junction')not in('roundabout','circular') or ow=='-1':car[b].append((a,d/u+.15,d,tun))
wk=[k for k in walk];wt=cKDTree([xy[k] for k in wk]);
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
_a=sorted(set(car)|{e[0] for v in car.values() for e in v});_i={k:n for n,k in enumerate(_a)};_r=[(_i[k],_i[e[0]]) for k,v in car.items() for e in v];_r=np.array(_r)
_n,_l=connected_components(csr_matrix((np.ones(len(_r)),(_r[:,0],_r[:,1])),shape=(len(_a),)*2),connection='strong');_b=np.bincount(_l).argmax();ck=[k for k in _a if _l[_i[k]]==_b];ct=cKDTree([xy[k] for k in ck])
# largest connected component
seen=set();best=[]
for k in wk:
    if k in seen:continue
    st=[k];seen.add(k);co=[]
    while st:
        u=st.pop();co.append(u)
        for v,_,_ in walk[u]:
            if v not in seen:seen.add(v);st.append(v)
    if len(co)>len(best):best=co
main=set(best);mk=[k for k in wk if k in main];mt=cKDTree([xy[k] for k in mk]);print('walk nodes',len(wk),'main',len(mk))
import sys as _s;_s.path.insert(0,'/home/claude/city')
from base import ground as _gr
_ks=list(walk);_hz=dict(zip(_ks,_gr([xy[k][0] for k in _ks],[xy[k][1] for k in _ks]).tolist()))
for _u in _ks:walk[_u]=[(*e,max(-.2,min(.2,(_hz.get(e[0],_hz[_u])-_hz[_u])/max(e[1],3)))) for e in walk[_u]]
# hills: the same slowing and gaining as in the game
def fac(m,e):
    g=e[-1] if len(e)>3 else 0
    return max(.5,min(1.12,1-1.5*g)) if m=='foot' else max(.3,min(1.35,1-2.9*g))
SP={'foot':dict(r=3.4,f=3.4,c=3.4,p=3.4,s=2.6),'bike':dict(r=7.4,f=6.4,c=7.6,p=6,s=1.2),'skate':dict(r=6.4,f=5.6,c=6.4,p=6,s=1.6)}
def dj(src,adj,cost,dst=None,t0=0):
    D={src:t0};pr={};pq=[(t0,src)];done=set()
    while pq:
        d,u=heapq.heappop(pq)
        if u in done:continue
        done.add(u)
        if u==dst:break
        for e in adj[u]:
            nd=d+cost(e)
            if nd<D.get(e[0],1e18):D[e[0]]=nd;pr[e[0]]=u;heapq.heappush(pq,(nd,e[0]))
    return D,pr
def path(pr,s,t):
    o=[t]
    while o[-1]!=s:o.append(pr[o[-1]])
    return o[::-1]
# stops onto walk graph; metro through its entrances
stopn=collections.defaultdict(list);E=[tuple(e[0]) for e in ent];et=cKDTree(E)
for li,l in enumerate(lines):
    for si,q in enumerate(l['xy']):
        if l['m']=='T':
            ix=et.query_ball_point(q,230);pts=[E[i] for i in ix] or [q]
        else:pts=[q]
        for p in pts:
            d,i=mt.query(p);stopn[mk[i]].append((li,si,d/3.4+(9 if l['m']=='T' else 0),p))
def pt(src,dst,sp):
    # time-dependent search: ride from any stop reached; state = walk node
    D={src:0.};pr={};pq=[(0.,src)];done=set();got={}
    while pq:
        d,u=heapq.heappop(pq)
        if u in done:continue
        done.add(u)
        if u==dst:break
        for e in walk[u]:
            v,L,f=e[:3];n=d+L/sp[f]/fac('foot',e)
            if n<D.get(v,1e18):D[v]=n;pr[v]=(u,None);heapq.heappush(pq,(n,v))
        for li,si,ac,_ in stopn.get(u,()):
            l=lines[li];t=d+ac;arr=l['ph']+l['A'][si];k=math.ceil((t-arr-l['dw'])/l['H']);dep=arr+k*l['H']+l['dw']
            if got.get((li,k),99)<=si:continue
            got[li,k]=si
            for sj in range(si+1,len(l['st'])):
                ta=l['ph']+k*l['H']+l['A'][sj]
                for w,ac2 in back[li,sj]:
                    n=ta+ac2
                    if n<D.get(w,1e18):D[w]=n;pr[w]=(u,(li,si,sj,k,d,ta));heapq.heappush(pq,(n,w))
    return D,pr
BKN=sorted({mk[mt.query(tuple(b[0]))[1]] for b in bikes});back=collections.defaultdict(list)
for n,v in stopn.items():
    for li,si,ac,_ in v:back[li,si].append((n,ac))
def ptpath(pr,s,t):
    o=[]
    while t!=s:
        u,r=pr[t];o.append((u,t,r));t=u
    return o[::-1]
def snap(x,y):d,i=mt.query((x,y));return mk[i],d
def evalleg(a,b,verbose=True):
    s,_=snap(*a);t,_=snap(*b);r={}
    for m in('foot','bike','skate'):
        D,pr=dj(s,walk,lambda e:e[1]/SP[m][e[2]]/fac(m,e),t);r[m]=(D[t],path(pr,s,t))
    # cyclist: walk to a city bike station first
    F,pF=dj(s,walk,lambda e:e[1]/SP['foot'][e[2]]/fac('foot',e) if e[1]<900 else 1e9);B,pB=dj(t,walk,lambda e:e[1]/SP['bike'][e[2]]/fac('bike',e))
    k=min((n for n in BKN if n in F and n in B),key=lambda n:F[n]+B[n]);r['bike']=(F[k]+3+B[k],path(pF,s,k),path(pB,t,k)[::-1],F[k])
    # car: run to nearest street, drive, run in
    best=None
    da,ia=ct.query(xy[s],40);db,ib=ct.query(xy[t],80)
    Df,pf=dj(s,walk,lambda e:e[1]/3.4 if e[1]<900 else 1e9)
    Dt,ptt=dj(t,walk,lambda e:e[1]/3.4)
    st=min((ck[i] for i in ia if ck[i] in Df),key=lambda k:Df[k]);D,pr=dj(st,car,lambda e:e[1])
    c=[(D[k]+Dt[k]*1.15,k) for k in D if k in Dt and Dt[k]<420];tt_,e=min(c)
    r['car']=(Df[st]+3+tt_+(3 if Dt[e]>4 else 0),path(pf,s,st),path(pr,st,e),path(ptt,t,e)[::-1],Df[st],Dt[e])
    D,p=pt(s,t,SP['foot']);r['pt']=(D[t],ptpath(p,s,t))
    D,p=pt(s,t,SP['skate']);r['pts']=(D[t],ptpath(p,s,t))
    return r
PTS=dict(opera=(88,-150),palace=(-1150,728),mono=(-2845,1960),bislett=(-845,1650),olaf=(462,1435),nyd=(1172,4670),ull=(-790,4270),hans=(-486,1911),bot=(1120,980),eke=(520,-1240),hall=(-930,150),holm=(-4640,6000),grun=(300,900),aker=(-1190,40),fram=(-2790,-690),munch=(318,-430),maj=(-1965,2210))
if __name__=='__main__':
    pickle.dump((lines,ent,bikes),open('lines2.pkl','wb'))
    ch=sys.argv[1].split(',');tot=collections.Counter()
    for a,b in zip(ch[:-1],ch[1:]):
        r=evalleg(PTS[a],PTS[b]);d=math.dist(PTS[a],PTS[b])
        desc=' > '.join(f"{lines[x[2][0]]['m']}{lines[x[2][0]]['r']} {lines[x[2][0]]['st'][x[2][1]][1]}-{lines[x[2][0]]['st'][x[2][2]][1]}" for x in r['pt'][1] if x[2])
        print(f"{a:8}{b:8} {d/1000:.1f}km "+' '.join(f"{m}:{r[m][0]:.0f}" for m in('foot','skate','bike','car','pt','pts')),f"(car walk {r['car'][4]:.0f}+{r['car'][5]:.0f})",desc)
        for m in('foot','skate','bike','car','pt','pts'):tot[m]+=r[m][0]
        tot['best']+=min(r[m][0] for m in('bike','car','pt','pts'))
    print({k:round(v/60,1) for k,v in tot.items()},'minutes')
