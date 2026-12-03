import json
from table import J
d=open('../Wild Card (Japan).wsc','rb').read()
def rec(a):
    out=[]
    for g in range(2):
        f=d[a+g*5]
        for i in range(4):
            c=d[a+g*5+1+i]
            out.append(((f>>(2*i))&3)*256+c)
    return out
items=[]
for base,n,tag in ((0x19C924,930,'C'),(0x19ED78,57,'E')):
    for k in range(n):
        a=base+k*10
        gl=rec(a)
        s=''.join(J[g] for g in gl).rstrip(' ')
        if s.strip()=='' : continue
        items.append({'id':'%s%04d'%(tag,k),'addr':a,'jp':s,'ko':None})
json.dump(items,open('src_names2.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(items))
