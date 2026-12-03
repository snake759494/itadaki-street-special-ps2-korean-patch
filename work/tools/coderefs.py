"""코드 내 lui+addiu/ori 로 만드는 주소 수집 -> {target_off: [(lui_off, lo_off)]}"""
import struct,json,collections
D=open('extract/SLPM_657.97','rb').read();B=0xfff80
TEXT_END=0x1a0000
def scan():
    refs=collections.defaultdict(list)
    for k in range(0x80,TEXT_END,4):
        w=struct.unpack_from('<I',D,k)[0]
        if w>>26!=0xf: continue
        rt=(w>>16)&31;hi=w&0xffff
        for m in range(k+4,min(k+64,TEXT_END),4):
            w2=struct.unpack_from('<I',D,m)[0];op=w2>>26
            rs=(w2>>21)&31;rt2=(w2>>16)&31
            if op in (9,13) and rs==rt:
                lo=w2&0xffff
                v=(hi<<16)+(lo-0x10000 if (op==9 and lo&0x8000) else lo)
                refs[v-B].append((k,m))
                if rt2==rt: break
            elif op==0xf and rt2==rt: break
    return refs
if __name__=='__main__':
    r=scan();json.dump({hex(k):v for k,v in r.items() if 0x1a0000<=k<0x3a5000},open('extract/coderefs.json','w'))
    print(len(r))
