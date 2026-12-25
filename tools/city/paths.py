import sys;sys.argv=['x']
src=open('legs.py').read().split("if __name__")[0];exec(src.split("# stops onto walk graph")[0])
import base64,json,shapely
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
race=json.load(open('../site/data/race.json'))['legs']
cor=unary_union([LineString([l['s'],l['e']]).buffer(750) for l in race]);pc=shapely.prepared.prep(cor)
T={'r':0,'f':2,'c':3,'s':4,'p':5}
ins={k:pc.contains(Point(xy[k])) for k in main}
adj={k:[(b,d,T[f]) for b,d,f in walk[k] if b in main and ins[b]] for k in main if ins[k]}
# contract nodes of degree two whose edges are of one kind
adj={k:list({(b,t):(b,d,t) for b,d,t in v}.values()) for k,v in adj.items() if v}
hub={k for k,v in adj.items() if len(v)!=2 or v[0][2]!=v[1][2] or v[0][0]==v[1][0]}
E=[];seen=set()
for k in hub:
    for b,d,t in adj[k]:
        p=[k,b]
        while p[-1] not in hub:
            n=[q for q in adj[p[-1]] if q[0]!=p[-2]]
            if not n:break
            p.append(n[0][0])
            if len(p)>4000:break
        key=(min(k,p[-1]),max(k,p[-1]),p[1] if k<p[-1] else p[-2],t)
        if key in seen or p[-1] not in hub:continue
        seen.add(key);c=np.array([xy[q] for q in p]);c2=np.array(shapely.simplify(LineString(c),.8).coords)
        if k==p[-1] and len(p)<4:continue
        E.append((k,p[-1],t,c2))
print('hubs',len(hub),'edges',len(E),'pts',sum(len(e[3]) for e in E))
# drop dead ends shorter than 25 m
ids={};nodes=[]
def nid(k):
    if k not in ids:ids[k]=len(nodes);nodes.append(xy[k])
    return ids[k]
for e in E:nid(e[0]);nid(e[1])
exec(open('pack.py').read().split("class B:")[0].split("X0,Y0")[0].replace("A,W,N=pickle.load(open('raw.pkl','rb'));mid=pickle.load(open('mid.pkl','rb'));R=pickle.load(open('roads.pkl','rb'))",""))
code=open('pack.py').read();exec('class B:'+code.split('class B:')[1].split('def polys')[0])
o=sorted(range(len(nodes)),key=lambda i:(int(nodes[i][1]//100),nodes[i][0]));rk={i:n for n,i in enumerate(o)}
b=B();b.u(len(nodes))
for i in o:b.p(dm(nodes[i][0]),dm(nodes[i][1]));b.c(0)
E.sort(key=lambda e:rk[ids[e[0]]]);b.u(len(E));b.x=b.y=0
for a,z,t,c in E:
    b.u(rk[ids[a]]);b.u(rk[ids[z]]);b.c(t);b.u(30);b.u(0);b.c(1);b.u(0);b.c(0);b.u(0);b.u(len(c))
    for x,y in c:b.p(dm(x),dm(y))
    b.c(0);b.u(0)
s=json.dumps([base64.b64encode(bytes(b.b)).decode()]);open('paths.json','w').write(s);print('MB',len(s)/1e6)
