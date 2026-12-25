# overview map 4 m/px
import pickle,numpy as np,cv2
mid=pickle.load(open('mid.pkl','rb'));R=pickle.load(open('roads.pkl','rb'))
X0,Y0,X1,Y1=-7000,-8000,12000,8000;S=4;SH=4
W,H=(X1-X0)//S,(Y1-Y0)//S
im=np.zeros((H,W,3),np.uint8);im[:]=(122,150,132)[::1]
def rgb(h):return (int(h[5:7],16),int(h[3:5],16),int(h[1:3],16))
C={0:'#8fae6a',1:'#93a577',2:'#4c7048',3:'#b9b4a8',4:'#77777a',5:'#a8a196',6:'#b5a88c',7:'#d8c79c',8:'#a09c94',9:'#3d7391',10:'#6aa35a',11:'#b06048',12:'#8e867c',13:'#bfb77c',14:'#6f8a58',15:'#6cc0d4',16:'#8a8a8c',17:'#7c9470',18:'#b09c80',19:'#c08a8a',20:'#a88c68',21:'#b87050',22:'#aeaaa2'}
im[:]=rgb('#8ea276')
f=lambda r:np.round((np.array(r)-[X0,Y1])*[1,-1]/S*(1<<SH)).astype(np.int32)
for pr,m,g in mid['G']:
    cv2.fillPoly(im,[f(r.coords) for r in[g.exterior,*g.interiors]],rgb(C[m]),cv2.LINE_AA,SH)
rc={0:'#e8b45a',1:'#e8b45a',2:'#efe6d2',3:'#efe6d2',4:'#e6e2d8',5:'#dcd8d0',6:'#dcd8d0',7:'#c4c0b8',8:'#e0d6c4',9:'#dcd8d0',10:'#a89c80',11:'#4a86b8',12:'#4c4a4c',13:'#d07030'}
for e in sorted(R['E'],key=lambda e:-e['k'] if e['k']<11 else 5-e['k']*.01):
    if e['f']&4 or (e['k']==7 and e['f']&64):continue
    w=max(1,round(e['w']*1.25/S)) if e['k']<11 else 1
    cv2.polylines(im,[f(e['c'])],False,rgb(rc[e['k']]),w,cv2.LINE_AA,SH)
for o in mid['out']:
    if o['p'].area<35:continue
    p=o['p'];cv2.fillPoly(im,[f(r.coords) for r in[p.exterior,*p.interiors]],tuple(int(v*.85) for v in rgb(mid['PAL'][o['r']])),cv2.LINE_AA,SH)
cv2.imwrite('ov.png',im)
cv2.imwrite('../site/data/map.webp',im,[cv2.IMWRITE_WEBP_QUALITY,72])
cx,cy=int((0-X0)/S),int((Y1-0)/S)
cv2.imwrite('ovc.png',im[cy-420:cy+220,cx-600:cx+300]);cv2.imwrite('ovs.jpg',cv2.resize(im,None,fx=.32,fy=.32,interpolation=cv2.INTER_AREA))
