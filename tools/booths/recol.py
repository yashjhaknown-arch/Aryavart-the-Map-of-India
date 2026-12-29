# Puts the columns of finished tables under the right candidates, as mt_KEY.pkl has them now: recol.py KEY… [write]. A seat is touched only if exactly the same sums stand there in another order.
import pickle,sys,shutil,os,re,numpy as np
from rapidfuzz import fuzz
B='work/';NAME=dict(br15='br2015v',br20='br2020v',br25='br2025v',br10='br2010v',ml13='ml2013v',ml18='ml2018v',ml23='ml2023v',mz13v='mz2013v',mz18v='mz2018v',od19v='od2019v',pb17v='pb2017v',tn16v='tn2016v',tn21v='tn2021v',tn11v='tn2011v',rj18v='rj2018v',uk17v='uk2017v',wb16v='wb2016v',wb21v='wb2021v')
HAND={('tn21v',153):[('JAGAN.K','SABA.RAJENDRAN')]}
for k in [a for a in sys.argv[1:] if a!='write']:
    f=B+f'booth/raw/{NAME[k]}.pkl';R=pickle.load(open(f,'rb'));M=pickle.load(open(B+f'b14/mt_{k}.pkl','rb'));same=0;ch=[];odd=[]
    for x in R:
        n=int(x['n'].split('|')[1]);d=M.get(n)
        if not d or not d['map']:odd.append((n,'no map'));continue
        of=d['of'];low=lambda s:' '.join(re.sub('[^a-z0-9 ]',' ',s.lower()).split());V=np.array(x['v']);S=V.sum(0);ix={}
        for i,c in enumerate(x['c']):ix.setdefault(low(c[0]),[]).append(i)
        want={};bad=0;m=dict(d['map'])
        for a,b in HAND.get((k,n),[]):
            ja=next(j for j,c in m.items() if of[c][0]==a);jb=next(j for j,c in m.items() if of[c][0]==b);m[ja],m[jb]=m[jb],m[ja]
        for j,c in m.items():
            if of[c][0]=='Other candidates':continue
            i=ix.get(low(of[c][0]),[])
            if not i:
                q=max((fuzz.partial_ratio(low(of[c][0]),z),z) for z in ix)
                if q[0]>=85:i=ix[q[1]]
            if len(i)>1:# two candidates of one name: the party tells them apart
                same_n=[q for q in range(len(of)) if low(of[q][0])==low(of[c][0])];i=[i[same_n.index(c)]] if len(same_n)==len(i) else i
            if len(i)!=1:bad+=1;continue
            want[i[0]]=int(d['T'][j])
        if all(int(S[i])==w for i,w in want.items()):same+=1;continue
        if bad or sorted(want.values())!=sorted(int(S[i]) for i in want):odd.append((n,bad,round(float(S.sum()),0),sum(want.values())));continue
        new=V.copy();used=set()
        for i,w in sorted(want.items(),key=lambda t:-(int(S[t[0]])==t[1])):
            s=next(q for q in ([i] if int(S[i])==w else [])+list(want) if int(S[q])==w and q not in used);used.add(s);new[:,i]=V[:,s]
        t=S.sum();ch.append((n,x['n'].split('|')[0],[(x['c'][i][0][:16],int(S[i]),'→',int(new[:,i].sum())) for i in want if S[i]!=new[:,i].sum() and max(S[i],new[:,i].sum())>.04*t]));x['v']=new.tolist() if isinstance(x['v'],list) else new
    print('==',NAME[k],'seats',len(R),'unchanged',same,'corrected',len(ch),'bigger ones',sum(1 for c in ch if c[2]),'not comparable',len(odd),odd[:12])
    for c in ch:
        if c[2]:print('  ',*c)
    if 'write' in sys.argv and ch:
        b=B+f'booth/raw/bk2/{NAME[k]}_cols.pkl'
        if not os.path.exists(b):shutil.copy(f,b)
        pickle.dump(R,open(f,'wb'),4)
