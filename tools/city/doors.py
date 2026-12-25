from rt import *
import pickle,random,re
random.seed(7);A,S=pickle.load(open('addr.pkl','rb'))
import numpy as np
from scipy.spatial import cKDTree
A=[(float(a[0]),float(a[1]),a[2],a[3]) for a in A if re.match(r'^\d+ ?[A-Za-z]?$',a[3])];T=cKDTree([(a[0],a[1]) for a in A])
K={'restaurant':'hot','fast_food':'hot','bakery':'cake','pastry':'cake','confectionery':'cake','florist':'flower','pharmacy':'med','books':'par','clothes':'par','shoes':'par','post_office':'par','toys':'par','sports':'par','stationery':'par','gift':'par','electronics':'par','bicycle':'par','music':'par','optician':'par','lawyer':'doc','architect':'doc','notary':'doc','estate_agent':'doc'}
N={'hot':'Restaurant','cake':'Bakery','flower':'Florist','med':'Pharmacy','books':'Bookshop','clothes':'Clothes shop','shoes':'Shoe shop','post_office':'Post office','toys':'Toy shop','sports':'Sports shop','stationery':'Stationer','gift':'Gift shop','electronics':'Electronics shop','bicycle':'Bike shop','music':'Music shop','optician':'Optician','lawyer':'Law firm','architect':'Architects','notary':'Law firm','estate_agent':'Estate agent'}
P=[]
for s in S:
    g=K.get(s[2]);
    if not g:continue
    st,nr=s[3],s[4]
    if not(st and nr):
        d,i=T.query((float(s[0]),float(s[1])))
        if d>14:continue
        st,nr=A[i][2],A[i][3]
    P.append([float(s[0]),float(s[1]),st,nr,g,N.get(s[2]) or N[g]])
random.shuffle(P);random.shuffle(A)
# spread them: at most a few per 150 m square and kind
def thin(L,c,n,kind=lambda a:0):
    q={};o=[]
    for a in L:
        k=(int(a[0]//c),int(a[1]//c),kind(a));q[k]=q.get(k,0)+1
        if q[k]<=n:o.append(a)
    return o
P=thin(P,200,2,lambda a:a[4]);D=[[a[0],a[1],a[2],a[3],'',''] for a in thin(A,150,2)]
print('candidates',len(P),len(D))
JS="""L=>{const O=OSLO,W=O.world,C=O.city,N=O.meta.names,no={};const out=[],bad=s=>{no[s]=(no[s]||0)+1};
for(const a of L){const ok=e=>e.k>=3&&e.k<=8&&!(e.f&12)&&e.L>6,n=C.near(a[0],a[1],60,e=>ok(e)&&N[e.n]===a[2]);if(!n){bad('street');continue}
 const q=C.at(n.e,n.s),side=(a[0]-q.x)*q.dy-(a[1]-q.y)*q.dx>0?1:-1,h=n.e.w/2+Math.max(.7,n.e.s*.55);let hit=null;
 for(const o of[h,h-.8,h+.8,h-1.8]){const x=q.x+q.dy*o*side,y=q.y-q.dx*o*side;if(q.z>.3||!W.tile(x,y))continue;let w=false;W.walls(x,y,1.1,()=>w=true);const m=W.mat(x,y);if(w||W.roof(x,y)||m===9||m===206||m===200)continue;hit=[x,y];break}
 if(!hit){bad('blocked');continue}out.push([Math.round(hit[0]*10)/10,Math.round(hit[1]*10)/10,a[2],a[3].replace(' ',''),a[4],a[5]])}
return[out,no]}"""
R=[[],[]];T0=time.time()
with sync_playwright() as p:
    b,pg,L=start(p,900,900);pg.evaluate("()=>{OSLO.begin();OSLO_RACE.S.mode='free';OSLO.st.hold=true}")
    for tx in range(-4,3):
        for ty in range(-1,4):
            X,Y=tx*1000+500,ty*1000+500;Q=[[a for a in M if tx*1000<=a[0]<tx*1000+1000 and ty*1000<=a[1]<ty*1000+1000] for M in(P,D)]
            if not(Q[0] or Q[1]):continue
            pg.evaluate(f"()=>{{OSLO.pl.x={X};OSLO.pl.y={Y};OSLO.st.free={{x:{X},y:{Y}}};OSLO.st.zoom=16}}")
            for _ in range(300):
                if pg.evaluate(f"()=>{{OSLO.tick(.01);return[-520,0,520].every(a=>[-520,0,520].every(b=>OSLO.world.ready({X}+a,{Y}+b)))}}"):break
                time.sleep(.05)
            for i in(0,1):
                o,no=pg.evaluate(JS,Q[i]);R[i]+=o;print(round(time.time()-T0),tx,ty,i,len(Q[i]),len(o),no,flush=True)
    b.close()
import collections
print(len(R[0]),len(R[1]),collections.Counter(r[4] for r in R[0]))
json.dump({'p':R[0],'d':[r[:4] for r in R[1]]},open('/home/claude/site3/data/courier.json','w'),ensure_ascii=False,separators=(',',':'))
