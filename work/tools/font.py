"""한글 글리프 시트 생성. 셀 20x22, 25열 x 23행 = 575/시트, 4bpp 인덱스(0 투명, 1~7 어두운 테두리, 8~15 밝기)"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import tm2
CW,CH,COLS,ROWS=20,22,25,23
PER=COLS*ROWS
FONT_TTF='NanumSquareNeo-cBd.ttf'
def render_hangul(ch,size=15,ss=4):
    f=ImageFont.truetype(FONT_TTF,size*ss)
    im=Image.new('L',(CW*ss,CH*ss),0);d=ImageDraw.Draw(im)
    bb=d.textbbox((0,0),ch,font=f)
    w,h=bb[2]-bb[0],bb[3]-bb[1]
    # 글자 몸통 중심을 원본 글리프 영역 중심(x 9.5, y 12)에 맞춤
    cx,cy=9.5*ss+ss/2,12.0*ss+ss/2
    d.text((cx-w/2-bb[0],cy-h/2-bb[1]),ch,font=f,fill=255)
    a=np.asarray(im.resize((CW,CH),Image.LANCZOS)).astype(np.float32)/255
    return a
def to_idx(a):
    fill=np.zeros(a.shape,np.uint8)
    m=a>0.12
    fill[m]=(8+np.clip(np.round(a[m]*7.99),0,7)).astype(np.uint8)
    fill[a>0.85]=15
    # 테두리: 채움 영역을 1px 팽창
    mm=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    ring=(np.asarray(mm)>0)&~m
    fill[ring]=5
    # 오른쪽 아래 그림자 한 번 더
    sh=np.zeros_like(m);sh[1:,1:]=m[:-1,:-1]
    fill[(fill==0)&sh]=3
    return fill
def glyph_from_sheet(idx,w,gi):
    r,c=divmod(gi%PER,COLS);x0,y0=c*CW,r*CH
    a=np.array(idx,np.uint8).reshape(-1,w)
    return a[y0:y0+CH,x0:x0+CW].copy()
def build_sheets(glyphs):
    """glyphs: list of 20x22 uint8 arrays (index). -> list of 512x512 index arrays"""
    n=(len(glyphs)+PER-1)//PER;out=[]
    for s in range(max(n,3)):
        sh=np.zeros((512,512),np.uint8)
        for k,g in enumerate(glyphs[s*PER:(s+1)*PER]):
            r,c=divmod(k,COLS);sh[r*CH:r*CH+CH,c*CW:c*CW+CW]=g
        out.append(sh)
    return out
def write_tm2(orig,sheet):
    """원본 TIM2 바이트에 4bpp 픽셀만 교체"""
    t=tm2.parse(orig);b=bytearray(orig)
    flat=sheet.reshape(-1)
    px=(flat[0::2]&15)|((flat[1::2]&15)<<4)
    b[t['imgoff']:t['imgoff']+t['img']]=px.astype(np.uint8).tobytes()
    return bytes(b)
