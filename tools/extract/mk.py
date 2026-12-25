import re
s=open('legs.py').read()
s=s.replace("if not h or h in(","if t.get('tunnel')=='building_passage' or t.get('covered')=='yes' and h in('footway','path','steps','corridor'):continue\n    if not h or h in(",1)
s=s.replace("'bike':dict(r=8.4,f=7.4,c=8.6,p=7,s=1.4)","'bike':dict(r=7.6,f=6.8,c=7.8,p=6.4,s=1.4)")
s=s.replace("tst=(0,0)","munch=(318,-430),maj=(-1965,2210)")
s=s.replace("maj=(-1944,2235),","")
open('legs.py','w').write(s)
