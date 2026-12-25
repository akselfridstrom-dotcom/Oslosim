import sys;sys.argv=['x']
exec(open('legs.py').read().split("if __name__")[0])
import shapely
from shapely import STRtree,Point
CH=['opera','palace','mono','maj','ull','hans','olaf','bot','eke','munch','hall']
NM=dict(opera='Opera House',palace='Royal Palace',mono='the Monolith',maj='Majorstuen',ull='Ullevaal Stadion',hans='St. Hanshaugen',olaf='Olaf Ryes plass',bot='Botanical Garden',eke='Ekebergparken',munch='Munch Museum',hall='City Hall')
mid=pickle.load(open('mid.pkl','rb'));bt=STRtree([o['p'] for o in mid['out']])
es=[e for e in RD['E'] if e['k']<=8 and not e['f']&4];zt_=STRtree([LineString(e['c']) for e in es])
def zat(x,y):
    P=Point(x,y);ix=zt_.query(P,'dwithin',distance=1.5);b=0
    for j in ix:
        ls=zt_.geometries[j];s=ls.project(P);e=es[j];cs=np.r_[0,np.cumsum(np.hypot(*np.diff(e['c'],axis=0).T))];b=max(b,float(np.interp(s,cs,e['z'])))
    return b
def sample(seg,f=1.0):
    # seg: [(t,x,y,mode)] -> every 2 s
    T=np.array([s[0] for s in seg]);X=np.array([s[1] for s in seg]);Y=np.array([s[2] for s in seg]);M=[s[3] for s in seg]
    o=[];n=int(T[-1]//2)+1
    for k in range(n+1):
        t=min(k*2,T[-1]);i=min(len(T)-1,int(np.searchsorted(T,t,side='left')));x=float(np.interp(t,T,X));y=float(np.interp(t,T,Y));m=M[i];o+=[round(x*10),round(y*10),round(zat(x,y)*10) if m not in(4,5) else 0,m]
    return o
legs=[];tot=collections.Counter()
for a,b in zip(CH[:-1],CH[1:]):
    r=evalleg(PTS[a],PTS[b]);s,_=snap(*PTS[a]);t,_=snap(*PTS[b])
    def walkseg(p,t0,sp,mode):
        o=[(t0,*xy[p[0]],mode)]
        for u,v in zip(p[:-1],p[1:]):
            e=next(e for e in walk[u] if e[0]==v);t0+=e[1]/SP[sp][e[2]]/fac(sp,e);o.append((t0,*xy[v],mode))
        return o
    bike=walkseg(r['bike'][1],0,'foot',0);bike+=walkseg(r['bike'][2],bike[-1][0]+3,'bike',1)
    c=r['car'];seg=walkseg(c[1],0,'foot',0);t0=seg[-1][0]+3
    pc=c[2];q=[(t0,*xy[pc[0]],3)]
    for u,v in zip(pc[:-1],pc[1:]):
        e=min((e for e in car[u] if e[0]==v),key=lambda e:e[1]);t0+=e[1];q.append((t0,*xy[v],5 if e[3] else 3))
    seg+=q
    if len(c[3])>1:seg+=walkseg(c[3],t0+3,'foot',0)[0:]
    com=[];ride=[];t0=0
    for u,v,x in r['pt'][1]:
        if x is None:
            e=min((e for e in walk[u] if e[0]==v),key=lambda e:e[1]);com+=[(t0,*xy[u],0)];t0+=e[1]/SP['foot'][e[2]]/fac('foot',e);com.append((t0,*xy[v],0))
        else:
            li,si,sj,k,d,ta=x;l=lines[li];ls=LineString(l['c']);T0=l['ph']+k*l['H'];com.append((t0,*xy[u],0))
            for z in range(si,sj+1):
                ar=T0+l['A'][z];p=l['xy'][z];com.append((max(ar if z>si else ar+l['dw'],t0+.01),*p,4))
                if z<sj:
                    for g in(.25,.5,.75):
                        w=ls.interpolate(l['st'][z][0]+(l['st'][z+1][0]-l['st'][z][0])*g);com.append((T0+l['A'][z]+l['dw']+(l['A'][z+1]-l['A'][z]-l['dw'])*g,w.x,w.y,4))
                if z<sj:com[-4 if z<sj else -1]=com[-4]
            ride.append([l['m'],l['r'],l['to'],l['st'][si][1],l['st'][sj][1]])
            t0=next(ac for n,ac in back[li,sj] if n==v)+ta;com.append((t0,*xy[v],0))
    com.sort(key=lambda q:q[0])
    d=math.dist(xy[s],xy[t]);L=sum(math.dist(xy[u],xy[v]) for u,v in zip((r['bike'][1]+r['bike'][2])[:-1],(r['bike'][1]+r['bike'][2])[1:]))
    ins=[bool(len(bt.query(Point(xy[z]),'within'))) for z in(s,t)]
    legs.append(dict(a=NM[a],b=NM[b],s=[round(q,1) for q in xy[s]],e=[round(q,1) for q in xy[t]],km=round(L/1000,1),est=dict(foot=round(r['foot'][0]),bike=round(bike[-1][0]),car=round(seg[-1][0]),pt=round(com[-1][0])),ride=ride,riv=[[round(bike[-1][0]*1.0),sample(bike)],[round(seg[-1][0]),sample(seg)],[round(com[-1][0]),sample(com)]]))
    print(a,b,round(L),{m:round(r[m][0]) for m in('foot','skate','bike','car','pt','pts')},'in building',ins,ride)
    for m in('foot','skate','bike','car','pt','pts'):tot[m]+=r[m][0]
    tot['best']+=min(r[m][0] for m in('bike','car','pt','pts'))
print({k:round(v/60,1) for k,v in tot.items()},'km',sum(l['km'] for l in legs))
D='/home/claude/site3/data/'
json.dump(dict(legs=legs),open(D+'race.json','w'),ensure_ascii=False,separators=(',',':'))
o=[]
for l in lines:
    q=np.round(l['c']*10).astype(int);z=np.round(np.array(l['z'])*10).astype(int);d=np.vstack([q[:1],np.diff(q,axis=0)])
    o.append(dict(m=l['m'],r=l['r'],to=l['to'],p=[int(v) for v in d.ravel()],z=[int(v) for v in z] if z.max()>2 else 0,u=''.join(map(str,l['u'])) if max(l['u']) else 0,st=[[round(s),n] for s,n in l['st']],ph=l['ph']))
def ok(p):return -7000<p[0]<12000 and -8000<p[1]<8000
json.dump(dict(pv=PV,lines=o,ent=[[round(e[0][0]),round(e[0][1])] for e in ent if ok(e[0])],bikes=[[round(b[0][0],1),round(b[0][1],1)] for b in bikes if ok(b[0])]),open(D+'transit.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print(os.path.getsize(D+'race.json'),os.path.getsize(D+'transit.json'))
