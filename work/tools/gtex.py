"""GAME.AFS 보드 텍스처(TIM3 = TIM2 구조, 매직만 다름) 속 한자 교체.
칸 텍스처 panel_bin/panel2_bin 의 「休」(휴업 칸)·「株」(주식 칸), status_bin 의 「休」(휴업 가게 아이콘).
방법: 원래 글자 본체(채도 높은 픽셀)+테두리/그림자를 측정 -> 주변 바탕으로 메워 지움 ->
      본체 높이·중심을 원본에 맞춰 같은 세로 그라데이션·어두운 테두리·그림자로 한글을 그림.
python tools/gtex.py  -> extract/prev/G_*.png 미리보기"""
import sys,os,re
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image
import img,afs
from scipy import ndimage

def _find():
    d=open('extract/GAME.AFS','rb').read();e,names,_=afs.parse(d)
    def tex(name,w,h):
        o,s=e[names.index(name)];r=[]
        for m in re.finditer(b'TIM3',d[o:o+s]):
            p=o+m.start()
            if (int.from_bytes(d[p+0x24:p+0x26],'little'),int.from_bytes(d[p+0x26:p+0x28],'little'))==(w,h): r.append(p)
        return r
    return d,tex
# (상자, 한글, 본체 판별)  상자는 글자 본체+테두리+그림자를 감싸는 원본 측정 영역
PANEL=[((212,3,254,27),'휴','warm'),((338,68,382,95),'주식','green')]
STATUS=[((87,69,121,103),'휴','warm')]

def body_mask(c,kind):
    r,g,b=c[...,0].astype(int),c[...,1].astype(int),c[...,2].astype(int)
    if kind=='warm': return (r-b>45)&(r>120)&(c[...,3]>60)
    return (g-b>25)&(g>110)&(c[...,3]>60)|((r>150)&(g>150)&(b<150)&(c[...,3]>60))

def process(d,specs):
    t,cols,idx=img.decode(d)
    for box,text,kind in specs:
        x0,y0,x1,y1=box
        C=img.rgba(cols,idx).astype(np.float32)
        sub=C[y0:y1,x0:x1]
        body=body_mask(sub,kind)
        lab,n=ndimage.label(body);sz=ndimage.sum(body,lab,range(1,n+1))
        body=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>=6])
        ys,xs=np.where(body);fb=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
        # 그라데이션: 본체 행별 평균색
        rows=[sub[y][body[y]][:,:3].mean(0) if body[y].any() else None for y in range(sub.shape[0])]
        # 테두리+그림자 영역
        ring=ndimage.binary_dilation(body,iterations=1)
        big=ndimage.binary_dilation(body,iterations=3)
        dark=(sub[...,:3].mean(-1)<110)
        kill=body|(big&dark&~(sub[...,2]>sub[...,0]+60))
        outc=sub[(ring&~body)&dark][:,:3].mean(0) if ((ring&~body)&dark).any() else np.array([40,30,30.])
        # 지우기: 주변 픽셀 확산으로 메움(알파 포함)
        F=sub.copy()
        for y in range(F.shape[0]):
            kn=np.where(~kill[y])[0]
            if len(kn)==0: continue
            for x in np.where(kill[y])[0]:
                l=kn[kn<x];r=kn[kn>x]
                if len(l) and len(r):
                    L,R=l[-1],r[0];w=(x-L)/(R-L);F[y,x]=sub[y,L]*(1-w)+sub[y,R]*w
                else: F[y,x]=sub[y,(l[-1] if len(l) else r[0])]
        # 한글: 본체 높이 = 원본 본체 높이, 테두리 1px, 그림자 (1,1)
        fh=fb[3]-fb[1];cx=(fb[0]+fb[2])/2;maxw=int(min(x1-x0-2,(fb[2]-fb[0])*(1.25 if len(text)>1 else 1.1)))
        co,cf=img.fill_layer(text,'heavy',1,fh,maxw)
        tw=(fb[2]-fb[0]+2) if len(text)==1 else min(x1-x0-2,int((fb[2]-fb[0])*1.15)+2)
        co=np.asarray(Image.fromarray((co*255).astype(np.uint8)).resize((tw,co.shape[0]),Image.LANCZOS),np.float32)/255
        cf=np.asarray(Image.fromarray((cf*255).astype(np.uint8)).resize((tw,cf.shape[0]),Image.LANCZOS),np.float32)/255
        cf=ndimage.grey_dilation(cf,size=(1,2));co=ndimage.grey_dilation(co,size=(1,2))
        th,tw=co.shape;ox=int(round(cx-tw/2));oy=fb[1]-1
        def blend(L,col_of_row,dx,dy):
            for yy in range(th):
                Y=oy+yy+dy
                if not 0<=Y<F.shape[0]: continue
                for xx in range(tw):
                    X=ox+xx+dx
                    if not 0<=X<F.shape[1]: continue
                    a=L[yy,xx]
                    if a<=0.02: continue
                    col=col_of_row(yy,xx)
                    F[Y,X,:3]=F[Y,X,:3]*(1-a)+col*a;F[Y,X,3]=max(F[Y,X,3],255*a)
        blend(co,lambda yy,xx:outc*0.8,1,1)   # 그림자
        def fc(yy,xx):
            ry=min(max(fb[1]+yy-1,fb[1]),fb[3]-1)
            while rows[ry] is None: ry-=1
            f=cf[yy,xx];return outc*(1-f)+rows[ry]*f
        blend(co,fc,0,0)
        m=np.ones(F.shape[:2],bool)
        idx[y0:y1,x0:x1][m]=img.nearest(cols,F[m])
    return img.encode(d,idx)

