"""TM2(8bpp) 이미지 속 글자 교체 도구"""
import sys,os,struct
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import tm2,iso,afs
def menu_entries():
    R=iso.records();lba,_=R['MENU.AFS']
    with open(iso.ISO,'rb') as f:
        f.seek(lba*2048);h=f.read(0x2000)
    n=struct.unpack_from('<I',h,4)[0]
    return lba,[struct.unpack_from('<II',h,8+8*i) for i in range(n)]
def load(src,i):
    if src=='M':
        lba,E=menu_entries();o,s=E[i]
        with open(iso.ISO,'rb') as f: f.seek(lba*2048+o);return f.read(s)
    if src=='C':
        nm,off=i
        a=open('extract/CASINO.AFS','rb').read();e,names,_=afs.parse(a);k=names.index(nm);o,s=e[k]
        t=tm2.parse(a,o+off);return a[o+off:o+off+16+t['tot']]
    if src=='X':
        a=open('extract/XOE.AFS','rb').read();e,_,_=afs.parse(a);o,s=e[i];return a[o:o+s]
    a=open('extract/ITASUTO.AFS','rb').read();e,_,_=afs.parse(a);o,s=e[i];return a[o:o+s]
def decode(d):
    t=tm2.parse(d);cols=np.array(tm2.pal(d,t),np.int32)
    raw=np.frombuffer(d[t['imgoff']:t['imgoff']+t['img']],np.uint8)
    if t['itype']==4:
        raw=np.stack([raw&15,raw>>4],1).reshape(-1)
    idx=raw.reshape(t['h'],t['w']).copy()
    return t,cols,idx
def rgba(cols,idx):
    c=cols[idx].copy();c[...,3]=np.minimum(255,c[...,3]*2);return c.astype(np.uint8)
def boxes(idx,cols,x0,y0,x1,y1,gap=10,ath=8):
    a=cols[idx[y0:y1,x0:x1]][...,3]>ath
    rows=a.any(1);out=[];y=0
    while y<len(rows):
        if rows[y]:
            s=y
            while y<len(rows) and rows[y]: y+=1
            seg=a[s:y];cs=seg.any(0);x=0
            while x<len(cs):
                if cs[x]:
                    sx=x;last=x
                    while x<len(cs) and (cs[x] or x-last<gap):
                        if cs[x]: last=x
                        x+=1
                    out.append((x0+sx,y0+s,x0+last+1,y0+y))
                else: x+=1
        else: y+=1
    return out

FONTS={'heavy':'NanumSquareNeo-eHv.ttf','xb':'NanumSquareNeo-dEb.ttf','bold':'NanumSquareNeo-cBd.ttf','gal':'Galmuri11.ttf','rg':'NanumSquareNeo-bRg.ttf'}
def nearest(cols,px):
    """px: (N,4) RGBA -> 팔레트 인덱스 (알파는 0~128 스케일 팔레트 기준)"""
    p=cols.astype(np.float32).copy();p[:,3]=np.minimum(255,p[:,3]*2)
    q=px.astype(np.float32)
    d=((q[:,None,:3]-p[None,:,:3])**2).sum(2)*(q[:,None,3]/255)*(p[None,:,3]/255)+((q[:,None,3]-p[None,:,3])**2)*2
    return d.argmin(1).astype(np.uint8)
