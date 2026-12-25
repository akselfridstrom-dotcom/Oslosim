import pickle
A,W,N=pickle.load(open('raw.pkl','rb'))
want=['Akershus slott','Olaf Ryes plass','Oslo sentralstasjon (Oslo S)','Nationaltheatret','Monolitten','Ullevaal Stadion','Bislett stadion','Framhuset;Frammuseet','Botanisk hage','Sørenga Sjøbad','Astrup Fearnley Museet','Astrup Fearnley-museet','Nasjonalmuseet','St. Hanshaugen','Ekebergparken','Vigelandsparken','Frognerparken','Youngstorget','Nydalen','Mathallen','Mathallen Oslo','Grønland torg','Majorstuen','Intility Arena','Damstredet','Tjuvholmen','Aker Brygge','Holmenkollbakken','Lambertseter','Grorud','Bygdøy kongsgård','Alnabru','Universitetsplassen','Karl Johans gate']
for i,t,g in A:
    if t.get('name') in want: c=g.centroid;print(t['name'],round(c.x),round(c.y),round(g.area))
for i,t,p in N:
    if t.get('name') in want: print('N',t['name'],round(p[0]),round(p[1]),t.get('place'))
