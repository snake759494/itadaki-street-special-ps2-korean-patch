"""한글패치 빌드: python tools/build.py [--test] -> (Korean).iso"""
import sys,os,json,glob,struct,re,shutil,collections
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
import units as U, afs, tm2, font, iso
B=0xfff80
ELF=bytearray(open('extract/SLPM_657.97','rb').read())
ORIG=bytes(ELF)
OUT='Dragon Quest & Final Fantasy in Itadaki Street Special (Korean).iso'
POOLS=[(0x2b0da0,0x2b82e0),(0x2b8310,0x2b8d90),(0x2b9d10,0x2bb540),(0x2e11d0,0x2e5020),(0x2e6508,0x2e8c00),(0x2e8c40,0x382a80)]
def log(*a): print(*a,flush=True)

# ---------- 번역 로드 ----------
NU=U.norm_units()
TR={}
for p in sorted(glob.glob('trans/ko/*.json')):
    for k,v in json.load(open(p,encoding='utf-8')).items(): TR[int(k,16)]=v
if os.path.exists('trans/extra.json'):
    for k,v in json.load(open('trans/extra.json',encoding='utf-8')).items(): TR[int(k,16)]=v
TR={o:v for o,v in TR.items() if o in NU}
# 자동 추출에서 빠진 문자열(직접 번역 사전) 위치 찾기
import importlib.util as _ilu
_sp=_ilu.spec_from_file_location('xt','trans/extra_text.py');_xt=_ilu.module_from_spec(_sp);_sp.loader.exec_module(_xt)
EXTRA={}
_cov=sorted((o,ORIG.find(b'\0',o)) for o in NU)
import bisect as _b
_cs=[a for a,_ in _cov]
def _covered(p):
    k=_b.bisect_right(_cs,p)-1
    return k>=0 and _cov[k][0]<=p<_cov[k][1]
for jp,ko in _xt.T.items():
    pat=jp.encode('cp932')+b'\0'
    i=ORIG.find(pat,0x214000)
    while i>=0:
        ok=not _covered(i) and not any(a<=i<b for a,b in U.SKIP)
        if len(jp)<=2 and ORIG[i-1]!=0: ok=False   # 한 글자 라벨은 독립 문자열만
        if ok and any(a<=i<b for a,b in POOLS):
            if i in U.S: TR[i]=ko      # 재배치 풀 안: 일반 번역과 함께 재배치
            else: log('풀 안 부분 문자열 건너뜀',hex(i))
        elif ok: EXTRA[i]=ko
        i=ORIG.find(pat,i+1)
log('추가 문자열',len(EXTRA))
log('번역 적용 대상',len(TR),'/',len(NU))

# ---------- 글리프 목록 ----------
tab=ORIG[0x2344b0:ORIG.find(b'\0',0x2344b0)]
orig_codes=[];i=0
while i<len(tab):
    if 0x80<=tab[i]<0xa0: orig_codes.append(tab[i:i+2]);i+=2
    else: i+=1
def is_kana_kanji(c):
    ch=c.decode('cp932');return bool(re.match(r'[ぁ-ヿ一-鿿]',ch)) and ch not in 'ー々'
KEEP_KANA=False
keep=[c for c in orig_codes if not is_kana_kanji(c) or (KEEP_KANA and re.match(r'[ぁ-ヿ]',c.decode('cp932')))]
cnt=collections.Counter(ch for v in list(TR.values())+list(EXTRA.values()) for ch in v if '가'<=ch<='힣')
# 1번 시트만 쓰는 화면(상태 패널 등)을 위해 이름·메뉴류 문자를 앞쪽에 배치
PRI_R=[(0x22f700,0x230000),(0x233b00,0x234000),(0x2a0000,0x2b0000),(0x2e6500,0x2e65d0),(0x29c400,0x29e900),(0x22bd40,0x22e300)]
pri=set()
for o,v in TR.items():
    if any(a<=o<b for a,b in PRI_R) and not (0x22bd40<=o<0x22e300 and len(v)>8):
        pri|={c for c in v if '가'<=c<='힣'}
hang=sorted(cnt,key=lambda c:(c not in pri,-cnt[c],c))
CAP=575*3
if len(keep)+len(hang)>CAP:
    log('경고: 글리프 초과',len(keep),len(hang));
    keep=[c for c in keep if not is_kana_kanji(c)]
    assert len(keep)+len(hang)<=CAP,(len(keep),len(hang))
# 한글 코드: 0x889F 부터
def codes():
    for lead in range(0x88,0xa0):
        for tr in list(range(0x40,0x7f))+list(range(0x80,0xfd)):
            if lead==0x88 and tr<0x9f: continue
            yield bytes([lead,tr])
cg=codes();HMAP={h:next(cg) for h in hang}
log('유지 글리프',len(keep),'한글',len(hang),'합계',len(keep)+len(hang))

def enc(s):
    out=bytearray()
    for ch in s:
        if ch in HMAP: out+=HMAP[ch]
        else: out+=ch.encode('cp932')
    return bytes(out)

