# polling stations (Election Commission, April 2017) -> seat id and point; how many lie inside the outline we draw for their seat
import csv,sys,re,pickle,json,collections,numpy as np,shapely
from shapely import STRtree
B='./';S={'S01':'ap','S02':'ar','S03':'as','S04':'br','S05':'ga','S06':'gj','S07':'hr','S08':'hp','S09':'jk','S10':'ka','S11':'kl','S12':'mp','S13':'mh','S14':'mn','S15':'ml','S16':'mz','S17':'nl','S18':'od','S19':'pb','S20':'rj','S21':'sk','S22':'tn','S23':'tr','S24':'up','S25':'wb','S26':'cg','S27':'jh','S28':'uk','S29':'ts','U05':'dl','U07':'py','U01':'an','U02':'ch','U03':'dn','U04':'dd','U06':'ld'}
R=[];bad=collections.Counter();csv.field_size_limit(10**7)
with open(sys.argv[1],encoding='utf8',errors='replace') as f:
    r=csv.reader(f);h=next(r);print(h)
    for a in r:
        m=re.search(r'S=([SU]\d\d)&A=(\d+)&P=(\d+)',a[-1]) if a else None
        if not m or m[1] not in S:bad['no code']+=1;continue
        try:la,lo=float(a[3]),float(a[4])
        except:bad['no point']+=1;continue
        if 67<la<98 and 6<lo<38:la,lo=lo,la
        if not(6<la<38 and 67<lo<98):bad['outside India']+=1;continue
        R.append((S[m[1]],int(m[2]),int(m[3]),lo,la,a[2],a[6]))
print(len(R),bad,collections.Counter(r[0] for r in R).most_common())
pickle.dump(R,open(B+'out12/ps.pkl','wb'))
