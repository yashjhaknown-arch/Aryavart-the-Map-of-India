# columns in which most booths have one and the same number (the candidate's own serial number instead of votes)
import pickle,glob,os,re,sys,collections,numpy as np
B='work/booth/raw/'
def const(V,least=.3):
    o=[]
    if len(V)<30:return o
    for j in range(V.shape[1]):
        u,c=np.unique(V[:,j],return_counts=True);k=int(c.argmax())
        if u[k]>=3 and c[k]>=least*len(V) and c[k]>2.5*(np.sort(c)[-2] if len(c)>1 else 0):o.append((j,int(u[k]),round(float(c[k]/len(V)),2)))
    return o
if __name__=='__main__':
    n=0
    for f in sorted(glob.glob(B+'pre/*.pkl')):
        k=os.path.basename(f)[:-4];z=[]
        for q,x in enumerate(pickle.load(open(f,'rb'))):
            if len(x.get('v',[])):
                o=const(np.array(x['v'],int))
                if o:z.append((x['n'],len(x['v']),o))
        if z:n+=len(z);print(k,len(z),z[:4])
    print(n)
