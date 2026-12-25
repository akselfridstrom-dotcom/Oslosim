import osmium,collections
c=collections.Counter();ex=[]
class H(osmium.SimpleHandler):
    def f(s,o,k,loc=None):
        for a in o.tags:
            if 'scooter' in a.k or 'scooter' in a.v:
                c[(k,a.k,a.v[:40])]+=1
                if len(ex)<6:ex.append((k,{x.k:x.v for x in o.tags},loc))
    def node(s,n):s.f(n,'n',(round(n.location.lon,4),round(n.location.lat,4)))
    def way(s,w):s.f(w,'w')
H().apply_file('../osm/Oslo.osm.pbf',locations=True)
print(c.most_common(25));print(ex)
