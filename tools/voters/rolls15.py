# official totals of the final rolls by state, from the reports named in src15 -> rolls15.json
import json
S='./';d=json.load(open(S+'bak14b/data/rolls.json'));O=d['of']
F='21 February 2026'
for c,n,t in(('br',74200000,'30 September 2025'),('gj',44030725,'17 February 2026'),('mp',53981065,F),('rj',51519929,F),('cg',18730914,F),('kl',26953644,F),('ga',1057566,F),('an',258040,F),
  ('py',944211,'14 February 2026'),('ld',57607,'14 February 2026'),('tn',56707380,'23 February 2026'),('up',133984792,'10 April 2026'),('od',31632754,'21 September 2026'),
  ('mn',1960620,'6 September 2026'),('sk',418467,'6 September 2026'),('mz',835869,'6 September 2026'),('ar',696026,'22 September 2026'),('ch',460209,'22 September 2026'),
  ('uk',7158949,'3 October 2026'),('pb',20100727,'12 October 2026'),('ml',2183963,'26 October 2026'),('ka',45500011,'27 October 2026')):O[c]=[n,t]
O['wb']=[36077171+32213798,'April 2026','At the election']      # the two days of polling, from the state's chief electoral officer
json.dump(d,open(S+'rolls15.json','w'),separators=(',',':'),ensure_ascii=False)
# how far the project's own count is from it
N=0
for c,v in O.items():
    s=d['s'][c];k=s['k'];x=sum(s['v'][i*len(k)+k.index(3)] for i in range(s['n'])) if 3 in k else 0
    print(c,v[0],f"{100*(x/v[0]-1):+.2f}%" if x else 'draft only',end='; ')
print()
