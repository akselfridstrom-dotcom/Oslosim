# What the air does over Oslo: thermals and gentle lift or sink, worked out from the city map and the heights
import numpy as np, json
from PIL import Image
D='/home/claude/site3/data/';X0,Y0,W,Hh=-7000,-8000,19000,16000
im=np.asarray(Image.open(D+'map.webp').convert('RGB')).astype(int);H,Wd,_=im.shape
q=np.asarray(Image.open(D+'rough.webp').convert('RGB')).astype(int);h=(q[:,:,0]*256+q[:,:,1])/25-20 # row 0 = south
r,g,b=im[...,0],im[...,1],im[...,2]
from collections import Counter
s=(im[::16,::16]//16).reshape(-1,3);print(Counter(map(tuple,s)).most_common(14))
for n,x,y in[('fjord',-3500,-3500),('forest',-6000,7000),('Holmenkollen',-4691,6076),('Slottsparken',-1400,900),('Bjorvika',300,-200),('Bislett',-929,1672),('Alnabru',5500,1500),('Sognsvann',-1700,6900),('Maridalsv',1500,7800)]:
    c,rw=int((x-X0)/4),int((Y0+Hh-y)/4);p=im[max(0,rw-10):rw+10,c-10:c+10].reshape(-1,3);print(n,p.mean(0).round(),'height',round(h[int((y-Y0)/31.25),int((x-X0)/31.25)],1))
print('highest',h.max(),[ (int(X0+i*31.25),int(Y0+j*31.25)) for j,i in [np.unravel_index(h.argmax(),h.shape)]])
from scipy.ndimage import uniform_filter
wat=((abs(r-61)<9)&(abs(g-115)<9)&(abs(b-145)<9)).astype(float);frs=((r<90)&(g>95)&(g<130)&(b<90)&(g>r+18)).astype(float)
def box(a,m):return uniform_filter(a,int(m/4),mode='nearest')
W1,F1=box(wat,320),box(frs,320)
at=lambda A,x,y:A[min(H-1,max(0,int((Y0+Hh-y)/4))),min(Wd-1,max(0,int((x-X0)/4)))]
G=250;nx,ny=W//G,Hh//G;base=''.join(chr(65+int(round((.15-.95*at(W1,X0+(i+.5)*G,Y0+(j+.5)*G)-.45*at(F1,X0+(i+.5)*G,Y0+(j+.5)*G)+1)*20))) for j in range(ny) for i in range(nx))
rng=np.random.default_rng(1905);th=[];S=820
for j in range(int(Hh/S)):
    for i in range(int(W/S)):
        x,y=X0+(i+.5+rng.uniform(-.38,.38))*S,Y0+(j+.5+rng.uniform(-.38,.38))*S;u=rng.random();e=rng.random();p=1-1.5*at(W1,x,y)-.75*at(F1,x,y)
        if p<.3 or u>.30+.55*p:continue
        th.append([round(x),round(y),round((105+60*e)*1.15),round((4.2+3.6*p*(.55+.45*rng.random()))*1.3,1)])
json.dump({'g':G,'nx':nx,'ny':ny,'base':base,'th':th},open(D+'air.json','w'),separators=(',',':'))
print(len(th),'thermals',len(base),set(base).__len__())
