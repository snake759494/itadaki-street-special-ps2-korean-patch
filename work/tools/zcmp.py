import sys,os;sys.path.insert(0,os.path.dirname(__file__));import img,numpy as np
from PIL import Image
import importlib.util
sp=importlib.util.spec_from_file_location('s','trans/images.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
# usage: zcmp.py out.png "key|x0,y0,x1,y1|z" ...
rows=[]
for a in sys.argv[2:]:
    k,r,z=a.split('|');k=eval(k);r=eval(r);z=int(z)
    d=img.load(*k);t,c,idx=img.decode(d);o=idx.copy()
    for b,tx,op in m.SPEC.get(k,[]): img.put_text(idx,c,b,tx,**op)
    def im(ix):
        q=Image.fromarray(img.rgba(c,ix),'RGBA');bb=Image.new('RGBA',q.size,(60,60,140,255));bb.alpha_composite(q);x=bb.crop(r);return x.resize((x.size[0]*z,x.size[1]*z),Image.NEAREST)
    A,B=im(o),im(idx);R=Image.new('RGB',(A.size[0]*2+6,A.size[1]),(255,0,0));R.paste(A,(0,0));R.paste(B,(A.size[0]+6,0));rows.append(R)
W=max(r.size[0] for r in rows);H=sum(r.size[1]+6 for r in rows);S=Image.new('RGB',(W,H));y=0
for r in rows: S.paste(r,(0,y));y+=r.size[1]+6
S.save(sys.argv[1])
