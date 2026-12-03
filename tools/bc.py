d=open('../Wild Card (Japan).wsc','rb').read()
L1=d[0x1fe381:0x1fe381+64]; L2=d[0x1fe3c1:0x1fe3c1+256]
def ilen(buf,i):
    b=buf[i]
    if b<0xC0: return 1
    if b==0xF0:
        n=L2[buf[i+1]]
        return n if n else None
    n=L1[b-0xC0]
    if n==0: return None
    if b==0xDE: return 3+buf[i+2]
    return n
def disasm(buf,start,end):
    """linear; returns list of (addr,len) or raises at invalid"""
    i=start; out=[]
    while i<end:
        n=ilen(buf,i)
        if n is None: return out,i
        tg2=(buf[i+3]|buf[i+4]<<8) if buf[i+1]==0x11 else (buf[i+2]|buf[i+3]<<8)
        if buf[i]==0xF0 and buf[i+1] in (0x11,0x20) and 0<((i&~0xFFFF)+tg2)-(i+n)<0x400:
            tgt=tg2
            base=i&~0xFFFF
            out.append((i,n)); 
            tabstart=i+n; tabend=base+tgt
            out.append((tabstart,('TABLE',tabend-tabstart)))
            i=tabend; continue
        out.append((i,n)); i+=n
    return out,i
