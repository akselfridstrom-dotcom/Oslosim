# ground-floor shops, cafes and offices from the OpenStreetMap file already in use
import osmium,pickle,math,sys
sys.path.insert(0,'/home/claude/ter')
import numpy as np
LON0,LAT0=10.75,59.91;a=6378137.0;f=1/298.257223563;e2=f*(2-f)
def M(p):return a*((1-e2/4-3*e2**2/64-5*e2**3/256)*p-(3*e2/8+3*e2**2/32+45*e2**3/1024)*np.sin(2*p)+(15*e2**2/256+45*e2**3/1024)*np.sin(4*p))
M0=M(math.radians(LAT0))
def pr(lo,la):
    p=math.radians(la);dl=math.radians(lo-LON0);N=a/math.sqrt(1-e2*math.sin(p)**2);A=dl*math.cos(p);T=math.tan(p)**2
    return N*(A+(1-T)*A**3/6),M(p)-M0+N*math.tan(p)*A**2/2
FOOD={'restaurant','cafe','bar','pub','fast_food','bank','pharmacy','ice_cream','nightclub','cinema','theatre'}
o=[]
class H(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags
        if 'shop' in t or t.get('amenity') in FOOD:
            x,y=pr(n.location.lon,n.location.lat)
            if -7000<x<12000 and -8000<y<8000:o.append((x,y,t.get('shop') or t.get('amenity'),t.get('level','0')))
H().apply_file('/mnt/user-data/uploads/Downloads/Oslo.osm.pbf')
pickle.dump(o,open('/home/claude/city/shops.pkl','wb'));print(len(o),o[:5])
