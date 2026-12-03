"""자동 진행: python tools/auto.py N tag -> shots/tag_###.png, 중복 화면 제거"""
import sys,os,time
sys.path.insert(0,os.path.dirname(__file__));import emu,numpy as np
from PIL import Image
n=int(sys.argv[1]);tag=sys.argv[2];prev=None;k=0
seq=(sys.argv[3] if len(sys.argv)>3 else 'o x x left left left left left left left o o o o o').split()
for i in range(n):
    emu.keys(seq[i%len(seq)]+' w1.2')
    im=emu.shot('shots/_a.png').crop((120,20,942,638)).resize((411,309))
    a=np.asarray(im).astype(int)
    if prev is None or np.abs(a-prev).mean()>6:
        im.save(f'shots/{tag}_{k:03d}.png');k+=1;prev=a
print(k)
