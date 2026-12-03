import sys,os,importlib.util
sys.path.insert(0,os.path.dirname(__file__))
import img
spec=importlib.util.spec_from_file_location('s','trans/images.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def build(preview=False,only=None):
    out={}
    for key,items in m.SPEC.items():
        if only and key not in only: continue
        d=img.load(*key);t,c,idx=img.decode(d)
        for box,txt,o in items: img.put_text(idx,c,box,txt,**o)
        out[key]=img.encode(d,idx)
        if preview: os.makedirs('extract/prev',exist_ok=True);img.preview(c,idx,'extract/prev/%s_%s.png'%(key[0],str(key[1]).replace("'",'').replace(' ','').replace('(','').replace(')','').replace(',','_')))
    if not only:
        import gtex;out.update(gtex.build())
    return out
if __name__=='__main__':
    build(True,[eval(a) for a in sys.argv[1:]] or None)
