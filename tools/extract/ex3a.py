import pickle,json,numpy as np
d=pickle.load(open('mid.pkl','rb'));n=0
with open('skin.jsonl','w') as f:
    for k,o in enumerate(d['out']):
        if o['rs'] in('flat','skillion','pyramidal','dome','onion','round','cone') : continue
        p=o['p']
        if len(p.exterior.coords)==5 and not p.interiors: continue
        if len(p.exterior.coords)>220: continue
        f.write(json.dumps([k,[[list(map(lambda c:[round(c[0],2),round(c[1],2)],r.coords))][0] for r in [p.exterior,*p.interiors]]])+'\n');n+=1
print(n)