def erase(idx,cols,b,mode='auto'):
    if mode=='none': return
    if mode=='white':
        x0,y0,x1,y1=b
        # 밝은 글자 픽셀만 같은 행의 가장 가까운 어두운 픽셀로 채움 (배경 그라데이션 보존)
        sub=idx[y0:y1,x0:x1];lum=cols[sub][...,:3].astype(int).mean(-1)
        for y in range(y1-y0):
            good=np.where(lum[y]<=110)[0]
            if len(good)==0: continue
            for x in np.where(lum[y]>110)[0]: sub[y,x]=sub[y,good[np.argmin(np.abs(good-x))]]
        return
    if mode=='black':
        idx[b[1]:b[3],b[0]:b[2]]=nearest(cols,np.array([[0,0,0,255]]))[0];return
    x0,y0,x1,y1=b
    A=cols[idx][...,3]
    border=np.concatenate([A[max(0,y0-1),x0:x1],A[min(idx.shape[0]-1,y1),x0:x1],A[y0:y1,max(0,x0-1)],A[y0:y1,min(idx.shape[1]-1,x1)]])
    if mode=='clear' or (mode=='auto' and ((border<4).mean()>0.6 or (A[y0:y1,x0:x1]<4).mean()>0.35)):
        tr=np.where(cols[:,3]==0)[0];tr=tr[0] if len(tr) else int(np.argmin(cols[:,3]))
        idx[y0:y1,x0:x1]=tr;return
    if mode=='smart':
        # 무채색(글자·테두리) 픽셀만 같은 행의 가장 가까운 유채색/투명 픽셀로 채움
        sub=idx[y0:y1,x0:x1];c=cols[sub].astype(np.float32)
        mx=c[...,:3].max(-1);mn=c[...,:3].min(-1)
        txt=(c[...,3]>8)&((mx-mn)<40)
        for y in range(y1-y0):
            row=sub[y];tm=txt[y]
            good=np.where(~tm)[0]
            if len(good)==0: continue
            for x in np.where(tm)[0]:
                j=good[np.argmin(np.abs(good-x))];row[x]=row[j]
        return
    if mode=='hdr':
        # 헤더 판: 텍스트 왼쪽 끝 열(주사위 바로 오른쪽)의 색을 행마다 복사.
        # 박스 위아래로 삐져나온 글자 테두리(진한 갈색)·흰 글자 조각만 같은 행 배경색으로 덮는다(영문 부제는 보존)
        H_=idx.shape[0]
        for y in list(range(max(0,y0-3),y0))+list(range(y1,min(H_,y1+5))):
            row=cols[idx[y,x0:x1]].astype(int);lum=row[:,:3].mean(-1);sat=row[:,:3].max(-1)-row[:,:3].min(-1)
            bad=((sat<45)&(lum<115))|((lum>165)&(sat<80))|((row[:,2]>=25)&(lum<100)&(row[:,0]<160))
            idx[y,x0:x1][bad]=idx[y,x0]
        mode=('col',x0)
    if isinstance(mode,tuple) and mode[0]=='col':
        sx=mode[1]
        for y in range(y0,y1):
            idx[y,x0:x1]=idx[y,sx]
        return
    if mode=='h':
        L=cols[idx[y0:y1,max(0,x0-1)]].astype(np.float32);Rr=cols[idx[y0:y1,min(idx.shape[1]-1,x1)]].astype(np.float32)
        w=x1-x0
        for k in range(w):
            t=(k+0.5)/w;colm=L*(1-t)+Rr*t;colm[:,3]=np.minimum(255,colm[:,3]*2)
            idx[y0:y1,x0+k]=nearest(cols,colm)
        return
    # 위·아래 경계 행 사이를 세로 보간
    top=cols[idx[max(0,y0-1),x0:x1]].astype(np.float32);bot=cols[idx[min(idx.shape[0]-1,y1),x0:x1]].astype(np.float32)
    h=y1-y0
    for k in range(h):
        t=(k+0.5)/h;row=top*(1-t)+bot*t;row[:,3]=np.minimum(255,row[:,3]*2)
        idx[y0+k,x0:x1]=nearest(cols,row)
