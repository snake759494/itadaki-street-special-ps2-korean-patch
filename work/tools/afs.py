import struct,sys
def parse(d):
    assert d[:4]==b'AFS\0';n=struct.unpack_from('<I',d,4)[0]
    ents=[struct.unpack_from('<II',d,8+8*i) for i in range(n)]
    no,ns=struct.unpack_from('<II',d,8+8*n)
    names=[]
    if no and ns:
        for i in range(n):
            r=d[no+48*i:no+48*i+48];names.append(r[:32].split(b'\0')[0].decode('ascii','replace'))
    else: names=['%04d'%i for i in range(n)]
    return ents,names,(no,ns)
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read();e,nm,t=parse(d);print(len(e),t)
    for i,((o,s),n) in enumerate(zip(e,nm)):
        print(i,n,hex(o),s,d[o:o+16].hex())
