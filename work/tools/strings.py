import struct,re,json,sys
sys.path.insert(0,'tools')
from scan import D,BASE
def dec(s):
    try:t=s.decode('cp932')
    except: return None
    if re.search(r'[｡-ﾟ]',t): return None
    if not all(c.isprintable() or c in '\n　' for c in t): return None
    if sum(1 for c in t if ord(c)>0x3000)<1: return None
    return t
def collect():
    out={}
    i=0x1a0000;E=len(D)
    while i<E:
        if D[i]!=0 and D[i-1]==0:
            j=D.find(b'\0',i);t=dec(D[i:j])
            if t: out[i]=t
            i=j
        i+=1
    return out
if __name__=='__main__':
    S=collect();P={int(k,16):v for k,v in json.load(open('extract/ptrs.json')).items()}
    print(len(S),sum(1 for o in S if o in P),sum(1 for o in P if o not in S))
    json.dump({hex(o):t for o,t in S.items()},open('extract/strings.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
