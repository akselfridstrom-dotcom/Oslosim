# pass 2: classify, clean, build road graph, pack tiles
import pickle,shapely,math,re,json,collections,time,numpy as np
from shapely import STRtree,Point,LineString,Polygon,MultiPolygon,box
from shapely.ops import unary_union,polygonize,linemerge
from scipy.spatial import cKDTree
T0=time.time()
def log(*a):print(f'{time.time()-T0:6.1f}',*a,flush=True)
A,W,N=pickle.load(open('raw.pkl','rb'))
X0,Y0,NX,NY,TS=-7000,-8000,19,16,1000
X1,Y1=X0+NX*TS,Y0+NY*TS
BB=box(X0,Y0,X1,Y1)
def num(s,d=None):
    if s is None:return d
    m=re.search(r'-?\d+(?:[.,]\d+)?',str(s))
    return float(m.group().replace(',','.')) if m else d
def polys(g):
    if g.is_empty:return []
    if g.geom_type=='Polygon':return [g]
    if hasattr(g,'geoms'):return [p for q in g.geoms for p in polys(q)]
    return []
def lines(g):
    if g.is_empty:return []
    if g.geom_type=='LineString':return [g]
    if hasattr(g,'geoms'):return [p for q in g.geoms for p in lines(q)]
    return []
# ---------- palettes
CSS={'white':'#e8e6e0','red':'#a33a2c','brown':'#6b4a35','grey':'#8a8a88','gray':'#8a8a88','black':'#2c2c2e','yellow':'#dcb45c','green':'#5f8a70','blue':'#5d7fa3','orange':'#cf7434','beige':'#d8c7a3','silver':'#b8bcc0','darkgrey':'#55565a','lightgrey':'#c4c4c0','maroon':'#6d2a26','pink':'#d8a69c','cream':'#e8dcb8','darkred':'#7d2620','lightyellow':'#ecdca0','tan':'#c8aa7c','gold':'#b9974a','lightblue':'#a8c0d0','darkgreen':'#3c5a48','dark_grey':'#55565a','light_grey':'#c4c4c0','copper':'#6fa08c'}
PAL=[];PI={}
def pal(h):
    h=h.lower()
    if h not in PI:PI[h]=len(PAL);PAL.append(h)
    return PI[h]
def col(s):
    if not s:return None
    s=s.strip().lower().split(';')[0];s=CSS.get(s,CSS.get(s.replace(' ',''),s))
    if re.fullmatch('#[0-9a-f]{3}',s):s='#'+''.join(c*2 for c in s[1:])
    if not re.fullmatch('#[0-9a-f]{6}',s):return None
    q='#'+''.join('%02x'%min(248,int(round(int(s[i:i+2],16)/20)*20)) for i in(1,3,5))
    return pal(q)
