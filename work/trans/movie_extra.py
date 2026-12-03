# 캡션 영상(cap36/37) 문구 교체, 오프닝(paon) 로고 아래 작은 한글 제목
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
HV='NanumSquareNeo-eHv.ttf';BD='NanumSquareNeo-cBd.ttf'
CAP={
'cap36':[((30,90,226,125),0.5,3.6,'구역이란 뭘까？','w'),((85,40,160,70),5.5,8.6,'이게','w'),((62,158,192,192),5.5,8.6,'구역 색깔','w'),
         ((35,35,215,66),12.5,17.6,'같은 색깔의 칸이','w'),((62,158,192,192),13.4,17.0,'같은 구역！','w'),((48,145,212,210),16.6,21.2,'같은 구역을\n모으면……','w'),
         ((62,35,192,70),20.5,26.6,'쇼핑료가','w'),((28,160,228,202),21.0,26.6,'쭉쭉 올라간다！','w')],
'cap37':[((22,95,244,132),1.5,5.2,'５배 매수란……','w'),((25,38,205,76),5.5,10.5,'누군가의 가게에','w'),((85,125,192,162),6.0,10.5,'멈춰서','w'),
         ((18,140,248,182),17.4,21.6,'５배 가격으로……','w'),((22,133,148,168),21.5,26.5,'억지로','w'),((85,163,244,207),21.5,26.5,'사들여라！','w'),
         ((42,33,212,72),29.4,34.7,'이것이 필살','w'),((38,138,218,188),29.8,34.7,'５배 매수！','r')],
}
_mx={}
def _mask(a,box,kind):
    x0,y0,x1,y1=box;s=a[y0:y1,x0:x1].astype(int)
    if kind=='r': return ((s[...,0]>180)&(s[...,1]<90)&(s[...,2]<90))
    return (s.min(-1)>105)&((s.max(-1)-s.min(-1))<45)
def _draw(a,box,text,kind,alpha):
    x0,y0,x1,y1=box;W,H=x1-x0,y1-y0;lines=text.split('\n')
    sz=int(H/len(lines)*0.8)
    f=ImageFont.truetype(HV,sz*3)
    big=Image.new('RGBA',(W*3,H*3),(0,0,0,0));d=ImageDraw.Draw(big)
    while max(d.textlength(l,font=f) for l in lines)>W*3-8 and sz>8: sz-=1;f=ImageFont.truetype(HV,sz*3)
    lh=H*3//len(lines);col=(255,255,255) if kind=='w' else (255,30,30)
    for k,l in enumerate(lines): d.text((W*3//2,k*lh+lh//2),l,font=f,anchor='mm',fill=col+(255,),stroke_width=6,stroke_fill=(0,0,0,255))
    o=np.asarray(big.resize((W,H),Image.LANCZOS)).astype(np.float32)
    al=o[...,3:4]/255*alpha;sub=a[y0:y1,x0:x1].astype(np.float32)
    a[y0:y1,x0:x1]=(sub*(1-al)+o[...,:3]*al).astype(np.uint8)
def overlay(name,i,a):
    t=i/29.97 if not name.startswith('cap') else i/30.0
    if name in CAP:
        for box,s,e,text,kind in CAP[name]:
            if not (s-0.2<=t<=e+0.8): continue
            m=_mask(a,box,kind);key=(name,box)
            cnt=int(m.sum());_mx[key]=max(_mx.get(key,1),cnt)
            if cnt<4: continue
            frac=min(1,(a[y0:y1,x0:x1][m].min(-1).mean()-60)/170) if False else min(1,cnt/max(_mx[key]*0.85,1))
            x0,y0,x1,y1=box
            mm=cv2.dilate(m.astype(np.uint8)*255,np.ones((3,3),np.uint8),iterations=2)
            a[y0:y1,x0:x1]=cv2.inpaint(np.ascontiguousarray(a[y0:y1,x0:x1]),mm,3,cv2.INPAINT_TELEA)
            _draw(a,box,text,kind,frac)
    if name=='paon' and 91.6<=t<=99.6:
        al=min(1,(t-91.6)/0.5,(99.6-t)/0.5)
        _draw(a,(76,408,436,432),'드래곤 퀘스트 & 파이널 판타지 in 이타다키 스트리트 스페셜','w',al*0.95)
    return a