# ---------- 폰트 시트 ----------
A=bytearray(open('extract/ITASUTO.AFS','rb').read())
ents,names,_=afs.parse(A)
FONTS={n:i for i,n in enumerate(names) if n.startswith('font00')}
src_sheets={}
for k,n in enumerate(['font001.tm2','font003.tm2','font004.tm2']):
    o,s=ents[FONTS[n]];_,t,idx=tm2.to_img(bytes(A[o:o+s]));src_sheets[k]=idx
o,s=ents[FONTS['font002.tm2']];_,_,idx2=tm2.to_img(bytes(A[o:o+s]))
glyphs=[];glyphs2=[]
pos={c:k for k,c in enumerate(orig_codes)}
for c in keep:
    gi=pos[c];sh=gi//575
    glyphs.append(font.glyph_from_sheet(src_sheets[sh],512,gi))
    glyphs2.append(font.glyph_from_sheet(idx2 if sh==0 else src_sheets[sh],512,gi))
for h in hang:
    g=font.to_idx(font.render_hangul(h));glyphs.append(g);glyphs2.append(g)
sheets=font.build_sheets(glyphs);sheets2=font.build_sheets(glyphs2)
newtab=b''.join(keep)+b''.join(HMAP[h] for h in hang)+b'\0'

# ---------- 문자열 배치 ----------
P=U.P
def strend(o): return ORIG.find(b'\0',o)
def nextnz(o):
    z=strend(o)
    while z<len(ORIG) and ORIG[z]==0: z+=1
    return z
free=[]
nreloc=0
def movable(o): return (o in P) and (o not in U.C)
def newbytes(o):
    if o in TR: return enc(TR[o])+b'\0'
    return ORIG[o:strend(o)+1]
inpool=lambda o:any(a<=o<b for a,b in POOLS)
# 1) 풀: 전부 다시 채워 넣기
for a,b in POOLS:
    strs=[o for o in U.S if a<=o<b]
    pins=[]
    for o in strs:
        if not movable(o):
            nb=newbytes(o);cap=nextnz(o)-o
            if len(nb)>cap: log('풀 고정 초과',hex(o));nb=ORIG[o:strend(o)+1]
            pins.append((o,o+len(nb),nb))
    ELF[a:b]=b'\0'*(b-a)
    for s,e,nb in pins: ELF[s:e]=nb
    cur=(a+3)&~3
    for o in sorted(strs):
        if not movable(o): continue
        nb=newbytes(o)
        while True:
            hit=[(s,e) for s,e,_ in pins if s<cur+len(nb)+1 and cur<e+1]
            if not hit: break
            cur=(max(e for s,e in hit)+1+3)&~3
        assert cur+len(nb)<=b,('풀 넘침',hex(a))
        ELF[cur:cur+len(nb)]=nb
        for loc in P[o]: struct.pack_into('<I',ELF,loc,cur+B)
        cur=(cur+len(nb)+3)&~3;nreloc+=1
    # 남은 구간(고정 문자열 피해서)을 여유 공간으로
    edges=sorted([(s,e) for s,e,_ in pins if e>cur])
    p0=cur
    for s,e in edges:
        if s-1-p0>=16: free.append((p0,s-1))
        p0=(e+1+3)&~3
    if b-1-p0>=16: free.append((p0,b-1))
# 2) 풀 밖
pending=[]
for o,v in sorted(TR.items()):
    if inpool(o): continue
    t,info=NU[o]
    b=enc(v)+b'\0'
    L=strend(o)-o
    if not info['reloc'] or not movable(o):
        cap=info.get('maxb',L)
        if len(b)-1>cap: log('용량초과(고정)',hex(o),len(b)-1,cap,v);b=ORIG[o:o+L+1]
        ELF[o:o+L+1]=b'\0'*(L+1);ELF[o:o+len(b)]=b
        continue
    lim=max(L+1,nextnz(o)-o-4)
    if len(b)<=lim:
        ELF[o:o+L+1]=b'\0'*(L+1);ELF[o:o+len(b)]=b
    else:
        pending.append((o,b))
def alloc(n):
    free.sort(key=lambda x:x[1]-x[0])
    for k,(a,e) in enumerate(free):
        if e-a>=n:
            free[k]=((a+n+3)&~3,e);return a
    raise Exception('공간 부족 %d'%n)
for o,b in sorted(pending,key=lambda x:-len(x[1])):
    try: a=alloc(len(b))
    except Exception:
        log('공간부족-원문유지',hex(o));continue
    L=strend(o)-o;ELF[o:o+L+1]=b'\0'*(L+1)
    ELF[a:a+len(b)]=b
    for loc in P[o]: struct.pack_into('<I',ELF,loc,a+B)
    nreloc+=1
# 추가 문자열: 제자리 기록
for o,v in sorted(EXTRA.items()):
    b=enc(v)+b'\0';L=strend(o)-o
    cap=max(L,(nextnz(o)-o-1)-8)
    if len(b)-1>cap: log('추가 용량초과',hex(o),len(b)-1,cap,v);continue
    ELF[o:o+L+1]=b'\0'*(L+1);ELF[o:o+len(b)]=b
