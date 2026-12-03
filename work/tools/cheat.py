"""현재 상태 저장 -> 사람(플래그0)은 4만G, 나머지는 -5000G -> 다시 불러오기"""
import sys,os,struct,shutil;sys.path.insert(0,os.path.dirname(__file__));import emu
p=emu.savestate();shutil.copy(p,'extract/cur.p2s')
m=emu.eemem('extract/cur.p2s');b=0xc037c0;st=0x900
money=[struct.unpack_from('<i',m,b+st*k)[0] for k in range(4)];flags=[m[b+st*k+0x4de] for k in range(4)]
print(money,flags)
pt=[]
for k in range(4):
    pt.append((b+st*k,struct.pack('<i',40000 if flags[k]==0 else -5000)))
emu.write_state('extract/cur.p2s',p,pt)
emu.loadstate(4)
