# takes away what the measurement shows as roof but really is a street or bare ground lying on top of a structure
import pickle,numpy as np,math,shapely,collections
from shapely.geometry import LineString,Point,box,Polygon
from shapely.affinity import translate
from base import *
out=pickle.load(open('/home/claude/build/mid.pkl','rb'))['out'];R=pickle.load(open('roads2.pkl','rb'));roofs=pickle.load(open('roofs.pkl','rb'))
P=[o['p'] for o in out];T=shapely.STRtree(P);gr=lambda x,y:float(ground(x,y));B=box(X0+30,Y0+30,X0+W-30,Y0+H-30)
polys=lambda g:[] if g.is_empty else [g] if g.geom_type=='Polygon' else [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon']
lines=lambda g:[] if g.is_empty else [g] if g.geom_type=='LineString' else [q for q in getattr(g,'geoms',[]) if q.geom_type=='LineString']
def faces(q):
    for k,L in q['faces']:
        for g in L:yield k,g
def hz(q,k,x,y):A,B_,C=q['planes'][k];return A*(x-q['ox'])+B_*(y-q['oy'])+C
# 1 structures level with the terrain
flat=[]
for k,q in roofs.items():
    if q['lathe']:continue
    d=[];w=[]
    for f,g in faces(q):
        c=g.representative_point();x,y=c.x+q['ox'],c.y+q['oy'];d.append(hz(q,f,x,y)-gr(x,y));w.append(g.area)
    if d and np.average(d,weights=w)<.75 and max(d)<1.3 and not any(b[4]-b[5]>1.5 for b in q['boxes']):flat.append(k)
print('level with the ground',len(flat),'area',round(sum(P[k].area for k in flat)))
# 2 street corridors through a structure whose top is the street itself
cor=collections.defaultdict(list)
for e in R['E']:
    if len(e['c'])<2 or e['f']&4 or e['k']>7:continue
    l=LineString(np.array(e['c'],float)[:,:2])
    if not B.contains(l):continue
    cc=np.array(e['c'],float);S=np.r_[0,np.cumsum(np.hypot(*np.diff(cc[:,:2],axis=0).T))]
    for k in T.query(l,'intersects'):
        q=roofs.get(k)
        if q is None or q['lathe']:continue
        I=P[k].intersection(l)
        for s in lines(I):
            cl=[]
            for t in np.linspace(.05,.95,max(3,int(s.length/4))):
                p=s.interpolate(t,normalized=True);z=float(np.interp(l.project(p),S,np.array(e['z'],float)));lp=Point(p.x-q['ox'],p.y-q['oy'])
                for f,g in faces(q):
                    if g.covers(lp):cl.append(hz(q,f,p.x,p.y)-gr(p.x,p.y)-z);break
            if cl and np.median(cl)<2.7:cor[k].append((s.buffer(e['w']/2+e['s']+.9,cap_style='square'),float(np.median(cl))))
print('structures under or level with a street',len(cor));cut={};gone=set(flat)
for k,L in cor.items():
    if k in gone:continue
    q=dict(roofs[k]);C=translate(shapely.union_all([c for c,_ in L]),-q['ox'],-q['oy']);a0=sum(g.area for _,g in faces(q));nf=[]
    for f,G in q['faces']:
        o=[p for g in G for p in polys(g.difference(C)) if p.area>.6]
        if o:nf.append((f,o))
    a1=sum(g.area for _,G in nf for g in G)
    if a1<.3*a0 or a1<12:gone.add(k);continue
    nw=[]
    for w in q['walls']:
        a,c,l0,l1,f=w;s=LineString([a,c])
        if s.length<1e-6 or not s.intersects(C):nw.append(w);continue
        for g in lines(s.difference(C)):
            if g.length>.2:
                u,v=g.coords[0],g.coords[-1]
                if (v[0]-u[0])*(c[0]-a[0])+(v[1]-u[1])*(c[1]-a[1])<0:u,v=v,u
                nw.append((u,v,l0,l1,f))
    q['faces']=nf;q['walls']=nw;q['boxes']=[b for b in q['boxes'] if not C.contains(Point(b[0],b[1]))];cut[k]=q
for k in sorted(gone|set(cut),key=lambda k:-P[k].area)[:14]:p=P[k].representative_point();print(round(p.x),round(p.y),'area',round(P[k].area),'gone' if k in gone else 'cut')
# not there yet when the city was measured: the building keeps the height from the map
new={k for k in flat if k not in cor and not(out[k]['e']<=4.5 and P[k].area>90)};gone-=new
print('gone',len(gone),'cut',len(cut),'newer than the survey',len(new));pickle.dump((gone,cut,new),open('cut.pkl','wb'))
