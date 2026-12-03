"""Sofdec(SFD) = MPEG-1 PS. 영상 ES 추출/제자리 교체"""
import struct
def mpeg1_payload(d,i):
    """PES(MPEG-1) 시작 i -> payload 시작"""
    j=i+6
    while d[j]==0xff: j+=1
    if d[j]&0xc0==0x40: j+=2
    if d[j]&0xf0==0x20: j+=5
    elif d[j]&0xf0==0x30: j+=10
    else: j+=1
    return j
def packets(d):
    i=0;n=len(d)
    while i<n-4:
        if d[i:i+3]!=b'\0\0\1': i+=1;continue
        sid=d[i+3]
        if sid==0xba: i+=12 if (d[i+4]&0xf0)==0x20 else 14+(d[i+13]&7);continue
        if sid==0xb9: i+=4;continue
        ln=struct.unpack('>H',d[i+4:i+6])[0]
        if sid==0xbb or sid==0xbe or sid==0xbf or sid==0xbc: i+=6+ln;continue
        yield sid,mpeg1_payload(d,i),i+6+ln
        i+=6+ln
def video_es(d): return b''.join(d[a:b] for s,a,b in packets(d) if 0xe0<=s<=0xef)
def put_video_es(d,es):
    d=bytearray(d);o=0
    for s,a,b in list(packets(bytes(d))):
        if 0xe0<=s<=0xef: d[a:b]=es[o:o+b-a];o+=b-a
    assert o==len(es),(o,len(es))
    return bytes(d)
