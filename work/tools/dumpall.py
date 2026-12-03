"""모든 AFS/TM2 안의 TIM2 그림을 extract/all/ 에 PNG로 저장 (원본 ISO 기준)"""
import sys,os,struct
sys.path.insert(0,os.path.dirname(__file__))
import iso,afs,tm2,img
import numpy as np
from PIL import Image
os.makedirs('extract/all',exist_ok=True)
R=iso.records()
def rd(name):
    lba,sz=R[name]
    with open(iso.ISO,'rb') as f: f.seek(lba*2048);return f.read(sz)
def dump_blob(tag,d):
    n=0;i=0
    while True:
        i=d.find(b'TIM2',i)
        if i<0: break
        try:
            t=tm2.parse(d,i)
            if t['itype'] in (4,5) and 0<t['w']<=1024 and 0<t['h']<=1024:
                sub=d[i:i+16+t['tot']]
                tt,c,idx=img.decode(sub)
                Image.fromarray(img.rgba(c,idx),'RGBA').save('extract/all/%s_%x.png'%(tag,i));n+=1
        except Exception as e: pass
        i+=4
    return n
tot=0
for name in [k for k in R if k.endswith('.AFS') and not k.startswith(('BGM','SE/','MOV/'))]+[k for k in R if k.endswith('.TM2')]:
    d=rd(name);tag=name.replace('/','_').replace('.','_')
    if name.endswith('.AFS') and d[:3]==b'AFS':
        e,names,_=afs.parse(d)
        for k,(o,s) in enumerate(e):
            tot+=dump_blob('%s_%03d'%(tag,k),d[o:o+s])
    else: tot+=dump_blob(tag,d)
print(tot)
