# one seat of a read set beside the official result: cmp.py KEY seat,seat
import sys,pickle,numpy as np,collections;sys.path.insert(0,'work/b14')
import off
from mt import STN,D
k=sys.argv[1];st,yy=k[:2],int('20'+k[2:4]);P=pickle.load(open(D+f'par_{k}.pkl','rb'))
for n in map(int,sys.argv[2].split(',')):
    o=off.AE.get((STN[st],yy,n,'0'));d=P[n];print('##',n,d['SH'],'booths',len(d['B']),'bad',len(d['bad']),'official',[(c[0][:16],c[1],c[2]) for c in o or []][:9])
    g=collections.defaultdict(list)
    for b in d['B']:g[b['p']].append(b)
    for p,B in sorted(g.items()):print('   page',p,'n',len(B),'numbers',[b.get('ps') for b in B][:3],'..',B[-1].get('ps'),'sum',np.array([b['v'] for b in B]).sum(0).tolist(),'extras',np.array([b['e'] for b in B if len(b['e'])==len(B[0]['e'])]).sum(0).tolist())
    for t in d['T'][:3]:print('   total row',t['h'],t['v'])
