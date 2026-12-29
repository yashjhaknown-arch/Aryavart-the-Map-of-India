import sys;sys.path.insert(0,'work/ocr')
import sheets,pickle
for k in sys.argv[1:]:
    p=sheets.B+f'par_{k}.pkl';P=pickle.load(open(p,'rb'))
    z=sum(len(d['B']) for d in P.values())
    for n,d in P.items():sheets.twice(d);sheets.tail(d);sheets.number(d,n)
    print(k,'booths',z,'→',sum(len(d['B']) for d in P.values()))
    pickle.dump(P,open(p,'wb'),4);print(k,'without number',sum(d.get('nn',0) for d in P.values()),{n:[b.get('ps') for b in d['B'][:3]] for n,d in list(P.items())[:3]})
