"""번역 검사: python tools/check.py d00 [d01 ...]  -> 문제 목록 출력"""
import json,re,sys,os
ALLOWED=set('　，．・：；？！ー－／～…「」『』（）［］【】｛｝＋×＝＜＞％＆＊＠＃＄￥○■▲▼→⇒♪’”①②③④⑤⑥⑦⑧⑨⑩⑪⑫ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ々')
ALLOWED|=set(chr(c) for c in range(0xff10,0xff1a))|set(chr(c) for c in range(0xff21,0xff3b))|set(chr(c) for c in range(0xff41,0xff5b))
PRE=re.compile(r'^(l|r)?(W\d)?(F\d)?')
TOK=re.compile(r'%[ -]?\d*[dsnx]|[a-z]|[A-Z0-9 -~]')
def toks(t):
    m=PRE.match(t).group();body=t[len(m):]
    return m,sorted(re.findall(r'%[ -]?\d*[dsnx]|[\x21-\x7e]',re.sub(r'%[ -]?\d*[dsnx]','',body))+re.findall(r'%[ -]?\d*[dsnx]',body))
def lw(line):
    line=PRE.sub('',line);line=re.sub(r'%[ -]?\d*[dsnx]','ＸＸ',line)
    return (sum(2 if ord(c)>0x7f else 1 for c in line)+1)//2
def check(src,ko):
    errs=[]
    for it in src:
        i=it['id'];jp=it['jp']
        if i not in ko: errs.append((i,'누락'));continue
        k=ko[i]
        if not isinstance(k,str) or not k.strip(): errs.append((i,'빈 번역'));continue
        pj,tj=toks(jp);pk,tk=toks(k)
        if pj!=pk: errs.append((i,f'접두사 불일치 {pj!r}->{pk!r}'))
        if tj!=tk: errs.append((i,f'제어코드/반각문자 불일치 {tj}->{tk}'))
        bad=[c for c in k if ord(c)>0x7f and not ('가'<=c<='힣') and c not in ALLOWED]
        if bad: errs.append((i,'허용 안 된 문자 '+''.join(sorted(set(bad)))))
        if ' ' in k.replace('% ','') and ' ' not in jp: errs.append((i,'반각 공백 사용'))
        ls=k.split('\n')
        if len(ls)>it['maxl']: errs.append((i,f'줄 수 {len(ls)}>{it["maxl"]}'))
        for l in ls:
            if lw(l)>it['maxw']: errs.append((i,f'줄 너비 {lw(l)}>{it["maxw"]}: {l}'))
        if 'maxc' in it:
            b=len(k.encode('utf-16-le'))//2  # 대략
            nb=sum(2 if ord(c)>0x7f else 1 for c in k)
            if nb>it['maxc']*2: errs.append((i,f'용량 초과 {nb}>{it["maxc"]*2}바이트'))
    return errs
if __name__=='__main__':
    root=os.path.join(os.path.dirname(__file__),'..','trans')
    tot=0
    for n in sys.argv[1:]:
        src=json.load(open(f'{root}/src/{n}.json',encoding='utf-8'))
        p=f'{root}/ko/{n}.json'
        ko=json.load(open(p,encoding='utf-8')) if os.path.exists(p) else {}
        e=check(src,ko);tot+=len(e)
        for i,m in e: print(n,i,m)
    print('문제',tot,'건')
