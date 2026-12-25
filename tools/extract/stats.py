import osmium,collections
B=(10.60,59.855,10.88,59.98)
c=collections.Counter(); bl=collections.Counter(); kinds=collections.Counter()
class H(osmium.SimpleHandler):
    def way(s,w):
        try:n=w.nodes[0]; lon,lat=n.lon,n.lat
        except Exception: return
        if not(B[0]<lon<B[2] and B[1]<lat<B[3]):return
        t=w.tags
        if 'building' in t:
            c['building']+=1;c['bnodes']+=len(w.nodes)
            for k in('height','building:levels','roof:shape','roof:colour','building:colour','roof:material','building:material','roof:height'):
                if k in t:bl[k]+=1
            kinds['b='+t['building']]+=1
        if 'building:part' in t:c['part']+=1
        if 'highway' in t:
            kinds['h='+t['highway']]+=1;c['hw']+=1
            for k in('lanes','width','surface','oneway','bridge','tunnel','layer'):
                if k in t:bl['hw:'+k]+=1
        for k in('railway','natural','landuse','leisure','waterway','man_made','barrier'):
            if k in t:kinds[k+'='+t[k]]+=1
    def node(s,n):
        if B[0]<n.location.lon<B[2] and B[1]<n.location.lat<B[3]:
            for k in('natural','highway','barrier','man_made','place'):
                if k in n.tags:kinds['n:'+k+'='+n.tags[k]]+=1
    def relation(s,r):
        t=r.tags
        if t.get('type')=='multipolygon':
            for k in('building','natural','landuse','leisure','water'):
                if k in t:kinds['r:'+k+'='+t[k]]+=1
h=H();h.apply_file('/home/claude/osm/Oslo.osm.pbf',locations=True)
print(c);print(bl)
for k,v in kinds.most_common(190):print(k,v,end='; ')
f=osmium.io.Reader('/home/claude/osm/Oslo.osm.pbf');print(f.header().box())
