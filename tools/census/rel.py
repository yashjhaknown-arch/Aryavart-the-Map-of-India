# religion: the seat figures on the site against the census's district counts
import csv,json,sys,collections as C
B='./'
R=list(csv.DictReader(open(B+'dl17/nishusharma1608_India-Census-2011-Analysis_master_india-districts-census-2011.csv',encoding='utf8')))
print(len(R),[k for k in R[0] if any(x in k for x in('Hindu','Musl','Chris','Sikh','Budd','Jain','Relig'))]);K=['Hindus','Muslims','Christians','Sikhs','Buddhists','Jains']
ot=[k for k in R[0] if 'Relig' in k];S=C.Counter()
for r in R:
    for k in K+ot+['Population']:S[k]+=int(r[k])
print(dict(S))
D={(r['State name'].strip().title(),r['District name'].strip()):[100*int(r[k])/int(r['Population']) for k in K]+[100*sum(int(r[k]) for k in ot)/int(r['Population'])] for r in R}
print([k for k in D if k[0].startswith('Uttar P')][:12]);print({k:[round(x,1) for x in v] for k,v in D.items() if k[1] in('Baghpat','Srikakulam','Muzaffarnagar','Meerut')})
json.dump({'|'.join(k):v for k,v in D.items()},open(B+'au/rel_d.json','w'))
