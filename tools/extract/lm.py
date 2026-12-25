import osmium,collections
pat=['Operahuset','Slottet','Det kongelige slott','Rådhus','Munch','MUNCH','Deichman Bj','Akershus','Domkirke','Stortinget','Nationaltheatret','Oslo S','Sentralstasjon','Plaza','Posthuset','Postgiro','Holmenkoll','Ullevaal','Monolitten','Vigeland','Nasjonalmuseet','Astrup','Fram','Barcode','Oslo Spektrum','Lambda','Bygdøy','Vikingskip','Kon-Tiki','Bislett','Intility','Jordal','Sørenga','Tjuvholmen','Aker Brygge','Youngstorget','Ekeberg','Trefoldighets','DNB','PwC','Universitetets aula','Grand Hotel','Historisk museum','Rikshospitalet','Y-blokka','Høyblokka','Tøyenbadet','Colosseum','Sagene kirke','Lilleborg']
class H(osmium.SimpleHandler):
    def __init__(s):super().__init__();s.p=collections.Counter()
    def f(s,o,k,loc=None):
        t=o.tags;n=t.get('name','')
        if n and any(p in n for p in pat) and ('building' in t or 'building:part' in t or 'man_made' in t or 'tourism' in t or 'leisure' in t):
            print(k,o.id,loc,{a.k:a.v for a in t if a.k in('name','building','building:part','height','building:levels','min_height','roof:shape','roof:colour','building:colour','man_made','tourism','leisure','roof:height','type')})
    def way(s,w):
        try:l=(round(w.nodes[0].lon,4),round(w.nodes[0].lat,4))
        except:l=None
        s.f(w,'w',l)
        if 'building:part' in w.tags:
            for a in w.tags:s.p[a.k]+=1
    def relation(s,r):s.f(r,'r')
h=H();h.apply_file('../osm/Oslo.osm.pbf',locations=True);print(h.p.most_common(30))
