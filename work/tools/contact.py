import sys,glob,os
from PIL import Image,ImageDraw
pat,out,cell,ncol=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
fs=sorted(glob.glob('extract/all/'+pat));nrow=ncol
per=ncol*nrow
for p in range(0,len(fs),per):
    S=Image.new('RGB',(ncol*cell,nrow*(cell+12)),(60,60,110));d=ImageDraw.Draw(S)
    for k,f in enumerate(fs[p:p+per]):
        im=Image.open(f);im.thumbnail((cell,cell));x=(k%ncol)*cell;y=(k//ncol)*(cell+12)
        S.paste(im,(x,y+12));d.text((x+2,y),os.path.basename(f)[:-4]+' %dx%d'%Image.open(f).size,fill=(255,255,0))
    S.save('%s%d.png'%(out,p//per))
print((len(fs)+per-1)//per)
