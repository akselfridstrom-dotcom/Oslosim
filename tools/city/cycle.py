# bike lanes from OpenStreetMap, side by side with the streets in roads.json -> data/cycle.json
import osmium,pickle,math,collections,json,re,numpy as np,shapely
from shapely import STRtree,LineString,box
def num(s,d=None):
    m=re.search(r'-?\d+(?:[.,]\d+)?',str(s)) if s is not None else None
    return float(m.group().replace(',','.')) if m else d
src=open('/home/claude/build/rd.py').read()
A,W,N=pickle.load(open('/home/claude/build/raw.pkl','rb'));mid=pickle.load(open('/home/claude/build/mid.pkl','rb'))
exec(src[src.index('X0,Y0,NX'):src.index("names=[''];")].replace("print('ways',len(ways))",''))
R=pickle.load(open('roads2.pkl','rb'));E=R['E'];nxy=R['nxy'];nm=R['names']
tags={}
class H(osmium.SimpleHandler):
    def way(s,w):
        t=w.tags
        if 'highway' in t:
            d={k.k:k.v for k in t if k.k.startswith('cycleway') or k.k in('oneway','oneway:bicycle','width','segregated','foot','bicycle','surface','surface:colour','colour','lane_markings')}
            tags[w.id]=d
H().apply_file('/home/claude/osm/Oslo.osm.pbf')
CW=[0,1.2,1.5,1.8,2.0,2.2,2.5,3.0]
def side(t,s,ow):
    g=lambda k:t.get(f'cycleway:{s}{k}',t.get(f'cycleway:both{k}',t.get(f'cycleway{k}') if t.get('cycleway') in('lane','track','opposite_lane','opposite_track','shared_lane') else None))
    v=t.get(f'cycleway:{s}',t.get('cycleway:both'))
    if v is None:
        c=t.get('cycleway')
        if c in('lane','track','shared_lane') and (s=='right' or not ow):v=c
        elif c in('opposite_lane','opposite_track') and s=='left':v=c[9:];
    if v is None and s=='right' and 'lane' in t.get('cycleway:lanes:forward',t.get('cycleway:lanes','')).split('|')[-1:]:v='lane'
    if v is None and s=='left' and not ow and 'lane' in t.get('cycleway:lanes:backward','').split('|')[-1:]:v='lane'
    if v in('exclusive','advisory','opposite_lane'):v='lane'
    if v=='lane' and g(':lane')=='pictogram':v='shared_lane'
    if v not in('lane','track','shared_lane'):return None
    col=(g(':surface:colour') or g(':colour') or '').lower();sf=g(':surface') or ''
    w=num(g(':width'))
    rev=(g(':oneway')=='-1') or (t.get('cycleway','').startswith('opposite') and s=='left')
    return dict(v=v,w=w,grey=col in('grey','gray','black') or sf in('sett','paving_stones','cobblestone'),known=col!='',rev=rev)
