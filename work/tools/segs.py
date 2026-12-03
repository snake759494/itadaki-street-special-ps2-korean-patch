"""튜토리얼 영상 말풍선 대사 구간 분할: python tools/segs.py 001"""
import av,sys,json,numpy as np
from PIL import Image,ImageDraw
BOX=(205,28,488,102)
def run(n):
    c=av.open(f'extract/mov/{n}.sfd');cnt=[];keep={}
    fr=[]
    for i,f in enumerate(c.decode(video=0)):
        a=f.to_ndarray(format='rgb24')[BOX[1]:BOX[3],BOX[0]:BOX[2]].astype(int)
        w=((a.min(-1)>200)).sum();cnt.append(w);fr.append(a.astype(np.uint8))
    cnt=np.array(cnt);segs=[];s=None
    for i,v in enumerate(cnt):
        if v>15 and s is None: s=i
        # 끝: 글자 수가 급감
        if s is not None and (v<=15 or (i+1<len(cnt) and cnt[i+1]<v*0.6 and v>40)):
            if i-s>10: segs.append((s,i))
            s=None if v<=15 else i+1
    if s is not None: segs.append((s,len(cnt)-1))
    json.dump(segs,open(f'extract/mov/{n}.segs.json','w'))
    W=BOX[2]-BOX[0];H=BOX[3]-BOX[1]
    S=Image.new('RGB',(2*W,((len(segs)+1)//2)*(H+14)));d=ImageDraw.Draw(S)
    for k,(a,b) in enumerate(segs):
        x,y=(k%2)*W,(k//2)*(H+14);S.paste(Image.fromarray(fr[b-1]),(x,y+14));d.text((x,y),f'{k} {a/29.97:.1f}-{b/29.97:.1f}',fill=(255,255,0))
    S.save(f'shots/segs_{n}.png');print(n,len(segs))
if __name__=='__main__':
    for n in sys.argv[1:]: run(n)
