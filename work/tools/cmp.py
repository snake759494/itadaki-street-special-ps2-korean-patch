"""SPEC 각 박스: 원본|결과 확대 비교 시트 + 원본 잉크/결과 잉크 경계 출력"""
import sys,os,importlib.util
sys.path.insert(0,os.path.dirname(__file__))
import img,numpy as np
from PIL import Image,ImageDraw
spec=importlib.util.spec_from_file_location('s','trans/images.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
os.makedirs('extract/cmp',exist_ok=True)
rows=[];only=[eval(a) for a in sys.argv[1:]]
for key,items in m.SPEC.items():
    if only and key not in only: continue
    d=img.load(*key);t,c,idx=img.decode(d);o=idx.copy()
    for box,txt,op in items: img.put_text(idx,c,box,txt,**op)
    for box,txt,op in items:
        x0,y0,x1,y1=box;p=6;r=(max(0,x0-p),max(0,y0-p),min(idx.shape[1],x1+p),min(idx.shape[0],y1+p))
        def im(ix):
            a=Image.fromarray(img.rgba(c,ix),'RGBA');b=Image.new('RGBA',a.size,(40,40,90,255));b.alpha_composite(a);return b.crop(r)
        z=3 if (r[2]-r[0])<200 else 2
        A=im(o);B=im(idx);w,h=A.size
        row=Image.new('RGB',(w*2*z+8,h*z),(255,0,0));row.paste(A.resize((w*z,h*z),Image.NEAREST),(0,0));row.paste(B.resize((w*z,h*z),Image.NEAREST),(w*z+8,0))
        rows.append((str(key)+' '+txt,row))
W=max(r.size[0] for _,r in rows);pg=0;y=0;S=None
def flush():
    global S,pg
    if S: S.save('extract/cmp/p%02d.png'%pg);pg+=1
for lab,r in rows:
    if S is None or y+r.size[1]+14>1600:
        flush();S=Image.new('RGB',(W,1600),(20,20,20));y=0
    ImageDraw.Draw(S).text((2,y),lab,fill=(255,255,0));S.paste(r,(0,y+12));y+=r.size[1]+16
flush();print(pg)