# 글꼴 표
if len(newtab)<=0x234fc0-0x2344b0:
    ta=0x2344b0;ELF[ta:0x234fc0]=b'\0'*(0x234fc0-ta)
else: ta=alloc(len(newtab))
ELF[ta:ta+len(newtab)]=newtab
va=ta+B;hi=(va+0x8000)>>16;lo=va&0xffff
# lui a0,hi @0x233bbc ; addiu a0,a0,lo @0x233bc4
assert struct.unpack_from('<I',ORIG,0x233bbc-B)[0]==0x3c040033
struct.pack_into('<I',ELF,0x233bbc-B,0x3c040000|hi)
struct.pack_into('<I',ELF,0x233bc4-B,0x24840000|lo)
log('재배치',nreloc,'글꼴표',hex(ta),'남은 여유',sum(e-a for a,e in free))
open('extract/SLPM_ko.bin','wb').write(ELF)
json.dump({h:HMAP[h].hex() for h in hang},open('extract/charmap.json','w',encoding='utf-8'),ensure_ascii=False)

# ---------- 폰트 TM2 ----------
newfont={}
for n,sh in (('font001.tm2',sheets[0]),('font002.tm2',sheets2[0]),('font003.tm2',sheets[1]),('font004.tm2',sheets[2])):
    o,s=ents[FONTS[n]];nb=font.write_tm2(bytes(A[o:o+s]),sh);A[o:o+s]=nb;newfont[n]=nb
from PIL import Image
for k,sh in enumerate(sheets):
    pal=np.array([(0,0,60)]+[(30,30,30)]*7+[(110+k2*20,)*3 for k2 in range(8)],np.uint8)
    Image.fromarray(pal[sh]).save(f'extract/sheet{k}.png')

# ---------- ISO ----------
R=iso.records()
if not os.path.exists(OUT) or '--fresh' in sys.argv:
    log('ISO 복사');shutil.copyfile(iso.ISO,OUT)
with open(OUT,'r+b') as f:
    def put(name,data,orig_name=None):
        lba,sz=R[name];assert len(data)==sz,(name,len(data),sz);f.seek(lba*2048);f.write(data)
    put('SLPM_657.97',bytes(ELF))
    lba,_=R['ITASUTO.AFS']
    for n,nb in newfont.items():
        o,s=ents[FONTS[n]];f.seek(lba*2048+o);f.write(nb)
    for n,tn in (('font001.tm2','TEMP/FONT001.TM2'),('font002.tm2','TEMP/FONT002.TM2'),('font003.tm2','TEMP/FONT003.TM2'),('font004.tm2','TEMP/FONT004.TM2')):
        if R[tn][1]==len(newfont[n]): put(tn,newfont[n])
    # 이미지
    import imgbuild
    lbaM,EM=__import__('img').menu_entries()
    lbaI,_=R['ITASUTO.AFS']
    for (src,i),data in imgbuild.build().items():
        if src=='M': o,s=EM[i];assert len(data)==s;f.seek(lbaM*2048+o);f.write(data)
        elif src=='C':
            ca=open('extract/CASINO.AFS','rb').read();ce,cn,_=afs.parse(ca);o,_s=ce[cn.index(i[0])]
            assert ca[o+i[1]:o+i[1]+len(data)][:4]==b'TIM2'
            lbaC,_=R['CASINO.AFS'];f.seek(lbaC*2048+o+i[1]);f.write(data)
        elif src=='C3':
            ca=open('extract/CASINO.AFS','rb').read();ce,cn,_=afs.parse(ca);o,_s=ce[cn.index(i[0])]
            assert ca[o+i[1]:o+i[1]+4]==b'TIM3' and len(data)<=_s-i[1]
            lbaC,_=R['CASINO.AFS'];f.seek(lbaC*2048+o+i[1]);f.write(data)
        elif src=='G':
            lbaG,_=R['GAME.AFS'];f.seek(lbaG*2048+i);assert f.read(4)==b'TIM3';f.seek(lbaG*2048+i);f.write(data)
        elif src=='X':
            xa=open('extract/XOE.AFS','rb').read();xe,_,_=afs.parse(xa);o,s=xe[i];assert len(data)==s
            lbaX,_=R['XOE.AFS'];f.seek(lbaX*2048+o);f.write(data)
        else: o,s=ents[i];assert len(data)==s;f.seek(lbaI*2048+o);f.write(data)
    # 동영상
    MOV={'MENU.AFS':{41:'paon',103:'001',104:'002',105:'003',106:'004',107:'005'},'MOV/TUTOR.AFS':{0:'cap36',1:'cap37'}}
    for arc,m in MOV.items():
        lba,_=R[arc];f.seek(lba*2048);h=f.read(0x2000)
        for i,nm in m.items():
            p='extract/mov/enc/%s.sfd'%nm
            if not os.path.exists(p): log('동영상 없음',nm);continue
            o,s=struct.unpack_from('<II',h,8+8*i);d=open(p,'rb').read();assert len(d)==s,(nm,len(d),s)
            f.seek(lba*2048+o);f.write(d)
log('완료',OUT)
