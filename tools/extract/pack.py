import pickle,json,math,shapely,base64,os,re,collections,time,numpy as np,glob,gzip
from shapely.geometry import LineString,box
A,W,N=pickle.load(open('raw.pkl','rb'));mid=pickle.load(open('mid.pkl','rb'));R=pickle.load(open('roads.pkl','rb'))
X0,Y0,NX,NY,TS=-7000,-8000,19,16,1000
D='../site/data';os.makedirs(D,exist_ok=True)
for f in glob.glob(D+'/*'):os.remove(f)
class B:
    def __init__(s):s.b=bytearray();s.x=s.y=0
    def u(s,v):
        v=int(v)
        assert v>=0
        while v>127:s.b.append(v&127|128);v>>=7
        s.b.append(v)
    def z(s,v):v=int(v);s.u(v*2 if v>=0 else -v*2-1)
    def c(s,v):s.b.append(int(v))
    def p(s,x,y):s.z(x-s.x);s.z(y-s.y);s.x,s.y=x,y
def dm(v):return int(round(v*10))
def polys(g):
    if g.is_empty:return []
    if g.geom_type=='Polygon':return [g]
    return [p for q in getattr(g,'geoms',[]) for p in polys(q)]
def lines(g):
    if g.is_empty:return []
    if g.geom_type=='LineString':return [g]
    return [p for q in getattr(g,'geoms',[]) for p in lines(q)]
def ring(b,c,ox,oy):
    q=[(dm(x-ox),dm(y-oy)) for x,y in c[:-1]];o=[]
    for p in q:
        if not o or p!=o[-1]:o.append(p)
    if len(o)>1 and o[0]==o[-1]:o.pop()
    b.u(len(o))
    for p in o:b.p(*p)
    return len(o)
