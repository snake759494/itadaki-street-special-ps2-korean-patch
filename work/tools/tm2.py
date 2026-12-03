import struct
from PIL import Image
def parse(d,off=0):
    """single-picture TIM2 -> dict"""
    assert d[off:off+4]==b'TIM2'
    p=off+16
    tot,clut,img,hdr,ccols,fmt,mip,ctype,itype,w,h=struct.unpack_from('<IIIHHBBBBHH',d,p)
    return dict(p=p,tot=tot,clut=clut,img=img,hdr=hdr,ccols=ccols,ctype=ctype,itype=itype,w=w,h=h,
                imgoff=p+hdr,clutoff=p+hdr+img)
def pal(d,t):
    c=d[t['clutoff']:t['clutoff']+t['clut']];n=t['ccols']
    cols=[tuple(c[4*i:4*i+4]) for i in range(n)] if t['ctype']&0x3f==3 else None
    if n==256 and not (t['ctype']&0x80):
        # CSM1 swizzle
        o=[]
        for i in range(256):
            j=(i&0xE7)|((i&8)<<1)|((i&16)>>1);o.append(cols[j])
        cols=o
    return cols
def to_img(d,off=0):
    t=parse(d,off);w,h=t['w'],t['h'];px=d[t['imgoff']:t['imgoff']+t['img']]
    if t['itype']==4:
        idx=[];[idx.extend((b&15,b>>4)) for b in px]
    elif t['itype']==5: idx=list(px)
    else: raise Exception('type %d'%t['itype'])
    cols=pal(d,t)
    im=Image.new('RGBA',(w,h));im.putdata([(r,g,b,min(255,a*2)) for r,g,b,a in (cols[i] for i in idx[:w*h])])
    return im,t,idx