wood=[pal(c) for c in('#e9e5da','#e9e5da','#e4ddc8','#d9b968','#e0c886','#9c4030','#8a3a2c','#7d8c94','#a8b0b0','#6d5a48','#b98a50','#59605f','#cfd3cf','#8fa08c','#4a4a4c')]
plas=[pal(c) for c in('#d9c9a4','#e2d3ac','#d6b98a','#cdaa82','#dfd8c8','#c9b9a0','#d8a488','#b98468','#e3c890','#c7c3b6','#bba98c','#a8654c')]
brick=[pal(c) for c in('#9a5442','#a8654c','#8a4a3a','#b07a5c','#c9a27e','#7d4a3c')]
modern=[pal(c) for c in('#c9ccca','#e2e1dc','#8c9092','#4e5254','#a89a88','#b8a68e','#6d5f54','#d8d4c8')]
glass=[pal(c) for c in('#7f98a4','#93a8b0','#6d828e','#a4b2b4','#56666f','#8a9490')]
indus=[pal(c) for c in('#b4b6b2','#9ea4a4','#c8c4b8','#8c8478','#a8a094','#7c8890')]
tile=[pal(c) for c in('#8f5443','#9a604c','#86503f','#7a4638','#4a4644','#3c3c40','#565052','#77503e','#6b5048','#444a4e')]
cityr=[pal(c) for c in('#7e4a3c','#8a5545','#714538','#4c4a4c','#5a5a5e','#6b6460','#3f4246','#8b5a4a','#71887c')]
flatr=[pal(c) for c in('#6e6e6c','#7c7b78','#5c5d5e','#8c8a84','#4e4f52','#98958c','#747068','#66706a')]
MATR={'copper':pal('#6c8f80'),'grass':pal('#6f8a4c'),'glass':pal('#8fa8b4'),'metal':pal('#9aa0a4'),'tar_paper':pal('#4e4f52'),'concrete':pal('#a4a29a'),'slate':pal('#4a4e54'),'roof_tiles':None,'gravel':pal('#8c8a84'),'solar_panels':pal('#28344c'),'plants':pal('#6f8a4c'),'stone':pal('#a4a29a'),'marble':pal('#f0eee8'),'eternit':pal('#7c7b78')}
MATW={'brick':brick,'glass':glass,'wood':wood,'plaster':plas,'concrete':modern,'metal':indus,'stone':[pal('#a8a294')],'mirror':glass,'steel':indus}
# ---------- sea
log('sea')
coast=[LineString(c) for i,t,r,c,cl in W if t.get('natural')=='coastline' and len(c)>1]
CB=box(X0-300,Y0-300,X1+300,Y1+300)
cl=unary_union([g.intersection(CB) for g in coast])
pg=list(polygonize(unary_union([cl,CB.exterior])))
segs=[];
for g in lines(cl):
    c=np.array(g.coords);segs.append(np.hstack([c[:-1],c[1:]]))
segs=np.vstack(segs)
# orientation: use raw ways (direction preserved)
votes=[0.]*len(pg);pt=STRtree(pg)
for g in coast:
    c=np.array(g.coords)
    for p,q in zip(c[:-1],c[1:]):
        d=q-p;L=np.hypot(*d)
        if L<.5:continue
        m=(p+q)/2;n=np.array([d[1],-d[0]])/L*.25
        for s,sg in((1,1),(-1,-1)):
            P=Point(m+s*n)
            for k in pt.query(P,'within'):votes[k]+=sg*L
sea=[p for p,v in zip(pg,votes) if v>0]
log('sea polys',len(sea),round(sum(p.area for p in sea)/1e6,2),'km2 of',len(pg))
# ---------- buildings
blds=[];parts=[];ground=[];parkpoly=[]
HOUSE={'house','detached','semidetached_house','terrace','cabin','farm','bungalow','hut','static_caravan'}
SMALL={'garage','garages','shed','carport','boathouse','service','greenhouse','kiosk','toilets','container','farm_auxiliary','barn','stable','allotment_house','sty','hut','bunker','outbuilding'}
IND={'industrial','warehouse','hangar','manufacture','transformer_tower','storage_tank','silo','parking','transportation','train_station','construction','depot'}
OFF={'office','commercial','retail','hotel','supermarket','public'}
for i,t,g in A:
    isp='building:part' in t and t['building:part']!='no'
    isb='building' in t and t['building'] not in('no','proposed')
    if isp and not (isb and False):
        for p in polys(g):
            if p.area>2:parts.append([i,t,p])
        continue
    if isb:
        if t.get('location')=='underground' or num(t.get('layer'),0)<0:continue
        for p in polys(g):
            if p.area>3 and BB.contains(p.representative_point()):blds.append([i,t,p])
log('b',len(blds),'parts',len(parts))
btree=STRtree([b[2] for b in blds])
cov=collections.defaultdict(list)
for k,(i,t,p) in enumerate(parts):
    for j in btree.query(p):
        if blds[j][2].intersection(p).area>.5*p.area:cov[j].append(k)
OVR={'w1509499373':12,'w4390874':14,'w29132806':20,'r12267199':22,'w4368869':22,'w32447891':18}
final=[] # id,tags,poly,ispart
for j,b in enumerate(blds):
    if j in cov:
        pu=unary_union([parts[k][2].buffer(.05) for k in cov[j] if num(parts[k][1].get('min_height'),0)<6])
        rest=b[2].difference(pu).buffer(-.6).buffer(.6)
        if b[0]=='w24900009':
            for p in polys(rest):log(' radhus rest',round(p.area),p.centroid.wkt)
        if rest.area>.08*b[2].area or rest.area>150:
            for p in polys(rest):
                if p.area>12:final.append([b[0],b[1],p,2])
    else:final.append([b[0],b[1],b[2],0])
