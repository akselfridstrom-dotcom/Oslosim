import osmium,pickle,collections,numpy as np
src=open('ex1.py').read().split("LB=")[0].replace('import osmium,','import ');exec(src)
rel=[];st={};need=set()
class R(osmium.SimpleHandler):
    def relation(s,r):
        t={a.k:a.v for a in r.tags}
        if t.get('type')=='route' and t.get('route') in('tram','subway','bus','ferry'):
            rel.append((r.id,t,[(m.type,m.ref,m.role) for m in r.members]))
            for m in r.members:
                if m.type=='n':need.add(m.ref)
R().apply_file('../osm/Oslo.osm.pbf')
nodes={};ent=[];bikes=[];ways={}
wn=set(m[1] for r in rel for m in r[2] if m[0]=='w')
class H(osmium.SimpleHandler):
    def node(s,n):
        if n.id in need:nodes[n.id]=((n.location.lon,n.location.lat),{a.k:a.v for a in n.tags})
        if n.tags.get('railway')=='subway_entrance':ent.append(((n.location.lon,n.location.lat),n.tags.get('name','')))
        if n.tags.get('amenity')=='bicycle_rental':bikes.append(((n.location.lon,n.location.lat),{a.k:a.v for a in n.tags}))
    def way(s,w):
        if w.id in wn:
            try:ways[w.id]=([n.ref for n in w.nodes],[(n.lon,n.lat) for n in w.nodes],{a.k:a.v for a in w.tags})
            except Exception:pass
H().apply_file('../osm/Oslo.osm.pbf',locations=True)
c=collections.Counter(r[1]['route'] for r in rel);print(c)
for r in sorted(rel,key=lambda r:(r[1]['route'],r[1].get('ref',''))):
    t=r[1]
    if t['route'] in('tram','subway','ferry') or (len(t.get('ref',''))<=2):
        roles=collections.Counter((m[0],m[2]) for m in r[2]);print(t['route'],t.get('ref'),'|',t.get('name','')[:70],'|',t.get('network',''),t.get('operator','')[:12],dict(roles),'have',sum(1 for m in r[2] if m[0]=='w' and m[1] in ways))
print('entr',len(ent),'bikes',len(bikes),collections.Counter(b[1].get('network',b[1].get('operator')) for b in bikes).most_common(5))
print([b[1] for b in bikes[:3]],ent[:4])
P=lambda q:proj(np.array([q]))[0]
pickle.dump((rel,{k:(tuple(P(v[0])),v[1]) for k,v in nodes.items()},{k:(v[0],proj(np.array(v[1])),v[2]) for k,v in ways.items()},[(tuple(P(e[0])),e[1]) for e in ent],[(tuple(P(b[0])),b[1]) for b in bikes]),open('pt.pkl','wb'))
