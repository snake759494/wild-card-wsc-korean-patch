import capstone,sys
d=open(sys.argv[1],'rb').read()
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_16)
a,b=int(sys.argv[2],16),int(sys.argv[3],16)
i=a
while i<b:
    for x in md.disasm(d[i:b],i&0xffff):
        print('%04X %-12s %s %s'%(x.address,x.bytes.hex(),x.mnemonic,x.op_str)); i+=x.size
    if i<b: print('?? %02x'%d[i]); i+=1
