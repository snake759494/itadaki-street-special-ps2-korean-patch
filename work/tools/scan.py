import struct,re,collections,json
D=open('extract/SLPM_657.97','rb').read()
BASE=0xfff80
def is_text(s):
    try: t=s.decode('cp932')
    except: return False
    return any(ord(c)>0x3000 for c in t)
def strat(off):
    j=D.find(b'\0',off);return D[off:j]
ptrs=collections.defaultdict(list)
for k in range(0x80,len(D)-3,4):
    v=struct.unpack_from('<I',D,k)[0]
    o=v-BASE
    if 0x1a0000<=o<0x3a5000 and (D[o-1]==0 ):
        s=strat(o)
        if len(s)>=2 and is_text(s): ptrs[o].append(k)
if __name__=="__main__":
  print(len(ptrs))
  json.dump({hex(o):[hex(x) for x in v] for o,v in sorted(ptrs.items())},open('extract/ptrs.json','w'))
