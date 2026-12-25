import pickle,collections,numpy as np
from base import *
out=pickle.load(open('/home/claude/build/mid.pkl','rb'))['out'];gone,cut=pickle.load(open('cut.pkl','rb'));roofs=pickle.load(open('roofs.pkl','rb'))
print({k:v for k,v in out[0].items() if k!='p'});c=collections.Counter()
G=[k for k in gone];
for k in G:
    o=out[k];a=o['p'].area;c[(round(o['e']),'<20' if a<20 else '<80' if a<80 else '<300' if a<300 else 'big')]+=1
print(sorted(c.items(),key=lambda q:-q[1])[:30])
for k in sorted(G,key=lambda k:-out[k]['p'].area*(out[k]['e']>5))[:20]:p=out[k]['p'].representative_point();print(round(p.x),round(p.y),round(out[k]['p'].area),out[k]['e'],out[k]['s'])
