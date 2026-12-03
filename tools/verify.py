import sys
sys.path.insert(0,'.')
import bc
orig=open('../Wild Card (Japan).wsc','rb').read()
new=open(sys.argv[1] if len(sys.argv)>1 else '../tools/test.wsc','rb').read()
TEXT={0xC8,0xC9,0xE3,0xC6,0xDF}
def is_text(b): return b<0xC4 or b in TEXT
def instrs(buf,start,end):
    bc.d=buf
    out,stop=bc.disasm(buf,start,end)
    return out,stop
bad=0
for (s,e) in ((0x1912fb,0x1970d1),(0x1a8300,0x1ad880)):
    o,_=instrs(orig,s,e)
    onon={a:orig[a:a+n] for a,n in o if isinstance(n,int) and not is_text(orig[a])}
    tables=[(a,n[1]) for a,n in o if isinstance(n,tuple)]
    # walk new from each original non-text instr: it must still exist identically
    for a,bs in onon.items():
        if not 0x1a9d33<=a<0x1a9e41 and new[a:a+len(bs)]!=bs:
            bad+=1
            if bad<10: print('changed instr',hex(a),bs.hex(),new[a:a+len(bs)].hex())
    for a,l in tables:
        if new[a:a+l]!=orig[a:a+l]: bad+=1; print('table changed',hex(a))
    # parse new linearly and ensure sync at every original non-text instr
    n2,stop=instrs(new,s,e)
    starts={a for a,n in n2}
    miss=[a for a in onon if a not in starts and a>=s]
    if miss: print('desync at',[hex(x) for x in miss[:10]], len(miss)); bad+=len(miss)
# check E4 trampolines
cnt=0
for a in range(0x190000,0x1b0000):
    if new[a]==0xE4 and new[a+3]==0xFE and new[a+4]==0 and orig[a:a+5]!=new[a:a+5]:
        t=0x1E0000+(new[a+1]|new[a+2]<<8)
        i=t
        while True:
            b=new[i]
            if b==0xC7: break
            if b<0xC0 or b in (0xC8,0xE3,0xC6): i+=1
            elif b<=0xC3 or b in (0xC9,0xDF): i+=2
            else: print('bad tail byte',hex(t),hex(i),hex(b)); bad+=1; break
            if i-t>2000: print('runaway',hex(t)); bad+=1; break
        cnt+=1
print('trampolines',cnt,'problems',bad)