PB=STRtree([LineString(c) for i,t,r,c,cl in W if t.get('highway') in('footway','cycleway','path') and t.get('bridge') not in(None,'no')])
raw=[];ne=0;out=[];st=collections.Counter();km=collections.Counter();bad=0;TP=[]
for i in range(1):pass
trees=[(p[0],p[1]) for p in ([n[2] for n in N if n[1].get('natural')=='tree'])];tt=STRtree(shapely.points(np.array(trees)))
for i,t,refs,c,k in ways:
    if not BB.intersects(LineString(c)):continue
    rv=t.get('oneway')=='-1'
    if rv:refs=refs[::-1];c=c[::-1]
    T=tags.get(i,{});s0=0;js=[]
    for q in range(1,len(refs)):
        if q==len(refs)-1 or use[(k>10,refs[q])]>1:
            e=E[ne]
            if abs(nxy[e['a']][0]-c[s0][0])+abs(nxy[e['b']][1]-c[q][1])>.5 or e['k']!=k:bad+=1
            js.append(ne);ne+=1;s0=q
    if k>7 or not js:continue
    ow=bool(E[js[0]]['f']&1);L,Rr=side(T,'left',ow),side(T,'right',ow)
    if rv:L,Rr=Rr,L
    if not L and not Rr:continue
    e0=E[js[0]];real=lambda z:z and z['v']!='shared_lane'
    wl=[(z['w'] if z and z['w'] and 1<=z['w']<=3.2 else 1.8) if real(z) else 0 for z in(L,Rr)]
    ls=LineString(c);m=max(2,int(ls.length/12));P=shapely.line_interpolate_point(ls,np.linspace(.08,.92,m),normalized=True)
    dq=lambda tree,f,far:(lambda r:float(np.quantile(r[1],f)) if len(r[1])>m*.3 else far)(tree.query_nearest(P,max_distance=20,return_distance=True,all_matches=False))
    b12,b20=dq(bt,.12,20),dq(bt,.2,20);tr=dq(tt,.1,20)
    lane=e0['l'];lw={0:3.7,1:3.6,2:3.4,3:3.3,4:3.2,5:3.}.get(k,3.);tw=num(T.get('width'))
    if any(wl):
        cars=lane*lw+{0:2,1:1.4,2:1,3:.8,4:.6,5:.4}.get(k,.4)
        if ow and lane==1:cars=3.4
        need=(1 if ow else 2)*2.5+(max(0,lane-(1 if ow else 2)))*2.6
        full=tw if tw and tw>need+sum(wl)*.7 else cars+sum(wl)
        cap=min(2*b12-.9,2*tr-.9,30);st['wanted wider than the space' if full>cap else 'fits']+=1
        w=max(min(full,cap),e0['w'])
        if w-sum(wl)<need: # tight: narrower lanes first
            f=max(0,(w-need)/sum(wl));wl=[max(1.2,x*f) if x else 0 for x in wl]
        code=[min(range(1,8),key=lambda q:abs(CW[q]-x)) if x else 0 for x in wl]
        while w-sum(CW[q] for q in code)<(1 if ow else 2)*2.3 and max(code)>1:code[code.index(max(code))]-=1
        free=w-sum(CW[q] for q in code)
        if free<(1 if ow else 2)*2.2:st['too narrow for cars beside it']+=1;w=sum(CW[q] for q in code)+(1 if ow else 2)*2.2
        sd=e0['s'];sd=max(0,min(sd,b20-w/2-.15)) if sd else 0;sd=sd if sd>=.6 else (.6 if e0['s'] and b20-w/2>.5 else 0)
    else:w=None;code=[0,0];sd=None
    f=code[0]|code[1]<<3
    for b,z in enumerate((L,Rr)):
        if not z:continue
        if z['v']=='track':f|=64<<b
        if z['grey']:f|=256<<b
        if z['rev']:f|=1024<<b
        if z['v']=='shared_lane':f|=4096<<b
        x=ls.length/1000;km[z['v']]+=x;km['colour red tagged' if z['known'] and not z['grey'] else 'grey tagged' if z['grey'] else 'colour not tagged']+=x if z['v']!='shared_lane' else 0
    for j in js:
        e=E[j]
        if e['f']&4:st['tunnel']+=1;continue
        W_,S_,F_=(w if w else e['w']),(sd if w and e['s'] else e['s']),f
        if w and (e['f']&2 or max(e['z'])>.3): # a bridge keeps its full width: the lanes take from the pavement, then get narrower
            tot=e['w']+2*e['s'];pb=PB.query_nearest(shapely.line_interpolate_point(LineString(e['c']),np.linspace(.1,.9,9),normalized=True),max_distance=12,return_distance=True,all_matches=False)[1];tot=max(e['w'],min(tot,2*(float(np.quantile(pb,.2))-1.5))) if len(pb)>4 else tot;W_=min(w,tot);cd=list(code);nd=(1 if ow else 2)*2.3
            while W_-sum(CW[q] for q in cd)<nd and max(cd)>1:cd[cd.index(max(cd))]-=1
            while W_-sum(CW[q] for q in cd)<nd*.94 and max(cd)>0:cd[cd.index(max(cd))]=0;st['no room on bridge']+=1
            S_=(tot-W_)/2;S_=S_ if S_>=.6 else 0;F_=f&~63|cd[0]|cd[1]<<3;st['bridge']+=1
        out.append([j,round(W_*10),round(S_*10),F_])
        raw.append((nm[e['n']],e['L'],e['w'],w or e['w'],e['s'],sd,code,f))
print('edges',ne,len(E),'mismatch',bad,'with bike lanes',len(out),st);print({k:round(v,1) for k,v in km.items()})
# separate paths: red ones, and those for bikes only (yellow middle line)
B=BB;pt=[]
for i,t,refs,c,cl in W:
    h=t.get('highway')
    if h not in('cycleway','path','footway') or t.get('tunnel') in('yes','building_passage','culvert') or num(t.get('layer'),0)<0 or t.get('bridge') not in(None,'no') or t.get('area')=='yes':continue
    T=tags.get(i,{});red='red' in(T.get('surface:colour'),T.get('colour'),T.get('cycleway:surface:colour'))
    if h!='cycleway' and not red:continue
    only=h=='cycleway' and (T.get('foot') in('no','use_sidepath') or T.get('segregated')=='yes');
    if T.get('surface','asphalt') not in('asphalt','paved','concrete'):only=False
    if not(red or only):continue
    ls=LineString(c);
    if not B.contains(ls):continue
    ww=num(T.get('width'));w=ww if ww and .5<ww<12 else 2.6
    one=T.get('oneway') in('yes','-1');cc=np.array(shapely.simplify(ls,.25).coords)
    if T.get('oneway')=='-1':cc=cc[::-1]
    pt.append([(1 if red else 0)|(2 if one else 0)|(4 if T.get('segregated')=='yes' else 0),round(w*10)]+[int(v) for v in np.round(np.r_[cc[:1],np.diff(np.round(cc*10)/10,axis=0)]*10).ravel()]);km['path red' if red else 'path bikes only']+=ls.length/1000
print('paths',len(pt),{k:round(v,1) for k,v in km.items() if 'path' in k})
out.sort();q=0;z=[]
for a in out:z+=[a[0]-q,*a[1:]];q=a[0]
json.dump({'e':z,'p':pt},open('/home/claude/site3/data/cycle.json','w'),separators=(',',':'));import os;print(os.path.getsize('/home/claude/site3/data/cycle.json'))
g=collections.defaultdict(list)
for n,l,w0,w1,s0,s1,cd,f in raw:g[n].append((l,w0,w1,s0,s1 if s1 is not None else s0,cd,f))
for n,v in sorted(g.items(),key=lambda a:-sum(x[0] for x in a[1]))[:32]:
    l=np.array([x[0] for x in v]);print(n or '(no name)',round(l.sum()),'m width',[round(float(np.average([x[i] for x in v],weights=l)),1) for i in(1,2)],'pavement',[round(float(np.average([x[i] for x in v],weights=l)),1) for i in(3,4)],collections.Counter(str(x[5]) for x in v).most_common(2))
pickle.dump(raw,open('cycle.pkl','wb'))
