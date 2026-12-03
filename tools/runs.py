from bc import *
from table import J
TEXTOPS={0xC8,0xC9,0xE3,0xC6,0xDF}
def is_text(buf,a,n):
    b=buf[a]
    return b<0xC4 or b in TEXTOPS
def runs(start,end):
    out,stop=disasm(d,start,end)
    res=[];cur=None
    for a,n in out:
        if isinstance(n,tuple):
            if cur: res.append(cur); cur=None
            continue
        if is_text(d,a,n):
            if cur and cur[1]==a: cur=[cur[0],a+n]
            else:
                if cur: res.append(cur)
                cur=[a,a+n]
        else:
            if cur: res.append(cur); cur=None
    if cur: res.append(cur)
    return res
def dec(a,e):
    s=[];i=a
    while i<e:
        b=d[i]
        if b<0xC0: s.append(J[b]); i+=1
        elif b<=0xC3: s.append(J[(b-0xC0)*256+d[i+1]]); i+=2
        elif b==0xC8: s.append('\n'); i+=1
        elif b==0xE3: s.append('{W}'); i+=1
        elif b==0xC6: s.append('{CLR}'); i+=1
        elif b==0xC9: s.append('{T%02X}'%d[i+1]); i+=2
        elif b==0xDF: s.append('{DF%02X}'%d[i+1]); i+=2
    return ''.join(s)
