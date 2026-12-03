import json
from table import J
d=open('../Wild Card (Japan).wsc','rb').read()
def dec00(a):
    s=[];i=a
    while d[i]!=0:
        b=d[i]
        if b<0xC0: s.append(J[b]); i+=1
        elif b<=0xC3: s.append(J[(b-0xC0)*256+d[i+1]]); i+=2
        elif b==0xC8: s.append('\n'); i+=1
        else: s.append('{%02X}'%b); i+=1
    return ''.join(s),i
ptrs=[(k,d[k]|d[k+1]<<8) for k in range(0x1970d1,0x197815,2)]
tg=sorted(set(p for _,p in ptrs))
items=[]
ends=set()
for t in tg:
    s,e=dec00(0x190000+t)
    items.append({'id':'D%04X'%t,'addr':0x190000+t,'len':e-(0x190000+t),'jp':s,'ko':None})
# overlap check
spans=sorted((it['addr'],it['addr']+it['len']) for it in items)
ov=[(hex(a),hex(b)) for (a,b),(c,_) in zip(spans,spans[1:]) if c<=b]
print(len(ptrs),len(items),'overlaps',ov[:10])
print('range',hex(spans[0][0]),hex(spans[-1][1]))
json.dump(items,open('src_data19.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
odd=[it for it in items if '{' in it['jp']]
print(len(odd)); 
for it in odd[:10]: print(it['id'],it['jp'])
