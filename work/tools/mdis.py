import sys,capstone
D=open('extract/SLPM_657.97','rb').read();B=0xfff80
md=capstone.Cs(capstone.CS_ARCH_MIPS,capstone.CS_MODE_MIPS64|capstone.CS_MODE_LITTLE_ENDIAN)
def dis(va,n):
    for i in range(n):
        a=va+4*i;w=D[a-B:a-B+4];ins=list(md.disasm(w,a))
        print('%08x: %s'%(a,(ins[0].mnemonic+' '+ins[0].op_str) if ins else '.word '+w[::-1].hex()))
if __name__=='__main__': dis(int(sys.argv[1],16),int(sys.argv[2]))
