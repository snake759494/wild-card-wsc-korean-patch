import json
from runs import *
from extract_script import targets_in, far_targets, split_runs, maxline
from extract_data import dec00
# bank 1A runs within script area
R=[]
i=0x1a8300
while i<0x1ad880:
    out,stop=disasm(d,i,0x1ad880)
    if out: R+=runs(i,stop)
    i=stop+1
R=[r for r in R if any(d[k]<0xC4 for k in range(r[0],r[1]))]
T=targets_in(0x1a8300,0x1ad880,0x1a)|far_targets()
R=split_runs(R,T)
items=[]
for a,e in R:
    s=dec(a,e)
    items.append({'id':'A%06X'%a,'addr':a,'len':e-a,'w':min(17,maxline(s)) if maxline(s)<=17 else 17,'jp':s,'ko':None})
json.dump(items,open('src_script1a.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('1a',len(items))
