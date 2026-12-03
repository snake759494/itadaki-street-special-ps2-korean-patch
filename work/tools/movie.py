"""SFD 동영상 한글화: 말풍선 대사 교체 / 자막 삽입 후 전체 재인코딩, 픽처 위치를 원본에 맞춰 제자리 교체
python tools/movie.py 004 [--preview]"""
import sys,os,json,subprocess,importlib.util
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np,av,cv2,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
import sfd
FF=imageio_ffmpeg.get_ffmpeg_exe();M='extract/mov'
_s=importlib.util.spec_from_file_location('ms','trans/movie_subs.py');MS=importlib.util.module_from_spec(_s);_s.loader.exec_module(MS)
FONT='NanumSquareNeo-cBd.ttf'
def white_count(a,box):
    x0,y0,x1,y1=box;return int((a[y0:y1,x0:x1].min(-1)>200).sum())
def bubble_plan(name,nframes):
    """프레임별 (box, text, frac)"""
    plan=[None]*nframes
    for key,(side,tr) in MS.SUBS.items():
        if key.rstrip('L')!=name: continue
        segs=json.load(open(f'{M}/{key}.segs.json'))
        for k,t in tr.items():
            a,b=segs[k];plan[a:b+1]=[(MS.BOXES[side],t)]*(b+1-a)
    return plan
_fc={}
def font(sz):
    if sz not in _fc: _fc[sz]=ImageFont.truetype(FONT,sz)
    return _fc[sz]
