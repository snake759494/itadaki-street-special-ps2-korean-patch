import sys,os;sys.path.insert(0,os.path.dirname(__file__));import img
from PIL import Image,ImageDraw
def crop(key,reg,path,z=2):
    t,c,idx=img.decode(img.load(*key))
    im=Image.fromarray(img.rgba(c,idx),'RGBA');b=Image.new('RGBA',im.size,(40,40,90,255));b.alpha_composite(im)
    x0,y0,x1,y1=reg;cr=b.crop(reg).resize(((x1-x0)*z,(y1-y0)*z),Image.NEAREST);d=ImageDraw.Draw(cr)
    for x in range((x0//20+1)*20,x1,20): d.line([((x-x0)*z,0),((x-x0)*z,6)],fill=(255,0,0));d.text(((x-x0)*z+1,0),str(x),fill=(255,80,80))
    for y in range((y0//20+1)*20,y1,20): d.line([(0,(y-y0)*z),(6,(y-y0)*z)],fill=(0,255,0));d.text((0,(y-y0)*z+1),str(y),fill=(80,255,80))
    cr.save(path)
if __name__=='__main__':
    crop(eval(sys.argv[1]),eval(sys.argv[2]),sys.argv[3],int(sys.argv[4]) if len(sys.argv)>4 else 2)
