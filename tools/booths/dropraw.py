# dropraw.py: takes the rows listed by roundraw.py (totals of a counting round or of a page) out of the finished booth files
import re,pickle,os,shutil,numpy as np
B='work/';R=B+'booth/raw/';BK=B+'n75/bk_names/';os.makedirs(BK,exist_ok=True);J={}
for l in open(B+'n75/roundraw.log'):
    m=re.match(r'^(\w+) (.+?) (\d+) \[\((\d+), .*?, (\d+)\)\] 1$',l.strip())
    if m:J.setdefault(m[1],[]).append((m[2],int(m[3]),int(m[4]),int(m[5])))
for k,L in J.items():
    for p in (k+'l.pkl',k+'.pkl','bk3/'+k+'.pkl','pre/'+k+'.pkl'):
        if not os.path.exists(R+p):continue
        D=pickle.load(open(R+p,'rb'));c=0
        for nm,n,i,t in L:
            x=[r for r in D if r['n']==nm]
            if len(x)!=1:print(p,nm,'seats',len(x));continue
            x=x[0]
            if len(x['v'])!=n or int(np.sum(x['v'][i]))!=t:
                j=[q for q,v in enumerate(x['v']) if int(np.sum(v))==t and list(map(int,v))==list(map(int,x['v'][q]))]
                print(p,nm,'other rows',len(x['v']),n,len(j));continue
            for q in list(x):
                v=x[q]
                if q in('b','v','x','y','s') and hasattr(v,'__len__') and len(v)==n:x[q]=np.delete(v,i,0) if isinstance(v,np.ndarray) else type(v)(z for j,z in enumerate(v) if j!=i)
            assert len(x['v'])==len(x['b'])==n-1;c+=1
        if c:
            b=BK+p.replace('/','_')
            if not os.path.exists(b):shutil.copy(R+p,b)
            pickle.dump(D,open(R+p,'wb'))
        print(p,'rows out',c)
