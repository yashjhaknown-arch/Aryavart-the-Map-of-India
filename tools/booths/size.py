# every election of one set of raw tables: seats with totals only, and two seats whose booths have the same sizes: size.py PART/PARTS
import pickle,glob,re,os,sys,json,collections,numpy as np
B='work/booth/raw/';a,b=map(int,sys.argv[1].split('/'))
F=sorted(f for f in glob.glob(B+'*.pkl') if re.fullmatch(r'[a-z]{2}20\d\dv?',os.path.basename(f)[:-4]))
for f in F[a::b]:
    k=os.path.basename(f)[:-4];R=pickle.load(open(f,'rb'))
    if not isinstance(R,list) or not R or 'v' not in R[0]:continue
    D=[]
    for x in R:
        V=np.array(x['v'],float)
        if V.ndim<2 or not len(V):print(k,x['n'],'no votes');continue
        t=V.sum(1);s=V.sum(0)
        if t.sum()<=0:continue
        top=s.max()/s.sum();w=(V.max(1)[t>60]/t[t>60]).mean() if (t>60).any() else 0
        if V.shape[1]<3 or top>.93:print(k,x['n'],len(V),'columns',V.shape[1],'first has',round(float(top),2),str([c[1] for c in x['c']][:3])[:90] if isinstance(x['c'],list) else '')
        N={}
        for i,q in enumerate(x['b']):
            if t[i]>60:N.setdefault(str(q[0]),np.log(t[i]))
        D.append((x['n'],N,np.log(np.maximum(t,1)),t>60))
    # booths of the same number with the same size in two seats: 250 columns of numbers at once
    M=np.full((len(D),420),np.nan)
    for i,(n,N,_,_) in enumerate(D):
        for q,v in N.items():
            if q.isdigit() and int(q)<420:M[i,int(q)]=v
    for i in range(len(D)):
        d=np.abs(M[i]-M[:i]);ok=~np.isnan(d);n=ok.sum(1);h=((d<.035)&ok).sum(1)
        for j in np.where((n>=30)&(h>.45*np.maximum(n,1)))[0]:print(k,D[j][0],'~',D[i][0],int(h[j]),'of',int(n[j]))