for i,t,p in parts:
    if BB.contains(p.representative_point()):final.append([i,t,p,1])
# levels inference from mapped neighbours
def cat(t):
    b=t.get('building',t.get('building:part','yes'))
    if b in HOUSE:return 0
    if b in SMALL:return 1
    if b in('apartments','residential','dormitory'):return 2
    if b in OFF:return 3
    if b in IND:return 4
    if b in('church','chapel','cathedral','religious','mosque','temple'):return 5
    if b=='roof':return 6
    return 7
cats=np.array([cat(b[1]) for b in final]);cen=np.array([b[2].centroid.coords[0] for b in final])
lev=np.array([num(b[1].get('building:levels'),np.nan) for b in final])
DL={0:2,1:1,2:4,3:4,4:2,5:3,6:1,7:3};known={}
for c in(0,2,3,4,7):
    m=(cats==c)&(lev>0)&(np.array([b[3]!=1 for b in final]))
    known[c]=(cKDTree(cen[m]),lev[m]);
m=(cats==2)&np.array(['roof:shape' in b[1] for b in final])
rk=cKDTree(cen[m]);rv=np.array([b[1].get('roof:shape')=='flat' for b in np.array(final,dtype=object)[m]])
log('categories',np.bincount(cats))
skin=[];out=[]
rng=np.random.default_rng(7)
LANDM={}
for k,(i,t,p,ip) in enumerate(final):
    c=cats[k];b=t.get('building',t.get('building:part','yes'));area=p.area
    p=shapely.simplify(p,.18 if area<400 else .3)
    if p.is_empty or p.geom_type!='Polygon' or p.area<2.5:continue
    p=shapely.geometry.polygon.orient(p,1)
    mr=p.minimum_rotated_rectangle
    mc=np.array(mr.exterior.coords) if mr.geom_type=='Polygon' else np.zeros((5,2))
    s1,s2=np.hypot(*(mc[1]-mc[0])),np.hypot(*(mc[2]-mc[1]));wid,ln=min(s1,s2),max(s1,s2)
    rs=t.get('roof:shape')
    if rs is None:
        if c==0:rs='gabled'
        elif c==1:rs='flat' if (b in('container','bunker','kiosk') or area>130 or int(re.sub(r'\D','',i) or 0)%10<3) else 'gabled'
        elif c==2:
            d,ix=rk.query(cen[k],k=7,distance_upper_bound=350);ix=ix[np.isfinite(d)]
            if len(ix)>=2:rs='flat' if rv[ix].mean()>.5 else 'gabled'
            else:rs='gabled' if wid<15 else 'flat'
            if wid>24 and area/ (wid*ln+1)>.8:rs='flat'
        elif c==5:rs='gabled'
        elif c==7 and wid<13 and area<500:rs='gabled'
        else:rs='flat'
        if ip==1:rs='flat'
    L=lev[k]
    if not(L>0):
        if t.get('building:levels')=='0':L=0
        elif c in known:
            d,ix=known[c][0].query(cen[k],k=5,distance_upper_bound=300);ix=ix[np.isfinite(d)]
            L=float(np.median(known[c][1][ix])) if len(ix)>=2 else DL[c]
            if c==0:L=min(L,3)
            if c==4:L=min(L,3)
            if area<60 and c!=0:L=min(L,1.5)
        else:L=DL[c]
        if c==2 and wid<9 and area<140:L=min(L,2)
    fh={0:2.7,1:2.5,2:3.05,3:3.7,4:4.5,5:4.2,6:3.5,7:3.6}[c]
    eave=L*fh+(.5 if c in(0,1) else .9)
    if c==1:eave=2.5 if area<70 else 3.6
    if c==5:eave=9 if area>250 else 5
    if c==6:eave=4
    rh=num(t.get('roof:height'));H=num(t.get('height'));mh=num(t.get('min_height'),0)
    if mh==0 and t.get('building:min_level'):mh=num(t['building:min_level'],0)*3.2
    if rs in('flat',):rh=0
    elif rh is None:
        sl={0:.72,1:.45,2:.55,5:1.05}.get(c,.55)
        rh=min(wid/2*sl,{0:4.2,1:2.,2:4.6,5:11}.get(c,4.5))
        if rs in('pyramidal','dome','onion'):rh=min(wid*.5,8) if b not in('church','cathedral') else wid*1.1
        if rs=='skillion':rh=min(wid*.18,2.5)
        if rs=='round':rh=wid*.25
    if H is None and i in OVR:H=OVR[i]
    if i in OVR and rs=='flat' and i in('r12267199','w4368869','w29132806'):rs='hipped';rh=3
    if H is not None:eave=max(H-rh,mh+.3)
    if i=='w292242405':eave=63
    if i=='w292242403':eave=66
    if i=='w810259696':eave=.9;rh=0;rs='flat'
    if i=='w935939345':eave=2.2
    eave=max(eave,mh+.3)
    # colours
    wc=col(t.get('building:colour'));rc=col(t.get('roof:colour'));h=int(re.sub(r'\D','',i) or 0)*2654435761%4294967296
    central=math.hypot(cen[k][0]+100,cen[k][1]-600)<2600
    bm=t.get('building:material')
    if wc is None:
        P=MATW.get(bm)
        if P is None:
            P=wood if c in(0,1) else indus if c==4 else plas if (c==2 and central and rs!='flat') else (brick if h%5<2 else modern) if c==2 else (glass if h%3 or eave>30 else modern) if c==3 and eave>12 else plas if c in(5,) else (plas if h%2 else brick)
        wc=P[(h>>8)%len(P)]
    if rc is None:
        rc=MATR.get(t.get('roof:material'))
        if rc is None:
            P=flatr if rs=='flat' else (cityr if (c!=0 and central) else tile);rc=P[(h>>12)%len(P)]
    if i in('w810259696','w810259693','w935939345','w910589017','w397360404'):rc=pal('#f0eee8');wc=pal('#e6e6e0')
    if i in('w292242405','w292242403','w404712578','w621514223','w503349980','w1062312302','w1062312303','w1062316583','w1062316584'):wc=pal('#7f4a3c')
    if i in('w545260792','w727490336','w995726956','w995726957','w995726958'):wc=pal('#a4acb0');rc=pal('#8a9093')
    if i=='w503263073':rc=pal('#6e5a54')
    st={0:1,1:0,2:2,3:3,4:4,5:5,6:0,7:2}[c]
    if ip==1:
        par=t.get('building:part');st=3 if (bm in('glass','mirror') or eave-mh>30) else 2
        if eave-mh<3.5:st=0
    if b in('retail','supermarket'):st=6
    if b=='roof' or t.get('building:part')=='roof':st=7
    if b=='greenhouse':st=8;rc=wc=pal('#b8ccc4')
    if i=='w173145217' or (ip==1 and abs(cen[k][0]+4690)<140 and abs(cen[k][1]-6076)<140):st=0
    out.append(dict(id=i,p=p,e=eave,m=mh,rh=rh or 0,rs=rs,rd=t.get('roof:direction'),ro=t.get('roof:orientation'),w=wc,r=rc,s=st,c=int(c),wid=wid,ln=ln))
