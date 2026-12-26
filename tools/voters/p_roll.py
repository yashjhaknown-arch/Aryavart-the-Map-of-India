# final rolls by seat for Andhra Pradesh and Telangana, seat by seat where known (from fin.py) -> site/data/rolls.json; bak10/rolls.json is the file as vr3 left it
import json
B='./';SITE='./site/'
import sys;sys.path.insert(0,B)
import fin
r=json.load(open(B+'bak10/rolls.json'));r['of']['ts']=[27018911,'22 December 2026']
for c in('ap','ts'):
    x=r['s'][c];assert x['k']==[1,2];f=fin.table(c);v=[];rest=r['of'][c][0]-sum(f.values());d=0
    for n in range(1,x['n']+1):
        a,b=x['v'][2*n-2:2*n];v+=[a,b,f.get(n,0)];d+=0 if n in f else b
    x.update(k=[1,2,3],v=v,e=3,yr=[2026,2026],dm=round(rest/d,4))     # dm: seats without a printed total; the state total less the known seats, over their draft
json.dump(r,open(SITE+'data/rolls.json','w'),separators=(',',':'))
print({c:(sum(1 for i in range(2,len(r['s'][c]['v']),3) if r['s'][c]['v'][i]),r['s'][c]['n'],r['s'][c]['dm']) for c in('ap','ts')})
