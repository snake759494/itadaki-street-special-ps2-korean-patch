import sys,glob
from PIL import Image
tag=sys.argv[1];fs=sorted(glob.glob(f'shots/{tag}_*.png'))
for p in range(0,len(fs),16):
    S=Image.new('RGB',(4*411,4*309))
    for k,f in enumerate(fs[p:p+16]): S.paste(Image.open(f),((k%4)*411,(k//4)*309))
    S.save(f'shots/sh_{tag}{p//16}.png')
print((len(fs)+15)//16)