out.append(dict(id='mono',p=Point(-2858,1970).buffer(1.5,quad_segs=2),e=15.5,m=0,rh=1.5,rs='pyramidal',rd=None,ro=None,w=pal('#a4a29a'),r=pal('#a4a29a'),s=0,c=7,wid=3,ln=3))
log('buildings out',len(out),collections.Counter(o['rs'] for o in out).most_common(14))
# remove outline of Holmenkollen where stepped parts exist handled by coverage
# ---------- ground polygons
log('ground')
G=[] # prio,mat,poly
def add(pr,m,g):
    for p in polys(g):
        if p.area>4:G.append((pr,m,p))
for p in sea:add(5,9,p)
WMAT={}
tagpolys=[]
for i,t,g in A:
    if ('building' in t and t['building']!='no') or 'building:part' in t:continue
    if num(t.get('layer'),0)<0 or t.get('location')=='underground' or t.get('tunnel') in('yes','culvert'):continue
    n,l,le,mm,am,hw=(t.get(k) for k in('natural','landuse','leisure','man_made','amenity','highway'))
    if t.get('indoor') in('yes','room','area'):continue
    if n in('bay','peninsula','strait','cliff','ridge','valley','coastline','peak') :continue
    if n=='water' or l in('reservoir','basin') or t.get('waterway')in('riverbank','dock'):add(5.1,9,g);continue
    if le=='swimming_pool':add(8,15,g);continue
    if n=='wood' or l=='forest':add(3,2,g);continue
    if n in('scrub','shrubbery','heath'):add(3.5,14,g);continue
    if n in('grassland','meadow') or l in('meadow','grass','village_green','recreation_ground','cemetery','greenfield'):add(3.2,0,g);continue
    if n=='sand' or n=='beach':add(5.5,7 if t.get('surface')not in('gravel','pebblestone') else 6,g);continue
    if n in('bare_rock','rock','scree','stone','shingle'):add(5.5,8,g);continue
    if n=='wetland':add(3.3,17,g);continue
    if l=='flowerbed':add(6,19,g);continue
    if l in('farmland','orchard'):add(2,13,g);continue
    if l=='allotments':add(2.1,1,g);continue
    if le=='pitch' or le=='track':
        s=t.get('surface','');sp=t.get('sport','')
        m=11 if (le=='track' or s in('tartan','rubber') ) else 21 if 'tennis' in sp else 7 if ('beach' in sp or s=='sand') else 22 if s in('asphalt','concrete','paved') or 'basketball' in sp or 'skate' in sp else 6 if s in('gravel','fine_gravel','dirt') else 10
        add(7,m,g);continue
    if le in('playground',):add(6.5,7,g);continue
    if le in('park','garden','common','golf_course','nature_reserve','dog_park','miniature_golf'):
        if le!='nature_reserve':add(2.5,0,g)
        continue
    if am=='parking' or am=='bicycle_parking':
        if t.get('parking')in('underground','multi-storey','rooftop'):continue
        add(6.2,16 if am=='parking' and t.get('surface') not in('gravel','fine_gravel','unpaved') else 16,g);continue
    if hw in('pedestrian','footway','service','platform','path','residential','living_street') or t.get('railway')=='platform' or t.get('public_transport')=='platform' or t.get('place')=='square':
        if t.get('area')!='yes' and hw in('service','residential','living_street','path','footway','pedestrian') and i[0]=='w':continue
        s=t.get('surface','');m=5 if s in('sett','cobblestone','unhewn_cobblestone') else 4 if s=='asphalt' and hw=='service' else 6 if s in('gravel','fine_gravel','unpaved','dirt','ground') else 20 if s=='wood' else 0 if s=='grass' else 3
        add(6.1 if t.get('place')!='square' else 5.9,m,g);continue
    if mm in('pier','quay','breakwater','groyne') :
        add(7.5,20 if mm=='pier' and t.get('surface') not in('concrete','asphalt','paving_stones') else 22,g);continue
    if mm=='bridge' or mm=='tunnel':continue
    if l=='residential':add(1,1,g);continue
    if l=='railway':add(2.2,12,g);continue
    if l in('construction','brownfield','landfill','quarry'):add(2.3,18,g);continue
    if l in('industrial','commercial','retail','garages','depot','port'):add(1.2,22,g);continue
    if le=='outdoor_seating':add(6.6,3,g);continue
log('urban paving')
big=[(o['p'],9 if (math.hypot(o['p'].centroid.x+300,o['p'].centroid.y-1000)<2900 or o['c'] in(3,4)) else 2.2) for o in out if o['c'] in(2,3,4,5,7) and o['p'].area>160]
cell=collections.defaultdict(list)
for q in big:
    c=q[0].centroid;cell[int(c.x//2000),int(c.y//2000)].append(q)
for k,v in cell.items():
    u=unary_union([p.buffer(b,quad_segs=1,join_style='mitre',mitre_limit=1.5) for p,b in v]).simplify(1.)
    add(1.5,3,u)
G.sort(key=lambda q:q[0])
log('ground polys',len(G))
pickle.dump(dict(out=out,G=G,PAL=PAL,sea=sea),open('mid.pkl','wb'),4)
