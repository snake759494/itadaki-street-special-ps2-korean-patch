import pycdlib,sys,os
ISO='Dragon Quest & Final Fantasy in Itadaki Street Special (Japan).iso'
def records():
    iso=pycdlib.PyCdlib();iso.open(ISO);out={}
    for root,dirs,files in iso.walk(iso_path='/'):
        for f in files:
            p=root.rstrip('/')+'/'+f;r=iso.get_record(iso_path=p)
            out[p.split(';')[0].lstrip('/')]=(r.extent_location(),r.data_length)
    iso.close();return out
def read(name):
    lba,sz=records()[name]
    with open(ISO,'rb') as f: f.seek(lba*2048);return f.read(sz)
if __name__=='__main__':
    for n in sys.argv[1:]:
        d=read(n);os.makedirs(os.path.dirname('extract/'+n) or 'extract',exist_ok=True);open('extract/'+n,'wb').write(d)
