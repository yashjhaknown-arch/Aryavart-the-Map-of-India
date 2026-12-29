# booths that stand twice in one seat: the same votes in every column (or, with the same booth number, in all but two) → twice.pkl
import pickle,glob,os,re,sys,collections,numpy as np
B='work/booth/raw/'
def twice(x):
    V=np.array(x['v'],int);s=V.sum(1);o=[];seen=collections.defaultdict(list);num=[re.sub(r'\D.*','',str(b[0]).strip()) for b in x['b']]
    for r in range(len(V)):
        if s[r]<100 or (V[r]>=15).sum()<2:continue
        k=tuple(V[r].tolist());hit=None
        for t in seen.get(('v',k),[]):hit=(t,'same votes')
        if hit is None and num[r]:
            for t in seen.get(('n',num[r]),[]):
                d=np.abs(V[t]-V[r])
                if (d>0).sum()<=2 and d.sum()<=max(6,.12*s[r]) :hit=(t,'same number')
        if hit:o.append((r,)+hit)
        seen[('v',k)].append(r);seen[('n',num[r])].append(r)
    return o,num
if __name__=='__main__':
    OUT={}
    for f in sorted(glob.glob(B+'*.pkl')):
        k=os.path.basename(f)[:-4]
        if not re.fullmatch(r'[a-z]{2}20\d\dv?',k):continue
        R=pickle.load(open(f,'rb'));c=collections.Counter();seg=[]
        for q,x in enumerate(R):
            if not len(x.get('v',[])):continue
            o,num=twice(x)
            if o:OUT[(k,q,x['n'])]=[t[0] for t in o];c['rows']+=len(o);c['same number']+=sum(num[a]==num[b] for a,b,_ in o);seg.append((len(o),x['n'],[(str(x['b'][a][0])[:8],str(x['b'][b][0])[:8]) for a,b,_ in o[:2]]))
        if c:seg.sort(reverse=True);print(k,dict(c),'seats',len(seg),seg[:3])
    pickle.dump(OUT,open(B+'twice.pkl','wb'),4)
