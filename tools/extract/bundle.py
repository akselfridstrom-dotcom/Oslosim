import json,os,glob
D='../site/data'
for I in range(7):
    for J in range(6):
        o={}
        for i in range(I*3,min(19,I*3+3)):
            for j in range(J*3,min(16,J*3+3)):o[f'{i}_{j}']=json.load(open(f'{D}/t{i}_{j}.json'))[0]
        if o:open(f'{D}/b{I}_{J}.json','w').write('[\n'+',\n'.join(json.dumps([k,v]) for k,v in o.items())+'\n]')
for f in glob.glob(D+'/t*_*.json'):os.replace(f,'tiles/'+os.path.basename(f))
