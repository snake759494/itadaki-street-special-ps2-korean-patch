"""shots/<pat> -> shots/S<n>.png 3x3 시트"""
import sys,glob
from PIL import Image
fs=sorted(glob.glob('shots/'+sys.argv[1]));n=0
for p in range(0,len(fs),9):
    S=Image.new('RGB',(3*411,3*309))
    for k,f in enumerate(fs[p:p+9]): S.paste(Image.open(f),((k%3)*411,(k//3)*309))
    S.save('shots/S%d.png'%n);n+=1
print(n)
