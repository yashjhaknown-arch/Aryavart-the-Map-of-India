# results of skall.py → pair_KEY.pkl: old and new rows together, with the number of each booth: skmerge.py KEY RAW[,RAW] [write]
import sys,pickle,glob,os,collections,re
B='work/b14/';K,raws=sys.argv[1:3];wr=len(sys.argv)>3
R={}
for f in glob.glob(B+f'sk_{K}_*.pkl'):R.update(pickle.load(open(f,'rb')))
P=pickle.load(open(B+f'par_{K}.pkl','rb'));pf=B+f'pair_{K}.pkl';Q=pickle.load(open(pf,'rb')) if os.path.exists(pf) else {}
use={}
for r in raws.split(','):
    for x in pickle.load(open(B+f'../booth/raw/{r}.pkl','rb')):n=int(x['n'].split('|')[1]);use[n+119 if r[:2]=='ap' else n]=(len(x['b']),int(sum(map(sum,x['v']))))
def nums(O,C):# number of the booth for every row
    z=[r.get('z') for r in O]
    if sum(x is not None for x in z)<.6*len(O):
        z=[None]*len(O)
        if C and C[0][0]>=.3*len(O):c=C[0][1];z=[r['h'][c] if c<len(r['h']) else None for r in O]
    return z
def fill(O):# a row between two numbered rows
    for i in range(1,len(O)-1):
        a,b=O[i-1]['ps'],O[i+1]['ps']
        if O[i]['ps'] is None and a and b and b-a==2:O[i]['ps']=a+1
def entry(O,W,pages):return dict(B=O,T=[],bad=[],k=W,SH=[(W+6,1,W+1,W+1)],pages=pages)
def clean(r,ps):return dict(p=r['p'],y=r['y'],h=[ps] if ps else [],v=r['v'],t=r['t'],e=r['e'],ps=ps,fix=0,lab='',x0=0)
new={};special=set()
if K=='au14':
    # Amalapuram: one table for all seven segments; every page is in the files of both segments that share it
    S={};bad=0
    for n in range(161,168):
        W,O,st,C=R[n]
        for r in O:
            if len(r['h'])<2 or r['h'][0] is None or r['t']>2600:continue
            s=r['h'][0]
            if s in S and S[s]['v']!=r['v']:bad+=1
            S.setdefault(s,r)
    L=sorted(S);seg=[[]];last=0
    for s in L:
        p=S[s]['h'][1]
        if p is not None and p<last-60:seg.append([])
        if p is not None:last=p
        seg[-1].append((s,p))
    print('Amalapuram rows',len(L),'of',max(L),'unlike',bad,[(g[0],g[-1],len(g)) for g in seg])
    if len(seg)==7:
        for i,g in enumerate(seg):
            O=[clean(S[s],p) for s,p in g];fill(O);new[161+i]=entry(O,14,7);special.add(161+i)
    # file 217 holds Narasaraopet (its name is on the sheet) and Sattenapalle; the file named 216 is a second copy of Chilakaluripet
    W,O,st,C=R[217]
    for n,lo,hi in((216,0,10),(217,11,18)):
        u=set();N=[]
        for r in O:
            if not lo<=r['p']<=hi or r['t']>2600:continue
            p=next((x for x in reversed(r['h']) if x),None);k=(p,tuple(r['v']))
            if k in u:continue
            u.add(k);N.append(clean(r,p))
        N.sort(key=lambda r:r['ps'] or 9999);new[n]=entry(N,W,9);special.add(n);s=[r['ps'] for r in N if r['ps']];print(n,'booths',len(N),'votes',sum(r['t'] for r in N),'highest',max(s),'twice',len(s)-len(set(s)),'missing',[x for x in range(1,max(s)) if x not in s][:14])
for n,(W,O,st,C) in sorted(R.items()):
    if n in special or (K=='au14' and n in(217,236)) or len(O)<30:continue
    z=nums(O,C);u=set();N=[]
    for r,p in zip(O,z):
        k=(p,tuple(r['v']))
        if k in u or r['t']>2600:continue
        u.add(k);N.append(clean(r,p))
    o=P.get(n);old=o['B'] if o and o.get('B') and o['k']==W else [];V=collections.defaultdict(list)
    for r in old:V[tuple(r['v'])].append(r)
    for r in N:
        q=V.get(tuple(r['v']))
        if q and r['ps'] is None and len(q)==1:r['ps']=q[0].get('ps')
        if q and any(x for x in q[0].get('lab') or ''):r['lab']=q[0]['lab']
    fill(N);have={tuple(r['v']) for r in N};add=[dict(r) for r in old if tuple(r['v']) not in have];no=sum(r['ps'] is None for r in N)
    a=use.get(n,(0,0));m=len(N)+len(add)
    if m<=a[0]*1.02+1:continue
    A=N+add
    if no<.1*len(N):A.sort(key=lambda r:r['ps'] if r['ps'] is not None else 9999)
    s=[r['ps'] for r in A if r['ps'] is not None];tw=len(s)-len(set(s))
    print(('ap%d'%(n-119) if n>119 else 'ts%d'%n),'used',a,'→',(m,sum(r['t'] for r in A)),'only old',len(add),'no number',m-len(s),'highest',max(s) if s else None,'twice',tw)
    new[n]=entry(A,W,len(st))
if wr:
    Q.update(new);pickle.dump(Q,open(pf,'wb'),4);print('written',len(new))
