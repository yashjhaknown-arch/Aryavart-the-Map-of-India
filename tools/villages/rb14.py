# new keys, town elections with new places -> out/key13.pkl , out/towns13.pkl ; checks that no place is lost or doubled
import pickle,glob,os,collections,json,gzip
B='.';K=pickle.load(open(B+'/out/key.pkl','rb'));N={}
for f in glob.glob(B+'/out/key13/*.pkl'):N[os.path.basename(f)[:-4]]=pickle.load(open(f,'rb'))[1]
K13={s:N.get(s,K[s]) for s in K};a=collections.Counter(q for tv,_ in K.values() for q in tv);b=collections.Counter(q for tv,_ in K13.values() for q in tv);print('files',len(N),'places',sum(a.values()),sum(b.values()),'lost',[(q,n-b[q]) for q,n in a.items() if b[q]<n][:12],'more',[(q,n-a[q]) for q,n in b.items() if n>a[q]][:12])
MV=pickle.load(open(B+'/out12/moves.pkl','rb'));at={s:{q:i for i,q in reversed(list(enumerate(tv)))} for s,(tv,_) in K13.items()};bad=[(q,x,y) for q,x,y in MV if q in at[x] and a[q]==1 or q not in at[y]];print('moves',len(MV),'not carried out',len(bad),bad[:5])
pickle.dump(K13,open(B+'/out/key13.pkl','wb'));to={(x,q):y for q,x,y in MV};T=pickle.load(open(B+'/out/towns.pkl','rb'));T2=collections.defaultdict(list);rd=lambda p,s:json.loads(gzip.open(f'{B}/out/{p}/{s}.gz').read())['d'];mv=[];gone=[];US={}
def us(s):
    if s not in US:US[s]=rd('w13',s)['u']
    return US[s]
for s,L in T.items():
    od=rd('w',s)['u'] if any(e['ty']=='u' for e in L) else None
    for e in L:
        e=dict(e)
        if e['ty']=='u':
            r=od[e['i']];q=K[s][0][r['t']] if r.get('t') is not None and r['t']>=0 else None;t=to.get((s,q),s);k=[i for i,x in enumerate(us(t)) if x['n']==r['n'] and x['k']==r['k'] and x.get('m')==r.get('m')]
            if len(k)<1:gone.append((s,e['n']));continue
            e['i']=k[0]
        else:
            q=K[s][0][e['i']];t=to.get((s,q),s)
            if q not in at[t]:gone.append((s,e['n'],q));continue
            e['i']=at[t][q]
        T2[t].append(e)
        if t!=s:mv.append((e['n'],s,t))
pickle.dump(dict(T2),open(B+'/out/towns13.pkl','wb'));print('town elections',sum(map(len,T.values())),sum(map(len,T2.values())),'moved',mv,'gone',gone)