def text_layer(text,w,h,font='heavy',size=None,stroke=2,align='left',squeeze=True):
    ss=4;size=size or int(h*0.78)
    f=ImageFont.truetype(FONTS[font],size*ss)
    tmp=Image.new('L',(10,10));d=ImageDraw.Draw(tmp)
    bb=d.textbbox((0,0),text,font=f,stroke_width=stroke*ss)
    tw,th=bb[2]-bb[0],bb[3]-bb[1]
    big=Image.new('L',(tw+8,th+8),0);fill=Image.new('L',(tw+8,th+8),0)
    ImageDraw.Draw(big).text((4-bb[0],4-bb[1]),text,font=f,fill=255,stroke_width=stroke*ss,stroke_fill=255)
    ImageDraw.Draw(fill).text((4-bb[0],4-bb[1]),text,font=f,fill=255)
    W=(tw+8)/ss;H=(th+8)/ss
    sx=min(1.0,(w)/W) if squeeze else 1.0;sy=min(1.0,h/H)
    nw,nh=max(1,int(W*min(sx,1)*(1 if sx<1 else sy))),max(1,int(H*sy))
    if sx>=1: nw=max(1,int(W*sy))
    o=big.resize((nw,nh),Image.LANCZOS);fl=fill.resize((nw,nh),Image.LANCZOS)
    canvas_o=np.zeros((h,w),np.float32);canvas_f=np.zeros((h,w),np.float32)
    ox={'left':0,'center':(w-nw)//2,'right':w-nw}[align];ox=max(0,ox);oy=max(0,(h-nh)//2)
    canvas_o[oy:oy+nh,ox:ox+nw]=np.asarray(o,np.float32)[:h-oy,:w-ox]/255
    canvas_f[oy:oy+nh,ox:ox+nw]=np.asarray(fl,np.float32)[:h-oy,:w-ox]/255
    return canvas_o,canvas_f
def sample_style(idx,cols,b):
    x0,y0,x1,y1=b;c=cols[idx[y0:y1,x0:x1]].astype(np.float32)
    a=c[...,3]>100;lum=c[...,:3].mean(-1)
    if a.sum()==0: return np.array([255,255,255]),np.array([0,0,0]),None
    th=np.percentile(lum[a],60);fm=a&(lum>=th)
    fill=c[fm][:,:3].mean(0);om=a&(lum<=np.percentile(lum[a],20));outl=c[om][:,:3].mean(0)
    rows=[]
    for y in range(y1-y0):
        m=fm[y]
        rows.append(c[y][m][:,:3].mean(0) if m.any() else None)
    return fill,outl,rows
def _main_run(v,gap):
    """1차원 잉크 투영 v에서 가장 큰 덩어리(간격 gap 이하 허용)의 [시작,끝)"""
    idx=np.where(v)[0]
    if len(idx)==0: return None
    runs=[[idx[0],idx[0]+1]]
    for i in idx[1:]:
        if i-runs[-1][1]<=gap: runs[-1][1]=i+1
        else: runs.append([i,i+1])
    return max(runs,key=lambda r:(v[r[0]:r[1]].sum() if v.dtype!=bool else (r[1]-r[0])))
def ink_box(orig,new,cols,b):
    """원본 글자 실제 잉크 영역: 지우기 전후로 바뀐 픽셀(지우지 않는 모드면 불투명 픽셀)의 경계.
    박스 가장자리에 걸친 이웃 줄 조각은 빈 줄로 떨어져 있으면 제외."""
    x0,y0,x1,y1=b
    a=cols[orig[y0:y1,x0:x1]].astype(np.int32);bq=cols[new[y0:y1,x0:x1]].astype(np.int32)
    vis=(a[...,3]>4)|(bq[...,3]>4)
    m=vis&((np.abs(a-bq)[...,:3].sum(-1)>24)|(np.abs(a[...,3]-bq[...,3])>8))
    if m.sum()<4: m=a[...,3]>8
    if m.sum()<4: return b
    ry=_main_run(m.sum(1),1)
    m2=m[ry[0]:ry[1]]
    rx=_main_run(m2.sum(0),max(3,(ry[1]-ry[0])//2))
    return (x0+int(rx[0]),y0+int(ry[0]),x0+int(rx[1]),y0+int(ry[1]))
def tight_layer(text,font,stroke,th,maxw):
    """스트로크 포함 잉크가 정확히 높이 th가 되도록 렌더 (가로는 maxw를 넘으면 압축)"""
    ss=4;f0=ImageFont.truetype(FONTS[font],100*ss)
    d=ImageDraw.Draw(Image.new('L',(8,8)))
    bb=d.textbbox((0,0),text,font=f0,stroke_width=stroke*ss)
    # 크기 결정: 스트로크는 최종 픽셀 기준이므로 반복 보정
    size=100
    for _ in range(4):
        f=ImageFont.truetype(FONTS[font],size*ss);bb=d.textbbox((0,0),text,font=f,stroke_width=stroke*ss)
        h=(bb[3]-bb[1])/ss;size=max(4,size*th/h)
    f=ImageFont.truetype(FONTS[font],int(round(size*ss)));bb=d.textbbox((0,0),text,font=f,stroke_width=stroke*ss)
    W,H=bb[2]-bb[0],bb[3]-bb[1]
    big=Image.new('L',(W,H),0);fill=Image.new('L',(W,H),0)
    ImageDraw.Draw(big).text((-bb[0],-bb[1]),text,font=f,fill=255,stroke_width=stroke*ss,stroke_fill=255)
    ImageDraw.Draw(fill).text((-bb[0],-bb[1]),text,font=f,fill=255)
    nh=th;nw=max(1,int(round(W/ss*nh/(H/ss))))
    if nw>maxw: nw=maxw
    return (np.asarray(big.resize((nw,nh),Image.LANCZOS),np.float32)/255,np.asarray(fill.resize((nw,nh),Image.LANCZOS),np.float32)/255)
def fill_layer(text,font,stroke,fh,maxw):
    """글자 본체(스트로크 제외) 높이가 fh가 되도록 렌더, 스트로크는 바깥으로 stroke px"""
    ss=4;d=ImageDraw.Draw(Image.new('L',(8,8)))
    f=ImageFont.truetype(FONTS[font],100*ss);bb=d.textbbox((0,0),text,font=f)
    sc=fh/((bb[3]-bb[1])/ss);size=100*sc
    f=ImageFont.truetype(FONTS[font],int(round(size*ss)));st=stroke*ss
    bb=d.textbbox((0,0),text,font=f,stroke_width=st)
    W,H=bb[2]-bb[0],bb[3]-bb[1]
    big=Image.new('L',(W,H),0);fill=Image.new('L',(W,H),0)
    ImageDraw.Draw(big).text((-bb[0],-bb[1]),text,font=f,fill=255,stroke_width=st,stroke_fill=255)
    ImageDraw.Draw(fill).text((-bb[0],-bb[1]),text,font=f,fill=255)
    nh=int(round(H/ss));nw=int(round(W/ss))
    if nw>maxw: nw=maxw
    return (np.asarray(big.resize((nw,nh),Image.LANCZOS),np.float32)/255,np.asarray(fill.resize((nw,nh),Image.LANCZOS),np.float32)/255)
def pixel_layer(text,font,size):
    f=ImageFont.truetype(FONTS[font],size);d=ImageDraw.Draw(Image.new('L',(8,8)))
    bb=d.textbbox((0,0),text,font=f);im=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1]),0)
    ImageDraw.Draw(im).fontmode='1';ImageDraw.Draw(im).text((-bb[0],-bb[1]),text,font=f,fill=255)
    a=(np.asarray(im)>127).astype(np.float32);return a,a
