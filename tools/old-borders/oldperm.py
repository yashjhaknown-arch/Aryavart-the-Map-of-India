# oldperm.py : are some old shapes stored under each other's names?  names go to the shapes whose people and towns fit them, only where that helps clearly
import pickle,sys,numpy as np,collections
from scipy.optimize import linear_sum_assignment as lsa
B='./';sys.path.insert(0,B)
from old3 import CODE
AL_=pickle.load(open(B+'out12/ali.pkl','rb'));C=pickle.load(open(B+'out12/con12.pkl','rb'));BY=collections.defaultdict(dict)
for x in C:
    if not x['by']:BY[x['st'],x['y'],x['a']][x['no']]=x
NT=pickle.load(open(B+'out12/old/nametest.pkl','rb'))
def voters(c):
    e={}
    for (s,y,a),v in sorted(AL_.get(c,{}).items(),key=lambda q:(q[0][1],q[0][2] or 0)):
        for no,j in v[0].items():
            x=BY[s,y,a].get(j)
            if x and x.get('el'):e[no]=x['el']
    return e
if __name__=='__main__':
  for st,c in CODE.items():
    Z,A,ids,og=pickle.load(open(B+f'out12/old/{st}_z.pkl','rb'));p=Z.sum(0)
    if st=='ts':continue
    if st=='ap':p=p+pickle.load(open(B+"out12/old/ts_z.pkl",'rb'))[0].sum(0)
    e=voters(c);n=len(og);E=np.array([e.get(o[1],np.nan) for o in og],float);m=np.nanmedian(p[p>0]/E[p>0]);o=pickle.load(open(B+f'out12/old/{st}_o.pkl','rb'));O=o['O'];h,w=O.shape
    ys,xs=np.nonzero(O>=0);l=O[ys,xs];q=np.maximum(np.bincount(l,minlength=n),1);cx=np.bincount(l,xs,minlength=n)/q;cy=np.bincount(l,ys,minlength=n)/q;km=o['r']*111
    with np.errstate(all='ignore'):R=np.abs(np.log(np.maximum(p,3000)[:,None]/(m*E)[None]))
    R=np.where(np.isnan(R),1,np.minimum(R,2.5));D=np.hypot(cx[:,None]-cx[None],cy[:,None]-cy[None])*km;T=np.zeros((n,n))
    for x in NT.get(st,[]):
        k=x[0]
        if x[3]=='out' and x[6]:T[:,k]=1;T[x[8],k]=0;T[k,k]=1
        elif x[3] in('in','near'):T[:,k]=1;T[k,k]=0
    K=R+T+np.where(np.eye(n)>0,0,.9)+np.where(D>45,9,0);i,j=lsa(K);ch=[(a,b) for a,b in zip(i,j) if a!=b]
    print('==',st,n,'changed',len(ch),'gain',round(float(np.trace(K)-K[i,j].sum()),1))
    for a,b in ch:print('   shape of',og[a][1],og[a][2],'people',round(p[a]),'gets the name',og[b][1],og[b][2],'voters x ratio',round(m*E[b]) if E[b]==E[b] else None,'km',round(D[a,b]),'fit',round(R[a,a],2),'->',round(R[a,b],2))
