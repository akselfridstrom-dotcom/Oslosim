# pass 1: OSM -> python geometries in local metres (transverse projection about 10.75E 59.91N)
import osmium,shapely,pickle,math,numpy as np,time
from shapely import wkb
LON0,LAT0=10.75,59.91
a=6378137.0;f=1/298.257223563;e2=f*(2-f)
def M(p):
    return a*((1-e2/4-3*e2**2/64-5*e2**3/256)*p-(3*e2/8+3*e2**2/32+45*e2**3/1024)*np.sin(2*p)+(15*e2**2/256+45*e2**3/1024)*np.sin(4*p))
M0=M(math.radians(LAT0))
def proj(c):
    p=np.radians(c[:,1]);dl=np.radians(c[:,0]-LON0)
    N=a/np.sqrt(1-e2*np.sin(p)**2);A=dl*np.cos(p);T=np.tan(p)**2
    x=N*(A+(1-T)*A**3/6);y=M(p)-M0+N*np.tan(p)*A**2/2
    return np.column_stack([x,y])
LB=(10.61,59.832,10.972,59.990)
keep=['name','height','min_height','building','building:part','building:levels','building:min_level','roof:shape','roof:height','roof:colour','roof:material','building:colour','building:material','highway','lanes','width','surface','oneway','bridge','tunnel','layer','service','area','maxspeed','junction','railway','natural','landuse','leisure','waterway','man_made','barrier','water','sport','amenity','leaf_type','genus','species','covered','sidewalk','sidewalk:both','lit','crossing','crossing:markings','footway','public_transport','aeroway','place','denotation','roof:orientation','roof:direction','wetland','intermittent','location','indoor','level','start_date','tourism','historic','access','parking','embedded_rails']
fab=osmium.geom.WKBFactory()
Akeys=('building','building:part','natural','landuse','leisure','man_made','amenity','highway','water','waterway','railway','public_transport','aeroway','tourism','place')
Wkeys=('highway','railway','waterway','barrier','natural','man_made')
Nkeys=('natural','highway','place','man_made','barrier','tourism','historic','amenity')
A,W,N=[],[],[]
def tg(t):return {k:t[k] for k in keep if k in t}
def inb(lo,la):return LB[0]<lo<LB[2] and LB[1]<la<LB[3]
class H(osmium.SimpleHandler):
    def area(s,o):
        if not any(k in o.tags for k in Akeys):return
        try:g=wkb.loads(fab.create_multipolygon(o),hex=True)
        except Exception:return
        b=g.bounds
        if b[2]<LB[0] or b[0]>LB[2] or b[3]<LB[1] or b[1]>LB[3]:return
        A.append((('w' if o.from_way() else 'r')+str(o.orig_id()),tg(o.tags),g))
    def way(s,w):
        if not any(k in w.tags for k in Wkeys):return
        try:c=[(n.ref,n.lon,n.lat) for n in w.nodes]
        except Exception:return
        if len(c)<2:return
        lo=[p[1] for p in c];la=[p[2] for p in c]
        if max(lo)<LB[0] or min(lo)>LB[2] or max(la)<LB[1] or min(la)>LB[3]:return
        W.append((w.id,tg(w.tags),[p[0] for p in c],np.array([(p[1],p[2]) for p in c]),w.is_closed()))
    def node(s,n):
        if len(n.tags) and any(k in n.tags for k in Nkeys) and inb(n.location.lon,n.location.lat):
            N.append((n.id,tg(n.tags),(n.location.lon,n.location.lat)))
t=time.time();H().apply_file('../osm/Oslo.osm.pbf',locations=True)
print(len(A),len(W),len(N),time.time()-t)
A=[(i,t,shapely.transform(g,proj)) for i,t,g in A]
W=[(i,t,r,proj(c),cl) for i,t,r,c,cl in W]
nc=proj(np.array([n[2] for n in N]));N=[(n[0],n[1],tuple(p)) for n,p in zip(N,nc)]
pickle.dump((A,W,N),open('raw.pkl','wb'),4)
print(proj(np.array([[LB[0],LB[1]],[LB[2],LB[3]],[10.7511,59.9083]])))