def put_text(idx,cols,b,text,style_box=None,font='heavy',align='left',fill=None,outline=None,size=None,stroke=2,erase_mode='auto',grad=True,fit=True,inkbox=None,pixel=None,ink_th=None,shadow=None,fillfit=False,wpad=None):
    sb=style_box or b
    f0,o0,rows=sample_style(idx,cols,sb)
    if fill is not None: grad=False
    fill=np.array(fill if fill is not None else f0,np.float32);outline=np.array(outline if outline is not None else o0,np.float32)
    orig=idx.copy()
    if fillfit:
        x0,y0,x1,y1=b;Y0=max(0,y0-4);C=cols[idx[Y0:y1+6,x0:x1]].astype(int)
        lum=C[...,:3].mean(-1);sat=C[...,:3].max(-1)-C[...,:3].min(-1);w=(lum>170)&(sat<70)
        ys=np.where(w.sum(1)>1)[0];xs=np.where(w.sum(0)>0)[0]
        fb=(x0+int(xs[0]),Y0+int(ys[0]),x0+int(xs[-1])+1,Y0+int(ys[-1])+1)
    erase(idx,cols,b,erase_mode)
    x0,y0,x1,y1=b
    if ink_th is not None and inkbox is None:
        A=cols[orig][...,3];bx=b
        msk=np.zeros(orig.shape,bool);msk[b[1]:b[3],b[0]:b[2]]=A[b[1]:b[3],b[0]:b[2]]>ink_th
        inkbox=ink_box(np.where(msk,1,0).astype(np.uint8),np.zeros_like(orig,np.uint8),np.array([[0,0,0,0],[255,255,255,128]]),b)
    if pixel:
        co,cf=pixel_layer(text,font,pixel);ik=inkbox or ink_box(orig,idx,cols,b)
        th,tw=co.shape;oy=ik[1]+((ik[3]-ik[1])-th)//2
        ox={'left':ik[0],'center':(ik[0]+ik[2]-tw)//2,'right':ik[2]-tw}[align]
    elif fillfit:
        th=fb[3]-fb[1];cx=(fb[0]+fb[2])/2
        maxw=int(2*min(cx-x0,x1-cx))
        co,cf=tight_layer(text,font,0,th,maxw)  # 글자 본체 높이 측정용
        co,cf=fill_layer(text,font,stroke,th,maxw)
        tw=co.shape[1];oy=fb[1]-stroke;ox=int(round(cx-tw/2))
    elif fit:
        ik=inkbox or ink_box(orig,idx,cols,b)
        th=ik[3]-ik[1]
        if align=='left': maxw=x1-ik[0]
        elif align=='right': maxw=ik[2]-x0
        else:
            cx=(ik[0]+ik[2])/2;maxw=int(2*min(cx-x0,x1-cx))
        if wpad is not None: maxw=min(maxw,ik[2]-ik[0]+wpad)
        co,cf=tight_layer(text,font,stroke,th,maxw);tw=co.shape[1]
        oy=ik[1];ox={'left':ik[0],'center':int(round((ik[0]+ik[2]-tw)/2)),'right':ik[2]-tw}[align]
    else:
        w,h=x1-x0,y1-y0
        co,cf=text_layer(text,w,h,font,size,stroke,align);ox,oy=x0,y0
    if shadow:
        dx,dy,sa=shadow
        sh=np.asarray(Image.fromarray((co*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)),np.float32)/255*sa
        composite(idx,cols,ox+dx,oy+dy,sh,np.zeros_like(sh),np.zeros(3),np.zeros(3),None,sb)
    composite(idx,cols,ox,oy,co,cf,fill,outline,rows if (grad and not pixel) else None,sb)
def composite(idx,cols,ox,oy,co,cf,fill,outline,rows,sb):
    H_,W_=co.shape
    cy0,cx0=max(0,oy),max(0,ox);cy1,cx1=min(idx.shape[0],oy+H_),min(idx.shape[1],ox+W_)
    co=co[cy0-oy:cy1-oy,cx0-ox:cx1-ox];cf=cf[cy0-oy:cy1-oy,cx0-ox:cx1-ox]
    bg=cols[idx[cy0:cy1,cx0:cx1]].astype(np.float32);bg[...,3]=np.minimum(255,bg[...,3]*2)
    out=bg.copy()
    for y in range(cy1-cy0):
        fc=fill;ry=cy0+y-sb[1]
        if rows is not None and 0<=ry<len(rows) and rows[ry] is not None: fc=rows[ry]
        oa=co[y][:,None];fa=cf[y][:,None]
        col=outline[None,:]*(1-fa)+fc[None,:]*fa
        a=np.maximum(bg[y,:,3],oa[:,0]*255)
        a=bg[y,:,3]*(1-oa[:,0])+oa[:,0]*255
        out[y,:,:3]=np.where(a[:,None]>0,(bg[y,:,:3]*(bg[y,:,3:4]/255)*(1-oa)+col*oa)/np.maximum(a[:,None]/255,1e-3),0)
        out[y,:,3]=a
    m=(co>0.02)
    sub=idx[cy0:cy1,cx0:cx1]
    sub[m]=nearest(cols,out[m])
def encode(d,idx):
    t=tm2.parse(d);b=bytearray(d);f=idx.reshape(-1)
    if t['itype']==4: f=(f[0::2]&15)|((f[1::2]&15)<<4)
    b[t['imgoff']:t['imgoff']+t['img']]=f.astype(np.uint8).tobytes();return bytes(b)
def preview(cols,idx,path,bg=(40,40,90)):
    im=Image.fromarray(rgba(cols,idx),'RGBA');b=Image.new('RGBA',im.size,bg+(255,));b.alpha_composite(im);b.save(path)
