import pickle,shapely
A,W,N=pickle.load(open('raw.pkl','rb'))
def near(name,x,y,r):
    print('==',name)
    for i,t,g in A:
        if ('building' in t or 'building:part' in t or 'man_made' in t) and g.distance(shapely.Point(x,y))<r and g.area>40:
            c=g.centroid
            print(i,round(c.x),round(c.y),round(g.area),{k:v for k,v in t.items() if k!='surface'})
near('opera',150,-150,90)
for i,t,g in A:
    n=t.get('name','')
    if n.lower() in('oslo rådhus','oslo domkirke','oslo domkirke (vår frelsers kirke)','stortinget','munchmuseet','det kongelige slott','holmenkollbakken','radisson blu plaza hotel, oslo','posthuset') or 'rådhus' in n.lower() or 'domkirke' in n.lower(): 
        c=g.centroid; print(i,round(c.x),round(c.y),round(g.area),t)
        if n.lower() in('oslo rådhus','munchmuseet','holmenkollbakken','radisson blu plaza hotel, oslo','posthuset','oslo domkirke'): near(n,c.x,c.y,15)
