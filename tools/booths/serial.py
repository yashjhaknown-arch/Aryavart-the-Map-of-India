# columns (or stretches of a column) that hold running numbers instead of votes: the value goes up by one from row to row
import pickle,glob,os,sys,numpy as np
B='work/booth/raw/'
def runs(v,least=12):
    """stretches in which each value is the one before plus 1 (now and then 2 or 0)"""
    o=[];d=np.diff(v);i=0;n=len(d)
    while i<n:
        if d[i]!=1:i+=1;continue
        j=i;bad=0;last=i
        while j<n and bad<=2:
            if d[j]==1:last=j;bad=0
            else:bad+=1
            j+=1
        k=last+1-i;one=(d[i:last+1]==1).mean()
        if k>=least and one>.7:o.append((i,last+1))
        i=last+1
    return o
if __name__=='__main__':
    for f in sorted(glob.glob(B+'*.pkl')):
        k=os.path.basename(f)[:-4]
        if k.endswith('l') or k[0]=='_':continue
        R=pickle.load(open(f,'rb'))
        if not isinstance(R,list):continue
        o=[]
        for x in R:
            if not isinstance(x,dict) or not len(x.get('v',[])):continue
            V=np.array(x['v'],int);T=V.sum(0)
            for j in range(V.shape[1]):
                r=runs(V[:,j]);n=sum(b-a+1 for a,b in r)
                if n:o.append((n,x['n'],len(V),j,x['c'][j][0][:16],int(T[j]),[(int(V[a,j]),int(V[b,j])) for a,b in r][:3]))
        if o:o.sort(reverse=True);print(k,len(o),o[:4])
