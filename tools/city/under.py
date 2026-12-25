import pickle,numpy as np,math,shapely,collections
from shapely.geometry import LineString,Point,box
from base import *
out=pickle.load(open('/home/claude/build/mid.pkl','rb'))['out'];R=pickle.load(open('roads2.pkl','rb'));roofs=pickle.load(open('roofs.pkl','rb'));dom=mm('dom_l')
raw=pickle.load(open('/home/claude/build/raw.pkl','rb'))
P=[o['p'] for o in out];T=shapely.STRtree(P);gr=lambda x,y:float(ground(x,y));B=box(X0+30,Y0+30,X0+W-30,Y0+H-30)
hit=collections.defaultdict(list)
for e in R['E']:
    if len(e['c'])<2 or e['f']&4 or e['k']>7:continue
    l=LineString(e['c'])
    if not B.contains(l):continue
    band=l.buffer(max(.6,e['w']/2-.4),cap_style='flat')
    for k in T.query(band,'intersects'):
        a=P[k].intersection(band).area
        if a>1.5:hit[k].append((e['i'] if 'i' in e else -1,a,e,l))
print('buildings touching streets',len(hit));c=collections.Counter();rows=[]
def roofz(q,x,y):
    if q is None or q['lathe']:return None
    pt=Point(x-q['ox'],y-q['oy']);
    for k,L in q['faces']:
        for g in L:
            if g.covers(pt):
                A,B_,C=q['planes'][k];return A*(x-q['ox'])+B_*(y-q['oy'])+C
    return None
for k,L in hit.items():
    for i,a,e,l in L:
        I=P[k].intersection(l)
        if I.is_empty:c['edge only']+=1;rows.append((k,'edge',a,e,None));continue
        clr=[];zz=[]
        for t in(.1,.3,.5,.7,.9):
            q=I.interpolate(t,normalized=True) if I.geom_type=='LineString' else I.representative_point();x,y=q.x,q.y
            s=l.project(q);cc=np.array(e['c'],float);S=np.r_[0,np.cumsum(np.hypot(*np.diff(cc[:,:2],axis=0).T))];z=float(np.interp(s,S,np.array(e['z'],float)));g=gr(x,y);h=roofz(roofs.get(k),x,y)
            if h is None:h=g+out[k]['e']
            clr.append(h-(g+z));zz.append(z)
        m=float(np.median(clr));z=max(zz);rows.append((k,'through',a,e,m));c[('raised' if z>1 else 'ground',e['k']<=6,bool(e['f']&8),'below deck' if m<-1 else 'level' if m<2.6 else 'low' if m<4 else 'over')]+=1
for q,n in sorted(c.items(),key=str):print(q,n)
pickle.dump([(k,t,a,e['k'],e['f'],e['w'],m,P[k].representative_point().coords[0],P[k].area,raw and out[k].get('e'),out[k].get('m')) for k,t,a,e,m in rows],open('under.pkl','wb'))
for r in sorted([r for r in rows if r[4] is not None and r[4]<2.6 and r[3]['k']<=6],key=lambda r:-r[2])[:25]:p=P[r[0]].representative_point();print(round(p.x),round(p.y),'k',r[3]['k'],'f',r[3]['f'],'overlap',round(r[2]),'area',round(P[r[0]].area),'clear',round(r[4],1),'zmax',round(max(r[3]['z']),1),out[r[0]]['e'],out[r[0]]['m'])
