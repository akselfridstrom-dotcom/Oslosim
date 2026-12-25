# real street addresses and shop kinds for the courier game
import osmium,pickle,sys
sys.argv=['x'];src=open('/home/claude/city/shops.py').read().split("FOOD=")[0];exec(src)
A=[];S=[]
class H(osmium.SimpleHandler):
    def add(s,t,x,y):
        if not(-3200<x<2600 and -700<y<3400):return
        st,nr=t.get('addr:street'),t.get('addr:housenumber')
        k=t.get('shop') or t.get('amenity') or t.get('craft') or t.get('office')
        if st and nr:A.append((round(x,1),round(y,1),st,nr,t.get('building','')))
        if k:S.append((round(x,1),round(y,1),k,st,nr,t.get('cuisine','')))
    def node(s,n):
        if n.tags:s.add(n.tags,*pr(n.location.lon,n.location.lat))
    def way(s,w):
        if ('addr:housenumber' in w.tags or 'shop' in w.tags or 'amenity' in w.tags) and len(w.nodes)>2:
            try:P=[pr(n.lon,n.lat) for n in w.nodes]
            except Exception:return
            s.add(w.tags,sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P))
H().apply_file('/mnt/user-data/uploads/Downloads/Oslo.osm.pbf',locations=True)
import collections
print(len(A),len(S),A[:3]);print(collections.Counter(s[2] for s in S).most_common(60));pickle.dump((A,S),open('/home/claude/city/addr.pkl','wb'))
