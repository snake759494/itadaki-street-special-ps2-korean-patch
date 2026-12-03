import av,sys,os
from PIL import Image,ImageDraw
def sheet(p,out,step=4.0,cols=6,w=200):
    c=av.open(p);fr=[];nxt=0
    for f in c.decode(video=0):
        t=float(f.pts*f.time_base)
        if t>=nxt: im=f.to_image();im=im.resize((w,int(w*im.height/im.width*(448/im.height if im.height<448 else 1)) if False else int(w*0.75)));fr.append((t,im));nxt+=step
    rows=(len(fr)+cols-1)//cols;S=Image.new('RGB',(cols*w,rows*(int(w*0.75)+12)));d=ImageDraw.Draw(S)
    for k,(t,im) in enumerate(fr):
        x,y=(k%cols)*w,(k//cols)*(int(w*0.75)+12);S.paste(im,(x,y+12));d.text((x,y),'%.1f'%t,fill=(255,255,0))
    S.save(out)
if __name__=='__main__': sheet(sys.argv[1],sys.argv[2],float(sys.argv[3]))
