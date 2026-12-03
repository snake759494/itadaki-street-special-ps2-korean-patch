"""번역 단위 정의: 실제 화면 텍스트 판정, 용량 계산"""
import json,re,sys,os
sys.path.insert(0,os.path.dirname(__file__))
from scan import D
FONT=set()
_t=D[0x2344b0:D.find(b'\0',0x2344b0)]
i=0
while i<len(_t):
    if 0x80<=_t[i]<0xa0: FONT.add(_t[i:i+2].decode('cp932'));i+=2
    else: i+=1
S={int(k,16):v for k,v in json.load(open('extract/strings.json',encoding='utf-8')).items()}
P={int(k,16):[int(x,16) for x in v] for k,v in json.load(open('extract/ptrs.json')).items()}
C={int(k,16) for k in json.load(open('extract/coderefs.json'))}

SKIP=[(0x29d9c0,0x29da9f),(0x29dc40,0x29e0c0),(0x38c960,0x38cb6f),(0x38cf00,0x38d6a0),(0x38dba0,0x3a5000)]  # 디버그 메뉴
CTRL=r'(?:%[ -]?\d*[dsnx]|[a-z]|W\d|F\d)'
def real(o,t):
    if o<0x214000 or any(a<=o<b for a,b in SKIP): return False
    fw=[c for c in t if ord(c)>0x7f]
    if not fw or any(c not in FONT for c in fw): return False
    if len(fw)<2 and not re.search(r'[぀-ヿ一-鿿]',t): return False
    if len(fw)<2 and len(t)<3: return False
    asc=re.sub(CTRL,'',re.sub(r'^(l|r)?(W\d)?(F\d)?','',t))
    asc=re.sub(r'[^\x21-\x7e]','',asc)
    if len(asc)>len(fw): return False
    return True
# 텍스트 바이트가 우연히 주소처럼 보이는 가짜 포인터 제거
import bisect as _bs
_SS=sorted(o for o,x in S.items() if real(o,x) or (0x2e6000<=o<0x383000 and len(x)>=3));_SE=[D.find(b'\0',o) for o in _SS]
def _inside(l):
    i=_bs.bisect_right(_SS,l)-1
    return i>=0 and _SS[i]<=l<=_SE[i]
P={o:[l for l in ls if not _inside(l) and not _inside(l+3)] for o,ls in P.items()}
P={o:ls for o,ls in P.items() if ls}
def slot(o):
    """원래 자리에서 쓸 수 있는 바이트 수(종료 0 제외): 다음 비0 바이트 전까지"""
    e=D.find(b'\0',o);z=e
    while z<len(D) and D[z]==0 and z-o<4096: z+=1
    return z-o-1
def units():
    return {o:t for o,t in S.items() if real(o,t)}
def lw(line):
    line=re.sub(r'^(l|r)?(W\d)?(F\d)?','',line)
    return (sum(2 if ord(c)>0x7f else 1 for c in line)+1)//2
DLG=(0x2e6508,0x382a80)
def norm_units():
    """{off: (jp, info)} — 맵 데이터 안 이름의 앞 1바이트 잡값은 떼어냄"""
    out={}
    for o,t in units().items():
        if 0x2a0000<=o<0x2b0000 and re.match(r'^[\x21-\x7e][^\x00-\x7f]',t):
            o+=1;t=t[1:]
        reloc=(o in P) and (o not in C)
        ls=t.split('\n');w=max(lw(l) for l in ls)
        dlg=DLG[0]<=o<DLG[1] and re.match(r'^(l|r)?(W\d)?F\d',t)
        if dlg: maxw,maxl=max(16,w),max(3,len(ls))
        else: maxw,maxl=(w if w<6 else w+1),len(ls)
        info=dict(maxw=maxw,maxl=maxl,reloc=reloc)
        if not reloc:
            L=len(t.encode('cp932'));s=slot(o)
            info['maxb']=max(L,s-8)
        out[o]=(t,info)
    return out
