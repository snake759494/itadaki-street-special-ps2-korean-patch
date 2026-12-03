import sys,os
sys.path.insert(0,os.path.dirname(__file__));import emu
from PIL import Image
steps=sys.argv[1:];ims=[]
for s in steps:
    emu.keys(s.replace(',',' '));emu.shot('shots/_g.png');ims.append(Image.open('shots/_g.png').crop((120,20,942,638)).resize((411,309)))
c=2 if len(ims)<=4 else 3
S=Image.new('RGB',(c*411,((len(ims)+c-1)//c)*309))
for k,i in enumerate(ims): S.paste(i,((k%c)*411,(k//c)*309))
S.save('shots/grid.png')
