# candv.py: the same table as cand.py for Lok Sabha 2009/2014 and all state elections (official votes per candidate with the postal ones) → raw/candv.pkl {key:{seat:{of,seg}}}
import json,pickle,re,sys,glob,os,collections,numpy as np
sys.path.insert(0,'work/b14')
import off,cv
from rapidfuzz import fuzz
B='work/booth/raw/';AP=json.load(open(B+'../acpoly.json'));LS={i:c for i,n,c,*_ in AP}
LS['wb-84'],LS['wb-85']=13,12
NM=dict(off._N);NM.update(cg='Chhattisgarh',an='Andaman_&_Nicobar_Islands',ch='Chandigarh',ld='Lakshadweep',uk='Uttarakhand')
low=lambda s:' '.join(re.sub('[^a-z0-9 ]',' ',str(s).lower()).split());OUT={};bad=collections.Counter()
for f in sorted(glob.glob(B+'*.pkl')):
    k=os.path.basename(f)[:-4];m=re.fullmatch(r'([a-z]{2})(20\d\d)(v?)',k)
    if not m or m[2] in('2019','2024') and not m[3]:continue
    st,y,v=m[1],int(m[2]),m[3];R=pickle.load(open(B+'pre/'+k+'.pkl','rb'))
    if not isinstance(R,list):continue
    D={}
    for q,x in enumerate(R):
        n=re.search(r'\|(\d+)$',str(x['n']));n=n and int(n[1])
        if not n or not len(x.get('v',[])):bad[k]+=1;continue
        if v:key=(('Andhra_Pradesh' if st in('ap','ts') and y<2014 else NM.get(st)),y,n+(119 if st=='ap' and y<2014 else 0),'0');o=off.AE.get(key);seat=n
        else:
            c=LS.get(f'{st}-{n}');seat=c
            if st in('ap','ts') and y<=2014:# Andhra before the division: seats 1 to 17 of the Lok Sabha are Telangana today
                o=next((off.GE.get(kk) for kk in((NM[st],y,c,'0'),('Andhra_Pradesh',y,c+(17 if st=='ap' else 0),'0')) if off.GE.get(kk) and max(fuzz.token_sort_ratio(low(off.GE[kk][0][0]),low(z[0])) for z in x['c'])>=80),None)
            else:o=off.GE.get((NM.get(st),y,c,'0'))
        if not o:bad[k]+=1;continue
        of=[(low(z[0]),z[1],int(z[2]),0) for z in o if z[1]!='NOTA' and low(z[0]) not in('nota','none of the above')];cs=[low(z[0]) for z in x['c']]
        if any('other candidates' in a for a in cs):bad[k+' no names']+=1;continue
        mp={};used=set();ns=[b[0] for b in of];tw={a for a in cs if cs.count(a)>1 or any(fuzz.token_set_ratio(a,b)>=88 for b in ns if b!=a and ns.count(b)>0) and sum(fuzz.token_set_ratio(a,b)>=88 for b in ns)>1}|{a for a in cs if ns.count(a)>1}
        for s,j,i in sorted(((fuzz.token_sort_ratio(a,b[0])+(.25*max(fuzz.ratio(low(x['c'][j][1]),low(cv.party(b[1]) or b[1])),fuzz.ratio(low(x['c'][j][1]),low(b[1]))) if a in tw else 0),j,i) for j,a in enumerate(cs) for i,b in enumerate(of)),reverse=True):
            if s<60 or j in mp or i in used:continue
            mp[j]=i;used.add(i)
        D.setdefault(seat,dict(of=of,seg=[]))['seg'].append((q,x['n'],0,mp,len(cs)-len(mp)))
    if D:OUT[k]=D
pickle.dump(OUT,open(B+'candv.pkl','wb'),4);print('sets',len(OUT),'left aside',dict(bad))