def build(preview=False):
    G,tex=_find();out={}
    for name,w,h,specs in (('panel_bin.job',512,512,PANEL),('panel2_bin.job',512,512,PANEL),('status_bin.job',128,128,STATUS)):
        for p in tex(name,w,h):
            t=__import__('tm2').parse(G,p) if False else None
            raw=bytearray(G[p:p+0x60000]);raw[:4]=b'TIM2'
            tt=__import__('tm2').parse(bytes(raw));n=16+tt['tot']
            d=bytes(raw[:n]);nd=bytearray(process(d,specs));nd[:4]=b'TIM3'
            out[('G',p)]=bytes(nd)
            if preview:
                os.makedirs('extract/prev',exist_ok=True)
                for tag,dd in (('o',d),('n',bytes(nd[:4].replace(b'TIM3',b'TIM2'))+bytes(nd[4:]))):
                    t_,c_,i_=img.decode(dd);im=Image.fromarray(img.rgba(c_,i_),'RGBA')
                    bg=Image.new('RGBA',im.size,(30,30,60,255));bg.alpha_composite(im);bg.save('extract/prev/G_%x_%s.png'%(p,tag))
    # 카지노 슬롯 배당표(slottex.qqq TIM3) 속 작은 「株」 카드 아이콘 -> 한글화한 릴 카드(주식)를 같은 회전·크기로
    import imgbuild,afs as _a
    k=('C',('slottex.qqq',0x1500));t1,c1,i1=img.decode(imgbuild.build(only=[k])[k])
    card=Image.fromarray(img.rgba(c1,i1),'RGBA').crop((8,5,56,56)).rotate(90,expand=True)
    a=open('extract/CASINO.AFS','rb').read();e,nm,_=_a.parse(a);o,_s=e[nm.index('slottex.qqq')];off=0x16b90
    raw=bytearray(a[o+off:o+off+0x60000]);raw[:4]=b'TIM2';tt=__import__('tm2').parse(bytes(raw));d=bytes(raw[:16+tt['tot']])
    t,cols,idx=img.decode(d)
    for x0,y0,w,h in ((449,185,23,22),(449,205,23,22),(449,225,23,22),(448,157,14,13)):
        C=img.rgba(cols,idx[y0:y0+h,x0:x0+w]).astype(np.float32)
        T=np.asarray(card.resize((w,h),Image.LANCZOS),np.float32);al=T[...,3:4]/255
        C[...,:3]=C[...,:3]*(1-al)+T[...,:3]*al;C[...,3]=np.maximum(C[...,3],T[...,3])
        idx[y0:y0+h,x0:x0+w]=img.nearest(cols,C.reshape(-1,4)).reshape(h,w)
    nd=bytearray(img.encode(d,idx));nd[:4]=b'TIM3';out[('C3',('slottex.qqq',off))]=bytes(nd)
    if preview:
        im=Image.fromarray(img.rgba(cols,idx),'RGBA').crop((384,128,512,256));im.resize((384,384),0).save('extract/prev/slotpay.png')
    return out
if __name__=='__main__':
    print(list(build(True)))
