# lines that are not booths (postal ballot papers, counting rounds, empty ones) at the end of a sheet go out: dropend.py KEY…
import sys,re,pickle;S='work/b14/'
for k in sys.argv[1:]:
    P=pickle.load(open(S+f'par_{k}.pkl','rb'));n=0
    for a,d in P.items():
        if not d or not d.get('B'):continue
        B=d['B'];o=[]
        for i,b in enumerate(B):
            if b.get('ps') is None and i>=len(B)-3 and (b['t']<20 or re.search(r'ballot|paper|round|n\.a|votes|b\. ?p|postal|d at',(b.get('lab') or ''),re.I)):d['T'].append(b['v']);n+=1;continue
            o.append(b)
        d['B']=o
    pickle.dump(P,open(S+f'par_{k}.pkl','wb'),4);print(k,'taken out',n,'booths',sum(len(d['B']) for d in P.values() if d))
