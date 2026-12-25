# fountains, reflecting pools and tiny ponds: wet, but not deep enough to sink in
import pickle,json,shapely,math
from shapely.geometry import box
A,W,N=pickle.load(open('/home/claude/build/raw.pkl','rb'))
def num(v,d):
    try:return float(str(v).split(';')[0])
    except:return d
wat=[];sh=[]
for i,t,g in A:
    if ('building' in t and t['building']!='no') or 'building:part' in t or num(t.get('layer'),0)<0 or t.get('location')=='underground' or t.get('tunnel') in('yes','culvert'):continue
    if t.get('natural')=='water' or t.get('landuse')in('reservoir','basin') or t.get('waterway')in('riverbank','dock'):
        f=t.get('amenity')=='fountain' or t.get('water')in('fountain','reflecting_pool','shallow','stream');wat.append((g,f,t))
T=shapely.STRtree([g for g,_,_ in wat]);out=[];big=[]
for k,(g,f,t) in enumerate(wat):
    near=[j for j in T.query(g.buffer(1.5),'intersects') if j!=k and not wat[j][1] and wat[j][0].area>150]
    if f or (g.area<140 and not near):out.append(g);(big.append((round(g.area),t.get('name'),t.get('amenity') or t.get('water'),[round(v) for v in g.centroid.coords[0]])) if g.area>300 else 0)
print(len(wat),'water bodies,',len(out),'shallow');print(sorted(big,key=lambda b:-b[0])[:25])
P=[]
for g in out:
    for p in (g.geoms if g.geom_type=='MultiPolygon' else [g]):
        q=p.buffer(1.5).simplify(.6).exterior.coords[:-1];P.append([round(v,1) for c in q for v in c])
m=json.load(open('../site3/data/meta.json'));m['pools']=P;s=json.dumps(m,ensure_ascii=False,separators=(',',':'));open('../site3/data/meta.json','w').write(s);print(len(P),len(s))
