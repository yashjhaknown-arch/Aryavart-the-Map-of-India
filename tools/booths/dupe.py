# two seats of one election with the same booths: one of them has the wrong sheet
import pickle,glob,re,os,collections,sys
B='work/booth/raw/';F=sorted(f for f in glob.glob(B+'*.pkl') if re.fullmatch(r'[a-z]{2}20\d\dv?',os.path.basename(f)[:-4]));a,b=map(int,sys.argv[1].split('/'))
for f in F[a::b]:
    k=os.path.basename(f)[:-4]
    try:R=pickle.load(open(f,'rb'))
    except Exception:continue
    if not isinstance(R,list) or not R or 'v' not in R[0]:continue
    M=collections.defaultdict(set);n={}
    for x in R:
        n[x['n']]=len(x['b'])
        for v in x['v']:
            t=tuple(int(q) for q in v)
            if sum(t)>150 and sum(q>5 for q in t)>1:M[t].add(x['n'])
    P=collections.Counter()
    for s in M.values():
        if len(s)>1:
            s=sorted(s)
            for i in range(len(s)):
                for j in range(i):P[(s[j],s[i])]+=1
    h=[(p,c,n[p[0]],n[p[1]]) for p,c in P.most_common(6) if c>8]
    if h:print(k,h)
