# is a set of booth places right? neighbours on the map (that are not neighbours in the list) should vote alike: cohere.py setA setB
import pickle,numpy as np,sys
from scipy.spatial import cKDTree
def sc(f):
    o=[]
    for x in pickle.load(open(f,'rb')):
        X=np.column_stack([np.array(x['x'],float)*.93,np.array(x['y'],float)]);V=np.asarray(x['v'],float);t=V.sum(1);ok=(X[:,0]==X[:,0])&(t>50)
        if ok.sum()<60:continue
        j=np.argsort(-V.sum(0))[:3];S=V[:,j]/np.maximum(t,1)[:,None];i=np.where(ok)[0];T=cKDTree(X[i]);d,n=T.query(X[i],k=min(14,len(i)));r=[]
        for a in range(len(i)):
            q=[b for b in n[a] if abs(i[b]-i[a])>4][:3]
            if q:r.append(np.abs(S[i[q]]-S[i[a]]).mean())
        rnd=np.abs(S[i][np.random.default_rng(1).permutation(len(i))]-S[i]).mean();o.append((np.mean(r)/rnd,len(i)))
    o=np.array(o);return round(float((o[:,0]*o[:,1]).sum()/o[:,1].sum()),4),len(o)
for f in sys.argv[1:]:print(f,'old',sc(f'raw/old/{f}l.pkl'),'new',sc(f'raw/{f}l.pkl'),flush=True)
