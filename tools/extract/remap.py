import json,os,sys
def key(r):return tuple(r[0][0]),tuple(r[0][1]),tuple(r[0][-2]),sum(len(q)-1 for q in r)
S={}
if sys.argv[1]=='a':
    old={}
    for l in open('skout.jsonl'):
        k,ox,oy,v,f=json.loads(l);n=len(f);z=lambda i:(round(v[i][0]+ox,1),round(v[i][1]+oy,1));old[z(0),z(1),n]=(ox,oy,v,f)
    out=open('sk_ok.jsonl','w');miss=open('sk_miss.jsonl','w');m=0
    for l in open('skin.jsonl'):
        k,r=json.loads(l);q=(round(r[0][0][0],1),round(r[0][0][1],1)),(round(r[0][1][0],1),round(r[0][1][1],1)),sum(len(a)-1 for a in r)
        if q in old:out.write(json.dumps([k,*old[q]])+'\n')
        else:miss.write(l);m+=1
    print('missing',m)
