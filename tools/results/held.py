# small file for the years ruler: who won each of today's seats, election by election since 1972, and the real make-up of every Lok Sabha
import json,sys,collections,pickle,os
B='.';sys.path.insert(0,B);import pk
H=json.load(open(B+'/out12/held.json'))
from fam import fam
cnt=collections.Counter();out={}
for l in('ac','ls'):
    for i,E in H[l].items():
        st,no=i.replace('-ls-','-').rsplit('-',1);r=[]
        for y,p,era,by,m,nm in E:
            if y<1971:continue
            q=fam(p,y,st)
            if r and r[-1][0]==y:r[-1]=(y,q)              # two results in one year: the later one counts
            else:r.append((y,q))
        out.setdefault(l,{}).setdefault(st,[]).append((int(no),r))
        for y,q in r:cnt[q]+=1
W=json.load(open(B+'/out12/old/won.json'))
for l in W:
    for st in W[l]:
        for no,h in W[l][st]:
            for y,q in h:cnt[q]+=1
P=[p for p,_ in cnt.most_common()];ix={p:i for i,p in enumerate(P)}
o={'p':P,**{l:{st:[[no]+[v for y,q in r for v in(y-1900,ix[q])] for no,r in sorted(L)] for st,L in S.items()} for l,S in out.items()}}
o.update({l:{st:[[no]+[v for y,q in h for v in(y-1900,ix[q])] for no,h in L] for st,L in S.items()} for l,S in W.items()})
pk.save('./site/data/held.json',o);print(len(P),os.path.getsize('./site/data/held.json'),o['ac']['dl'][0],o['ls']['up'][0])
# the Houses as elected
CON=pickle.load(open(B+'/out/conp.pkl','rb'));Y=collections.defaultdict(collections.Counter);seen=collections.Counter()
for c in CON:
    if c['by']:continue
    y={1985:1984,1992:1991}.get(c['y'],c['y'])
    for a,p,v in c['c'][:c['s']]:Y[y][fam(p,c['y'])]+=1
for y in sorted(Y):print(y,sum(Y[y].values()),Y[y].most_common(9))
pickle.dump({y:dict(v) for y,v in Y.items()},open(B+'/out12/houses.pkl','wb'))
