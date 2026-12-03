import json,re
from runs import *
def targets_in(start,end,bank):
    out,stop=disasm(d,start,end)
    T=set()
    for a,n in out:
        if isinstance(n,tuple):
            # table entries
            for k in range(a,a+n[1],2): T.add(bank*0x10000+(d[k]|d[k+1]<<8))
            continue
        b=d[a]
        if b in (0xC4,0xCB): T.add(bank*0x10000+(d[a+1]|d[a+2]<<8))
        elif b==0xCC: T.add(bank*0x10000+(d[a+3]|d[a+4]<<8))
        elif b==0xF0 and d[a+1]==0x13: T.add(bank*0x10000+(d[a+4]|d[a+5]<<8))
        elif b==0xF0 and d[a+1]==0x11: T.add(bank*0x10000+(d[a+3]|d[a+4]<<8))
        elif b==0xF0 and d[a+1]==0x20: T.add(bank*0x10000+(d[a+2]|d[a+3]<<8))
    return T
def far_targets():
    T=set()
    for i in range(1,len(d)-4):
        if d[i-1]==0xE4 and d[i+3]==0 and d[i+2]>=0xE0:
            T.add((d[i+2]&0x1F)*0x10000+(d[i]|d[i+1]<<8))
    return T
def split_runs(R,T):
    out=[]
    for a,e in R:
        cuts=sorted(t for t in T if a<t<e)
        pts=[a]+cuts+[e]
        for x,y in zip(pts,pts[1:]): out.append((x,y))
    return out
def maxline(s):
    m=0
    for page in s.replace('{CLR}','{W}').split('{W}'):
        for line in page.split('\n'):
            m=max(m,len(re.sub(r'\{T..\}|\{DF..\}','',line)))
    return m
if __name__=='__main__':
    T=targets_in(0x1912fb,0x1970d1,0x19)|far_targets()
    R=runs(0x1912fb,0x1970d1)
    R=[r for r in R if any(d[i]<0xC4 for i in range(r[0],r[1]))]
    R=split_runs(R,T)
    items=[]
    for a,e in R:
        s=dec(a,e)
        items.append({'id':'S%06X'%a,'addr':a,'len':e-a,'w':min(17,maxline(s)) if maxline(s)<=17 else 17,'jp':s,'ko':None})
    json.dump(items,open('src_script19.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(len(items))