def draw_bubble(img,box,text,frac):
    text=text.replace('　',' ')
    x0,y0,x1,y1=box;sub=img[y0:y1,x0:x1]
    m=(sub.min(-1)>150).astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=2)
    sub=cv2.inpaint(np.ascontiguousarray(sub),m,3,cv2.INPAINT_TELEA)
    n=sum(1 for c in text if c!='\n');show=max(0,min(n,int(round(frac*n+0.49))))
    lines=text.split('\n');W=x1-x0-4
    sz=16
    while sz>11 and max(ImageDraw.Draw(Image.new('L',(1,1))).textlength(l,font=font(sz)) for l in lines)>W: sz-=1
    im=Image.fromarray(sub);d=ImageDraw.Draw(im);lh=(y1-y0)//3;cnt=0
    for li,l in enumerate(lines):
        vis=l[:max(0,show-cnt)];cnt+=len(l)
        if vis: d.text((4,li*lh+(lh-sz)//2),vis,font=font(sz),fill=(255,255,255),stroke_width=1,stroke_fill=(40,25,20))
    img[y0:y1,x0:x1]=np.asarray(im)
    return img
EXTRA={}  # name -> fn(i,img)->img (자막·로고)
def load_extra():
    if os.path.exists('trans/movie_extra.py'):
        s=importlib.util.spec_from_file_location('mx','trans/movie_extra.py');mx=importlib.util.module_from_spec(s);s.loader.exec_module(mx);return mx
def frames(name,plan,mx):
    c=av.open(f'{M}/{name}.sfd');segmax={}
    # 구간별 최종 글자 수(타자 효과 비율용)
    for i,f in enumerate(c.decode(video=0)):
        a=f.to_ndarray(format='rgb24')
        if plan and plan[i]:
            box,t=plan[i];w=white_count(a,box);segmax[t]=max(segmax.get(t,1),w)
            yield i,a,(box,t,w)
        else: yield i,a,None
def render_all(name):
    pass
def pic_starts(es):
    r=[];i=0
    while True:
        i=es.find(b'\0\0\1\0',i)
        if i<0:return r
        r.append(i);i+=4
def align(orig,enc,lat):
    po,pn=pic_starts(orig),pic_starts(enc)
    if len(po)!=len(pn): return None
    bo,bn=po+[len(orig)],pn+[len(enc)]
    out=bytearray(enc[:pn[0]])
    if len(out)>po[0]+lat:return None
    out+=b'\0'*max(0,po[0]-len(out))
    for k in range(len(pn)):
        out+=enc[bn[k]:bn[k+1]]
        if len(out)>bo[k+1]+(lat if k+1<len(pn) else 0):return None
        out+=b'\0'*max(0,bo[k+1]-len(out))
    return bytes(out)
def seqinfo(es):
    i=es.find(b'\0\0\1\xb3');h=es[i+4:i+12]
    w=(h[0]<<4)|(h[1]>>4);hh=((h[1]&15)<<8)|h[2];br=(h[4]<<10|h[5]<<2|h[6]>>6)*400
    return w,hh,br
def process(name,preview=False):
    src=open(f'{M}/{name}.sfd','rb').read();es=sfd.video_es(src)
    w,h,br=seqinfo(es)
    gp=[];i=0
    while True:
        i=es.find(b'\0\0\1\xb8',i)
        if i<0:break
        gp.append(i);i+=4
    gsz=15
    bf=4 if name.startswith('cap') else 2
    npic=len(pic_starts(es))
    mx=load_extra()
    if mx and hasattr(mx,'_mx'): mx._mx.clear()
    plan=bubble_plan(name,npic+10)
    # 1패스: 디코드+합성 -> 원시 프레임 파일
    raw=f'{M}/{name}.rgb';fo=open(raw,'wb');n=0
    # 구간 최대 글자 수 먼저 계산
    segmax={}
    if any(plan):
        c=av.open(f'{M}/{name}.sfd')
        for i,f in enumerate(c.decode(video=0)):
            if plan[i]:
                a=f.to_ndarray(format='rgb24');t=plan[i][1];segmax[t]=max(segmax.get(t,1),white_count(a,plan[i][0]))
        c.close()
    c=av.open(f'{M}/{name}.sfd')
    for i,f in enumerate(c.decode(video=0)):
        a=f.to_ndarray(format='rgb24').copy()
        if plan[i]:
            box,t=plan[i];a=draw_bubble(a,box,t,min(1,white_count(a,box)/segmax[t]*1.05))
        if mx and hasattr(mx,'overlay'): a=mx.overlay(name,i,a)
        if preview and i in preview: Image.fromarray(a).save(f'shots/pv_{name}_{i}.png')
        fo.write(a.tobytes());n+=1
    fo.close();c.close()
    if preview: return
    assert n==npic,(n,npic)
    res=None
    for lat in (0,16384,65536):
        for q in (2,3,4,5,6,8,10,12,14,17,20,24,28):
            cmd=[FF,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30000/1001','-i',raw,
                 '-c:v','mpeg2video','-pix_fmt','yuv420p','-qscale:v',str(q),'-qmin','1','-qmax','31','-g',str(gsz),'-bf',str(bf),
                 '-sc_threshold','1000000000','-intra_vlc','1','-maxrate',str(br),'-bufsize','1835008','-aspect','4:3','-seq_disp_ext','never','-f','mpeg2video','-']
            enc=subprocess.run(cmd,capture_output=True).stdout
            if enc.endswith(b'\0\0\1\xb7'): enc=enc[:-4]
            body_o=es[:-4] if es.endswith(b'\0\0\1\xb7') else es
            if len(enc)>len(body_o): continue
            al=align(body_o,enc,lat)
            if al is not None: res=al+es[len(body_o):];break
        if res:break
    os.remove(raw)
    assert res and len(res)==len(es),(name,'정렬 실패')
    dst=sfd.put_video_es(src,res);assert len(dst)==len(src)
    os.makedirs(f'{M}/enc',exist_ok=True);open(f'{M}/enc/{name}.sfd','wb').write(dst)
    print(name,'q',q,'lat',lat,flush=True)

def gop_info(es):
    gp=[];i=0
    while True:
        i=es.find(b'\0\0\1\xb8',i)
        if i<0:break
        gp.append(i);i+=4
    ps=pic_starts(es);out=[]
    for k,g in enumerate(gp):
        e=gp[k+1] if k+1<len(gp) else len(es)
        idx=[j for j,p in enumerate(ps) if g<p<e]
        out.append(dict(start=g,end=e,closed=(es[g+7]>>6)&1,p0=idx[0],p1=idx[-1]+1,types=''.join('?IPB'[(es[ps[j]+5]>>3)&7] for j in idx)))
    return out,ps
def process2(name):
    src=open(f'{M}/{name}.sfd','rb').read();es=sfd.video_es(src)
    if es.endswith(b'\0\0\1\xb7'): body=es[:-4]
    else: body=es
    w,h,br=seqinfo(es);G,ps=gop_info(body)
    mx=load_extra()
    if mx and hasattr(mx,'_mx'): mx._mx.clear()
    plan=bubble_plan(name,len(ps)+10);segmax={}
    if any(plan):
        c=av.open(f'{M}/{name}.sfd')
        for i,f in enumerate(c.decode(video=0)):
            if plan[i]: a=f.to_ndarray(format='rgb24');t=plan[i][1];segmax[t]=max(segmax.get(t,1),white_count(a,plan[i][0]))
        c.close()
    frames=[];changed=[]
    c=av.open(f'{M}/{name}.sfd')
    for i,f in enumerate(c.decode(video=0)):
        a0=f.to_ndarray(format='rgb24');a=a0.copy()
        if plan[i]: box,t=plan[i];a=draw_bubble(a,box,t,min(1,white_count(a,box)/segmax[t]*1.05))
        if mx and hasattr(mx,'overlay'): a=mx.overlay(name,i,a)
        frames.append(a);changed.append(not np.array_equal(a,a0))
    c.close()
    # 표시 순서 = 디코드 순서(av) ; 코드 순서 인덱스와 같은 개수
    # 런: 닫힌 GOP에서 시작, 다음 닫힌 GOP 전까지
    closed=[k for k,g in enumerate(G) if g['closed'] or k==0]+[len(G)]
    runs=[]
    for a,b in zip(closed,closed[1:]):
        p0,p1=G[a]['p0'],G[b-1]['p1']
        if any(changed[p0:p1]):
            last=max(k for k in range(a,b) if any(changed[G[k]['p0']:G[k]['p1']]))
            runs.append((a,min(b,last+2)))
    out=bytearray(body);qs=[]
    for a,b in runs:
        p0,p1=G[a]['p0'],G[b-1]['p1']
        otypes=''.join(G[k]['types'] for k in range(a,b))
        # I의 표시 위치
        kf=[];acc=p0
        for k in range(a,b):
            t=G[k]['types'];lead=len(t)-len(t[1:].lstrip('B'))-1 if not G[k]['closed'] and k!=a else 0
            lead=0
            if not (G[k]['closed'] or k==a):
                j=1
                while j<len(t) and t[j]=='B': j+=1
                lead=j-1
            kf.append(acc+lead-p0);acc+=len(t)
        raw=f'{M}/{name}.rgb';open(raw,'wb').write(b''.join(frames[i].tobytes() for i in range(p0,p1)))
        r='30' if name.startswith('cap') else '30000/1001'
        bf=max(len(x) for x in __import__('re').findall('B+',otypes)) if 'B' in otypes else 0
        orig=bytes(body[G[a]['start']:G[b-1]['end']]);done=None
        for lat in (0,16384,65536,262144,1048576):
            for q in (2,3,4,5,6,8,10,12,14,17,20,24,28,31):
                fk=','.join('%.6f'%((x-0.05)/(30 if r=='30' else 30000/1001)) for x in kf if x>0) or '0'
                cmd=[FF,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',r,'-i',raw,
                     '-c:v','mpeg2video','-pix_fmt','yuv420p','-qscale:v',str(q),'-qmin','1','-qmax','31','-g','1000','-bf',str(bf),'-force_key_frames',fk,
                     '-sc_threshold','1000000000','-intra_vlc','1','-maxrate',str(br),'-bufsize','1835008','-aspect','4:3','-seq_disp_ext','never','-f','mpeg2video','-']
                enc=subprocess.run(cmd,capture_output=True).stdout
                if enc.endswith(b'\0\0\1\xb7'): enc=enc[:-4]
                et=''.join('?IPB'[(enc[j+5]>>3)&7] for j in pic_starts(enc))
                if et!=otypes: raise RuntimeError((name,a,b,otypes[:60],et[:60]))
                # 시퀀스 헤더는 원본 런 시작에 있었는지에 따라 맞춤
                if not orig.startswith(b'\0\0\1\xb3'):
                    enc=enc[enc.find(b'\0\0\1\xb8'):]
                if len(enc)>len(orig): print('big',q,len(enc),len(orig));continue
                al=align(orig,enc,lat)
                if al is not None: done=al;break
            if done: break
        os.remove(raw)
        assert done,(name,a,b,'정렬 실패')
        out[G[a]['start']:G[b-1]['end']]=done;qs.append(q)
    res=bytes(out)+es[len(body):]
    dst=sfd.put_video_es(src,res);assert len(dst)==len(src)
    os.makedirs(f'{M}/enc',exist_ok=True);open(f'{M}/enc/{name}.sfd','wb').write(dst)
    print(name,'runs',len(runs),'q',qs,flush=True)

if __name__=='__main__':
    pv=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
    (process(sys.argv[1],set(pv)) if pv else process2(sys.argv[1]))
