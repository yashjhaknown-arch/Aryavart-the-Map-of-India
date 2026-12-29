# swapnames.py RAWKEY SEAT 'first name' 'second name': two candidates change columns in every copy of a finished booth file
import pickle,os,shutil,re,sys,numpy as np
B='work/';R=B+'booth/raw/';BK=B+'n75/bk_names/';n=lambda s:re.sub('[^a-z]','',s.lower());k,a,p,q=sys.argv[1:5]
for f in(k+'.pkl',k+'l.pkl','bk3/'+k+'.pkl','pre/'+k+'.pkl'):
    if not os.path.exists(R+f):continue
    X=pickle.load(open(R+f,'rb'));x=[z for z in X if z['n'].split('|')[-1]==a][0];C=list(x['c']);i=[j for j,c in enumerate(C) if n(c[0]).startswith(n(p))];h=[j for j,c in enumerate(C) if n(c[0]).startswith(n(q))]
    if len(i)!=1 or len(h)!=1:print(f,a,'names',len(i),len(h),[c[0] for c in C]);continue
    C[i[0]],C[h[0]]=C[h[0]],C[i[0]];x['c']=type(x['c'])(C);b=BK+f.replace('/','_')
    if not os.path.exists(b):shutil.copy(R+f,b)
    pickle.dump(X,open(R+f,'wb'))
    if f==k+'l.pkl':print(k,a,[(c[0][:18],int(s)) for c,s in zip(C,np.asarray(x['v']).sum(0))][:5])