tiles=[[dict(g=[],b=[],l=[],t=[],a=[]) for _ in range(NY)] for _ in range(NX)]
def rng(b):return range(max(0,int((b[0]-X0)//TS)),min(NX-1,int((b[2]-X0)//TS))+1),range(max(0,int((b[1]-Y0)//TS)),min(NY-1,int((b[3]-Y0)//TS))+1)
TOL={2:1.2,1:1.,9:.35,0:.4,14:.6,17:1.2,13:1.2}
for pr,m,g in mid['G']:
    g=shapely.simplify(g,TOL.get(m,.25))
    if not g.is_valid:g=shapely.make_valid(g)
    b=g.bounds
    if not b or math.isnan(b[0]):continue
    xs,ys=rng(b)
    for i in xs:
        for j in ys:
            q=g if len(xs)*len(ys)==1 else shapely.clip_by_rect(g,X0+i*TS,Y0+j*TS,X0+(i+1)*TS,Y0+(j+1)*TS)
            for p in polys(q):
                if p.area>3:tiles[i][j]['g'].append((m,p))
sk={}
for l in open('skout.jsonl'):
    k,ox,oy,v,f=json.loads(l);sk[k]=(ox,oy,v,f)
RC={'flat':0,'skillion':2,'pyramidal':3,'cone':3,'onion':3,'dome':4}
CARD={'N':0,'NNE':22,'NE':45,'ENE':67,'E':90,'ESE':112,'SE':135,'SSE':157,'S':180,'SSW':202,'SW':225,'WSW':247,'W':270,'WNW':292,'NW':315,'NNW':337}
ns=collections.Counter()
for k,o in enumerate(mid['out']):
    p=o['p'];c=p.representative_point();i,j=int((c.x-X0)//TS),int((c.y-Y0)//TS)
    if not(0<=i<NX and 0<=j<NY):continue
    ext=[tuple(q) for q in p.exterior.coords[:-1]];n=len(ext);roof=RC.get(o['rs'],1);skv=[];faces=[]
    nr=1+len(p.interiors)
    if roof==1:
        gab=o['rs'] not in('hipped','side_hipped','mansard','half-hipped')
        if n==4 and nr==1:
            e=[math.dist(ext[a],ext[(a+1)%4]) for a in range(4)]
            r=0 if e[0]+e[2]>=e[1]+e[3] else 1 # long edges r,r+2
            if o['ro']=='across' and max(e)/min(e)<2.2:r=1-r
            # short edges: r+1 , r+3
            mp=lambda a:np.array([(ext[a%4][0]+ext[(a+1)%4][0])/2,(ext[a%4][1]+ext[(a+1)%4][1])/2])
            P,Q=mp(r+3),mp(r+1)  # P between r+3..r ; Q between r+1..r+2
            if not gab:
                d=Q-P;L=np.hypot(*d);s=min(L*.42,o['wid']/2);P,Q=P+d/L*s,Q-d/L*s
            skv=[(P[0],P[1],o['rh']),(Q[0],Q[1],o['rh'])]
            faces=[None]*4;faces[r]=([1,0],0);faces[(r+1)%4]=([1],gab);faces[(r+2)%4]=([0,1],0);faces[(r+3)%4]=([0],gab)
        elif k in sk:
            ox,oy,v,f=sk[k];nout=sum(1 for q in v if q[2]==0)
            tot=n+sum(len(r.coords)-1 for r in p.interiors)
            if nout<tot or len(f)!=tot or any(not q for q in f):roof=0
            else:
                v=[[a+ox,b+oy,t] for a,b,t in v];mt=max(q[2] for q in v);sl=o['rh']/mt if mt>0 else 0
                starts=[0];rl=[n]+[len(r.coords)-1 for r in p.interiors]
                for q in rl:starts.append(starts[-1]+q)
                faces=[None]*tot;ok=True;moved=set()
                for q in f:
                    a,b=q[-1],q[0]
                    if a>=tot or b>=tot:ok=False;break
                    faces[a]=[[z-tot for z in q[1:-1]],0]
                    if any(z<0 for z in faces[a][0]):ok=False;break
                if not ok or any(x is None for x in faces):roof=0;faces=[]
                else:
                    use=collections.Counter(z for q in faces for z in q[0])
                    allv=v[:tot];skv=[[*q] for q in v[tot:]]
                    if gab:
                        for ri in range(len(rl)):
                            for a in range(rl[ri]):
                                ai=starts[ri]+a;bi=starts[ri]+(a+1)%rl[ri];q=faces[ai]
                                if len(q[0])==1 and use[q[0][0]]==3 and q[0][0] not in moved:
                                    L=math.dist(allv[ai][:2],allv[bi][:2])
                                    if 3<L<18:
                                        z=q[0][0];moved.add(z);skv[z][0]=(allv[ai][0]+allv[bi][0])/2;skv[z][1]=(allv[ai][1]+allv[bi][1])/2;q[1]=1
                    skv=[(a,b,t*sl) for a,b,t in skv]
        else:roof=0
    ns[roof]+=1;o['roof']=roof
    ext_n=[r for r in [p.exterior,*p.interiors]]
    o['m']=max(0,o['m']);o['e']=max(o['m']+.2,o['e']);o['rh']=max(0,o['rh'])
    tiles[i][j]['b'].append((o,roof,ext_n,skv,faces))
print(ns)
# line features
HW={'footway':0,'cycleway':3,'path':2,'steps':4,'bridleway':2}
def num(s,d=None):
    m=re.search(r'-?\d+(?:[.,]\d+)?',str(s)) if s is not None else None
    return float(m.group().replace(',','.')) if m else d
for i,t,refs,c,cl in W:
    ty=None;w=0;fl=0
    if t.get('tunnel') in('yes','culvert','building_passage') or num(t.get('layer'),0)<0 or t.get('indoor')=='yes' or t.get('area')=='yes' or t.get('location')=='underground':continue
    h=t.get('highway');b=t.get('barrier')
    if h in HW:
        ty=HW[h];w={0:2.4,3:2.6,2:1.2,4:2.6}[ty];s=t.get('surface')
        if ty==0 and t.get('footway')=='crossing':continue
        if ty in(0,2) and s in('gravel','fine_gravel','compacted','dirt','ground','unpaved'):ty=1
        elif ty==2 and s in('asphalt','paving_stones','paved'):ty=0
        ww=num(t.get('width'));w=ww if ww and .5<ww<12 else w
        if t.get('bridge') not in(None,'no'):fl=1
    elif b=='wall' or b=='retaining_wall':ty=6;w=.4
    elif b=='city_wall':ty=9;w=2.2
    elif b=='fence':ty=7;w=.12
    elif b=='hedge':ty=8;w=1.
    elif t.get('waterway')in('stream','river'):ty=5;w=num(t.get('width'),1.6 if t['waterway']=='stream' else 4)
    elif t.get('man_made') in('pier','breakwater') and not cl:ty=10;w=num(t.get('width'),2.2)
    elif t.get('railway')=='platform' and not cl:ty=11;w=3
    elif t.get('natural')=='tree_row':
        ls=LineString(c);m=int(ls.length/8)
        for q in range(m+1):
            p=ls.interpolate(q*8);x,y=p.x,p.y;ii,jj=int((x-X0)//TS),int((y-Y0)//TS)
            if 0<=ii<NX and 0<=jj<NY:tiles[ii][jj]['t'].append((x,y,0))
        continue
    if ty is None:continue
    g=shapely.simplify(LineString(c),.25 if ty<5 else .3);xs,ys=rng(g.bounds)
    for a in xs:
        for b_ in ys:
            q=g if len(xs)*len(ys)==1 and fl==0 else (g if fl and a==xs[0] and b_==ys[0] else None) if fl else shapely.clip_by_rect(g,X0+a*TS,Y0+b_*TS,X0+(a+1)*TS,Y0+(b_+1)*TS)
            if q is None:continue
            for l in lines(q):
                if l.length>.5:tiles[a][b_]['l'].append((ty,w,fl,np.array(l.coords)))
CON={'picea','pinus','abies','larix','juniperus','taxus','thuja','tsuga'}
for i,t,(x,y) in N:
    ii,jj=int((x-X0)//TS),int((y-Y0)//TS)
    if not(0<=ii<NX and 0<=jj<NY):continue
    if t.get('natural')=='tree':
        con=t.get('leaf_type')=='needleleaved' or (t.get('genus') or t.get('species') or '').split(' ')[0].lower() in CON
        tiles[ii][jj]['t'].append((x,y,1 if con else 0))
    elif t.get('highway')=='street_lamp':tiles[ii][jj]['a'].append((x,y))
STY=lambda o:o['s']
sizes={};tot=0;idx=[]
for i in range(NX):
    for j in range(NY):
        T=tiles[i][j];b=B();ox,oy=X0+i*TS,Y0+j*TS
        b.u(len(T['g']))
        for m,p in T['g']:
            b.c(m);b.u(1+len(p.interiors))
            for r in [p.exterior,*p.interiors]:ring(b,list(r.coords),ox,oy)
        b.x=b.y=0;b.u(len(T['b']))
        for o,roof,rings,skv,faces in T['b']:
            # rings are written without dedupe so face indices stay aligned
            b.c(o['s']);b.c(roof);b.c(o['w']);b.c(o['r']);b.u(dm(o['e']));b.u(dm(o['m']));b.u(dm(o['rh']))
            b.u(len(rings))
            for r in rings:
                cc=list(r.coords)[:-1];b.u(len(cc))
                for x,y in cc:b.p(dm(x-ox),dm(y-oy))
            if roof==1:
                b.u(len(skv))
                for x,y,h in skv:b.p(dm(x-ox),dm(y-oy));b.u(max(0,dm(h)))
                for q,g in faces:
                    b.u(len(q)*2+(1 if g else 0))
                    for z in q:b.u(z)
            elif roof==2:
                d=o['rd'];d=CARD.get(str(d).upper(),num(d,None)) if d else None
                b.c(255 if d is None else int(d%360/2))
        b.x=b.y=0;b.u(len(T['l']))
        for ty,w,fl,c in T['l']:
            b.c(ty);b.u(max(1,dm(w)));b.c(fl);b.u(len(c))
            for x,y in c:b.p(dm(x-ox),dm(y-oy))
        b.x=b.y=0;T['t'].sort(key=lambda q:(int((q[1]-oy)//60),q[0]));b.u(len(T['t']))
        for x,y,c in T['t']:b.p(dm(x-ox),dm(y-oy));b.c(c)
        b.x=b.y=0;b.u(len(T['a']))
        for x,y in T['a']:b.p(dm(x-ox),dm(y-oy))
        s=json.dumps([base64.b64encode(bytes(b.b)).decode()]);open(f'{D}/t{i}_{j}.json','w').write(s);tot+=len(s);sizes[i,j]=len(s)
print('tiles',len(sizes),'total MB',tot/1e6,'max',max(sizes.values()))
# roads
b=B();P=R['nxy'];b.u(len(P))
for (x,y),f in zip(P,R['nf']):b.p(dm(x),dm(y));b.c(f)
E=R['E'];b.u(len(E));b.x=b.y=0
for e in E:
    b.u(e['a']);b.u(e['b']);b.c(e['k']);b.u(dm(e['w']));b.u(dm(e['s']));b.c(min(9,e['l']));b.u(e['n']);b.c(min(120,int(e['v'])));b.u(e['f'])
    c=e['c'];b.u(len(c))
    for x,y in c:b.p(dm(x),dm(y))
    up=bool((e['z']>.05).any());b.c(up)
    if up:
        for q in e['z']:b.u(dm(q))
    b.u(len(e['cr']))
    for q in e['cr']:b.u(q)
open(D+'/roads.json','w').write(json.dumps([base64.b64encode(bytes(b.b)).decode()]))
pl=[[t['name'],round(x),round(y),{'suburb':3,'quarter':2,'neighbourhood':1}[t['place']]] for i,t,(x,y) in N if t.get('place') in('suburb','quarter','neighbourhood') and 'name' in t]
json.dump(dict(names=R['names'],places=pl,pal=mid['PAL'],grid=[X0,Y0,NX,NY,TS]),open(D+'/meta.json','w'),ensure_ascii=False,separators=(',',':'))
os.system(f'ls -la {D}/roads.json {D}/meta.json; du -sh {D}; tar cz -C {D} . | wc -c')
