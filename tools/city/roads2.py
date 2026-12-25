# bridge decks and ramps follow the measured surface; everything else lies on the terrain
import numpy as np,pickle,math,collections,copy
from shapely.geometry import box,LineString
from base import *
s=mm('dom_l');R=pickle.load(open('/home/claude/build/roads.pkl','rb'));B=box(X0+20,Y0+20,X0+W-20,Y0+H-20)
def deck(x,y,w=6.):
    r=max(1.,min(2.6,w/2-.3));k=int(np.ceil(r));yy,xx=np.mgrid[-k:k+1,-k:k+1];q=xx**2+yy**2<=r*r+.3;j=int(x-X0);i=int(y-Y0);v=s[np.clip(i+yy[q],0,H-1),np.clip(j+xx[q],0,W-1)];return float(np.percentile(v,40))/20
E=R['E'];nxy=R['nxy'];inb=lambda e:B.contains(LineString(e['c']));gr=lambda x,y:float(ground(x,y))
br_=lambda e:bool(e['f']&2 and not e['f']&4)
# measured profile along every street, in metres above the sea
bn=set()
for e in E:
    if br_(e) and len(e['c'])>1 and inb(e):bn|={e['a'],e['b']}
prof={};near=collections.defaultdict(list)
for k,e in enumerate(E):
    if len(e['c'])<2 or not inb(e) or e['f']&4 or not(br_(e) or e['a'] in bn or e['b'] in bn):continue
    c=np.array(e['c'],float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];S=np.arange(0,L[-1]+.01,3.);S=np.r_[S,L[-1]] if L[-1]-S[-1]>.5 else S
    x,y=np.interp(S,L,c[:,0]),np.interp(S,L,c[:,1]);g=np.array([gr(*q) for q in zip(x,y)]);A=np.array([deck(p,q,e['w']) for p,q in zip(x,y)])
    if not br_(e):A=np.where(np.abs(A-g)<.45,g,A)
    A=np.maximum(A,g);prof[k]=(S,A,g,c,L)
    for n,d in((e['a'],S),(e['b'],L[-1]-S)):
        if n in bn:near[n]+=A[d<13].tolist()
node={}
for n in bn:
    if not near[n]:continue
    g=gr(*nxy[n]);h=float(np.median(near[n]));node[n]=h if h>g+.45 else g
st=collections.Counter();E2=[]
for k,e in enumerate(E):
    e=dict(e);c=np.array(e['c'],float)
    if len(c)<2 or not inb(e):E2.append(e);continue
    br=br_(e);up=[n for n in(e['a'],e['b']) if n in node and node[n]>gr(*nxy[n])+.05]
    if k not in prof or not(br or up):
        if (np.array(e['z'])>.05).any():st['flattened']+=1
        e['z']=np.zeros(len(c));E2.append(e);continue
    S0,A0,g0,c,L=prof[k];Ln=L[-1]
    A=np.array([np.median(A0[max(0,i-3):i+4]) for i in range(len(A0))]);ga,gb=gr(*c[0]),gr(*c[-1]);ea=node.get(e['a'],ga if not br else A[0]);eb=node.get(e['b'],gb if not br else A[-1])
    T=sorted(set([round(q,3) for q in [*L.tolist(),*np.arange(0,Ln,6.).tolist()]]));T=np.array([T[0],*[q for a_,q in zip(T[:-1],T[1:]) if q-a_>.4 or np.abs(L-q).min()<.002]]);P=np.c_[np.interp(T,L,c[:,0]),np.interp(T,L,c[:,1])];g=np.array([gr(*q) for q in P]);lin=ea+(eb-ea)*T/max(Ln,.1)
    if br:h=np.interp(T,S0,A);h=np.clip(h,lin-.35,lin+.9+.035*Ln)
    else: # a street next to a bridge comes down to the terrain within a few metres
        h=g.copy()
        for n,d in((e['a'],T),(e['b'],Ln-T)):
            if n in up:h=np.maximum(h,np.minimum(node[n],g+(node[n]-gr(*nxy[n]))*np.clip(1-d/min(28,Ln),0,1)))
    m=min(9,Ln/2);h=h+np.interp(T,[0,m,Ln-m,Ln],[ea-h[0],0,0,eb-h[-1]]) if Ln>.5 else lin
    z=np.maximum(0,h-g)
    if z.max()<.4:z[:]=0
    cr=[int(np.argmin(np.abs(T-L[i]))) for i in e['cr']]
    st['raised' if z.max()>0 else 'on ground']+=1;e['c']=P;e['z']=z;e['cr']=cr;E2.append(e)
print(st,'nodes',sum(v>gr(*nxy[n])+.05 for n,v in node.items()));q=[e for e in E2 if (np.array(e['z'])>0).any() and inb(e)]
for e in q[:8]:print(e['k'],e['f'],np.round(e['z'],1).tolist()[:12])
R2=dict(R);R2['E']=E2;pickle.dump(R2,open('roads2.pkl','wb'))
