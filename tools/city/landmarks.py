# Looks of well-known buildings (by OpenStreetMap outline) and of ordinary ones. Colours are my own judgement by eye.
# w = wall, r = roof, s = style (1 wood 2 plaster/brick 3 glass front 4 large hall 5 church/castle 6 shop on the ground floor)
OUT={ # outline id: look for every piece inside it
 'r12267199':dict(w='#e6ddc3',r='#77746d',s=2),   # Slottet
 'w29132806':dict(w='#d2b178',r='#5d6560',s=2),   # Stortinget
 'w24900009':dict(w='#7e4c3d',r='#565350',s=2),   # Oslo raadhus
 'w4368869': dict(w='#cda468',r='#8d959b',s=2),   # Nationaltheatret
 'w5004366': dict(w='#e2d2a6',r='#949ba2',s=2),   # Domus media
 'r13943077':dict(w='#e2d2a6',r='#949ba2',s=2),   # Domus academica
 'w5004360': dict(w='#e2d2a6',r='#949ba2',s=2),   # Domus bibliotheca
 'w31106820':dict(w='#ddd3b8',r='#7f8a84',s=2),   # Historisk museum
 'w31106819':dict(w='#a4644a',r='#73777a',s=2),   # Nasjonalgalleriet
 'r13920125':dict(w='#6d6f6c',r='#8c8f8e',s=2),   # Nasjonalmuseet, slate
 'w33204291':dict(w='#8d5f4d',r='#525c59',s=5),   # Oslo domkirke
 'w810259696':dict(w='#cfd1cf',r='#d6d5d0',s=3),  # Operaen, white marble
 'r13931023':dict(w='#a3947f',r='#7a4c3e',s=5),   # Akershus slott
 'w29132807':dict(w='#d2b178',r='#5d6560',s=2),
 'w545260792':dict(w='#a9adae',r='#8c8f8e',s=3),  # Munchmuseet
 'w621094378':dict(w='#cfd5d6',r='#a9adae',s=3),  # Deichman
 'w141942217':dict(w='#e4e4e0',r='#cfd0cc',s=3),  # DNB the Carve
 'w669390494':dict(w='#cfc5ae',r='#6e6e6c',s=2),  # Havnelageret
 'w4394538': dict(w='#ddcfa8',r='#6b6f72',s=2),   # Oslo Bors
 'w131419741':dict(w='#dcc08a',r='#5b6663',s=4),  # Ostbanehallen
 'w352083938':dict(w='#dcc08a',r='#5b6663',s=2),
 'r9311179': dict(w='#a29a8c',r='#4f665d',s=2),   # Norges Bank
 'w65071968':dict(w='#c6bda6',r='#4f665d',s=2),   # Hoyesterett
 'w10568134':dict(w='#8c5b49',r='#5a5b5c',s=4),   # Oslo Spektrum
 'w1509499373':dict(w='#8ea3ab',r='#6e6e6c',s=3), # Plaza
 'w669529743':dict(w='#ddd8ca',r='#6b6f72',s=6),  # Glasmagasinet
 'w112509674':dict(w='#e0dacb',r='#6b6f72',s=6),  # Steen & Strom
 'r9312419': dict(w='#b7a78c',r='#5b6663',s=2),   # Posthallen
 'w32448520':dict(w='#e0cfc6',r='#8f9085',s=3),   # Tinghuset
 'w112087237':dict(w='#9b5843',r='#5b6663',s=6),  # Basarene
 'w1040907120':dict(w='#9b5843',r='#5b6663',s=6), # Brannvakten
 'r7076467': dict(w='#e2d9b4',r='#7a4c3e',s=6),   # Stortorvets Gjaestgiveri
 'w33610065':dict(w='#d9bd74',r='#7a4c3e',s=2),   # Militaerhospitalet
 'w111833905':dict(w='#d8a35e',r='#7a4c3e',s=2),  # Gamle raadhus
 'w669390518':dict(w='#e6dfc9',r='#6b6f72',s=2),  # Gamle Logen
 'w112195502':dict(w='#b5654a',r='#6b6f72',s=2),  # Tollboden
 'w112112000':dict(),
 'r14166523':dict(w='#b9b6ae',r='#7d8183',s=2),   # Konserthuset
 'w92648077':dict(w='#9b5843',r='#7d8183',s=6),   # Aker Brygge
 'w1031362639':dict(w='#9b5843',r='#5b6663',s=5),
}
# pieces of a landmark that differ from the rest: (outline, x, y, reach, look)
PART=[('r12267199',-1232,838,28,dict(r='#50736a')),('r12267199',-1290,768,28,dict(r='#8b8c66')), # copper and green wings of Slottet
      ('w29132806',-562,338,16,dict(r='#7d8c82'))]
PLASTER=['#e6e1d3','#e0d7c0','#d9cba8','#e2d3ac','#d3b98c','#dcd4c2','#e1c98f','#c9bca4','#d5a68c','#c98f74','#99604e','#87523f','#c3bfb2','#b9c0bd','#cdb79a','#b8a27e','#dfd9cc','#a9805e']
SLATE=['#4c4f52','#575a5d','#626568','#53514f','#6b6f72','#5f6468','#474a4d']
METAL=['#7d8183','#8d959b','#8f9395','#74797c','#999d9e']
TILE=['#7a4c3e','#704539','#84553f','#744637']
COPPER=['#56655e','#5b6a63','#505e57']
FLAT=['#6e6e6c','#7c7b78','#8c8f8e','#5c5d5e','#85837c','#94938e','#747068','#66686a','#9d9c97','#7f8077']
