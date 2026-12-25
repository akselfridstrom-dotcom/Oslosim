import sys
from PIL import Image
n=sys.argv[1].split(',');W,H,C=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
o=Image.new('RGB',(W*C,H*((len(n)+C-1)//C)))
for i,k in enumerate(n):o.paste(Image.open(f'/tmp/s_{k}.png').convert('RGB').resize((W,H)),(i%C*W,i//C*H))
o.save('/tmp/pp.jpg',quality=88)
