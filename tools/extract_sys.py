import json
from table import J
d=open('../Wild Card (Japan).wsc','rb').read()
items=[]
i=0x1fea43
def decline(a):
    s=[];k=a
    while d[k] not in (0,0xC8):
        b=d[k]
        if b<0xC0: s.append(J[b]); k+=1
        elif b<=0xC3: s.append(J[(b-0xC0)*256+d[k+1]]); k+=2
        elif b in (0xC9,0xDF): s.append('{%02X%02X}'%(b,d[k+1])); k+=2
        elif b in (0xC5,0xC6,0xFF): s.append('{%02X}'%b); k+=1
        else: s.append(J[b]); k+=1
    return ''.join(s),k
while i<0x1ff005:
    if d[i] not in (0,0xC8):
        s,e=decline(i)
        items.append({'id':'F%06X'%i,'addr':i,'len':e-i,'jp':s,'ko':None})
        i=e
    i+=1
json.dump(items,open('src_sys1f.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(items))
for x in items: print(x['id'],x['len'],x['jp'])
