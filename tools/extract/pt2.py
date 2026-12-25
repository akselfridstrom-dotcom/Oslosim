import shapely.ops,pickle,json,math,collections,re,numpy as np,shapely
from shapely import STRtree,LineString,Point
rel,nd,ways,ent,bikes=pickle.load(open('pt.pkl','rb'));R=pickle.load(open('roads.pkl','rb'))
X0,Y0,X1,Y1=-6990,-7990,11990,7990
def assemble(mem):
    out=[];refs=[]
    W=[ways[m[1]] for m in mem if m[0]=='w' and m[2] in('','forward','backward','route') and m[1] in ways and len(ways[m[1]][0])>1]
    gaps=0
    for k,(r,c,t) in enumerate(W):
        r=list(r);c=[tuple(p) for p in c];closed=r[0]==r[-1]
        nxt=set(W[k+1][0]) if k+1<len(W) else set()
        if closed:
            r=r[:-1];c=c[:-1]
            if refs and refs[-1] in r:i=r.index(refs[-1])
            else:i=0
            r=r[i:]+r[:i];c=c[i:]+c[:i]
            j=next((q for q,n in enumerate(r) if q>0 and n in nxt),len(r)-1);r=r[:j+1];c=c[:j+1]
        else:
            if refs:
                if r[0]==refs[-1]:pass
                elif r[-1]==refs[-1]:r.reverse();c.reverse()
                elif refs[-1] in r:  # joins mid-way
                    i=r.index(refs[-1])
                    a=(r[i:],c[i:]);b=(r[:i+1][::-1],c[:i+1][::-1])
                    r,c=a if (a[0][-1] in nxt or not b[0][-1] in nxt) else b
                else:
                    gaps+=1
                    if math.dist(c[-1],out[-1])<math.dist(c[0],out[-1]):r.reverse();c.reverse()
            elif r[0] in nxt and r[-1] not in nxt:r.reverse();c.reverse()
            # leave at the node that the next way shares, when that is inside
            if nxt and r[-1] not in nxt:
                j=[q for q,n in enumerate(r) if n in nxt and q>0]
                if j:r=r[:j[-1]+1];c=c[:j[-1]+1]
        if refs and r[0]==refs[-1]:r=r[1:];c=c[1:]
        refs+=r;out+=c
    return np.array(out),gaps
kidx={'tram':(11,),'subway':(13,),'bus':tuple(range(0,10))}
trees={}
for m,ks in kidx.items():
    es=[e for e in R['E'] if e['k'] in ks and not (m=='bus' and e['f']&4 and False) and len(e['c'])>1];trees[m]=(es,STRtree([LineString(e['c']) for e in es]))
def zt(m,p):
    es,t=trees[m];P=Point(p);ix=t.query(P,'dwithin',distance=6)
    if not len(ix):return 0,0,6.
    j=min(ix,key=lambda j:t.geometries[j].distance(P));e=es[j];ls=t.geometries[j];s=ls.project(P);cs=np.r_[0,np.cumsum(np.hypot(*np.diff(e['c'],axis=0).T))]
    return float(np.interp(s,cs,e['z'])),1 if e['f']&4 else 0,e['w']/ (4 if not e['f']&1 else 1000)
BUS={'20','21','28','30','31','34','37','54','60','74'}
pick=[]
for t in('subway','tram','bus'):
    g=collections.defaultdict(list)
    for r in rel:
        if r[1]['route']==t and re.fullmatch(r'\d+',r[1].get('ref','')) and r[1].get('network')=='Ruter' and (t!='bus' or r[1]['ref'] in BUS):
            p,gp=assemble(r[2]);S=[m[1] for m in r[2] if m[0]=='n' and m[2].startswith('stop') and m[1] in nd]
            if len(p)>10 and len(S)>5:g[r[1]['ref']].append((r,p,gp,S))
    for ref,L in sorted(g.items(),key=lambda q:int(q[0])):
        L.sort(key=lambda q:-len(q[3]));a=L[0]
        A,B=nd[a[3][0]][0],nd[a[3][-1]][0]
        b=min(L[1:],key=lambda q:math.dist(nd[q[3][0]][0],B)+math.dist(nd[q[3][-1]][0],A)-len(q[3])*5)
        pick+=[(t,ref,a),(t,ref,b)]
lines=[]
for t,ref,(r,p,gp,S) in pick:
    # keep only the part inside the map
    ls0=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    # simplify with stops
    ls=LineString(p);s=0;st=[]
    for n in S:
        q=Point(nd[n][0]);nm=nd[n][1].get('name','')
        # monotone projection: search ahead of the last stop
        cand=[];best=None
        for i in range(len(p)-1):
            if ls0[i+1]<s:continue
            a,b=p[i],p[i+1];d=b-a;l2=d@d or 1e-9;u=min(1,max(0,((q.x-a[0])*d[0]+(q.y-a[1])*d[1])/l2));ds=math.hypot(q.x-a[0]-d[0]*u,q.y-a[1]-d[1]*u);sp=ls0[i]+u*math.sqrt(l2)
            if sp<s-1:continue
            if best is None or ds<best[0]-.5:best=(ds,sp)
            if best and best[0]<12 and sp>best[1]+900:break
        if best and best[0]<60:st.append([best[1],nm]);s=best[1]+20
    ins=[i for i,(a,_) in enumerate(st) if (lambda P:X0<P.x<X1 and Y0<P.y<Y1)(ls.interpolate(a))]
    st=st[ins[0]:ins[-1]+1]
    sub=shapely.ops.substring(ls,st[0][0],st[-1][0]) if hasattr(shapely,'ops') else None
    s0=st[0][0];c=np.array(shapely.simplify(sub,.3).coords)
    # densify to 40 m for heights
    o=[c[0]]
    for a,b in zip(c[:-1],c[1:]):
        n=max(1,int(math.ceil(math.dist(a,b)/40)));o+=[a+(b-a)*k/n for k in range(1,n+1)]
    c=np.array(o);Z=[zt(t,q) for q in c]
    if t=='bus': # keep right in the lane
        d=np.gradient(c,axis=0);d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];off=np.array([z[2] for z in Z]);off[off>4]=3;c=c+np.column_stack([d[:,1],-d[:,0]])*off[:,None]
    raw=LineString(o);L1=raw.length;scale=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];Lr=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(o),axis=0).T))]
    stops=[[round(float(np.interp((a-s0)/(st[-1][0]-s0)*Lr[-1],Lr,scale)),1),n] for a,n in st]
    lines.append(dict(m={'subway':'T','tram':'t','bus':'b'}[t],r=ref,to=st[-1][1],c=c,z=[z[0] for z in Z],u=[z[1] for z in Z],st=stops,len=scale[-1],gap=gp))
    print(t,ref,st[0][1],'->',st[-1][1],'stops',len(st),'km',round(scale[-1]/1000,1),'gaps',gp,'tunnel%',round(100*np.mean([z[1] for z in Z])),'maxjump',round(max(np.hypot(*np.diff(c,axis=0).T))),'names?',sum(1 for q in st if not q[1]))
pickle.dump((lines,ent,bikes),open('lines.pkl','wb'))
