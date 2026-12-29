# Maharashtra 2024, the sheets with a text layer → par records; and for every sheet (typed or scanned) the seat whose official result fits
import sys,json,pickle,re,numpy as np,warnings;warnings.filterwarnings('ignore')
S='work/';sys.path.insert(0,S+'b14')
import mt,off
from multiprocessing import Pool
def ident(B,guess=None,kind='AE'):# sums of the columns beside the three best known of every seat → (seat, share of the official votes)
    v=np.array([b['v'] for b in B],float).sum(0);o=np.sort(v)[::-1][:3];R=[]
    for (st,y,n,b),c in (off.AE if kind=='AE' else off.GE).items():
        if st!='Maharashtra' or y!=2024 or b!='0':continue
        t=np.sort([x[2] for x in c if x[0]!='Other candidates'])[::-1][:3]
        if len(t)<3 or len(o)<3:continue
        q=o/np.maximum(t,1);R.append((float(np.abs(q-np.median(q)).max()),n,round(float(np.median(q)),3)))
    R.sort();return R[:2]
if __name__=='__main__':
    L=json.load(open(S+'n75/mh_list.json'));J=[]
    for i,x in enumerate(L,1):
        if x[5]!='typed':continue
        n=x[1] or {83:190,84:191}.get(i);c=off.AE.get(('Maharashtra',2024,n,'0'));J.append((S+f'b14/f/mh24qt/{i}.pdf',sum(1 for z in c if z[1]!='NOTA') if c else 0,True))
    with Pool(2) as p:R=p.map(mt.one,J)
    P={}
    for (f,W,_),(g,d) in zip(J,R):
        i=int(re.sub(r'\D','',f.split('/')[-1]));P[i]=d;print(i,L[i-1][1],'candidates',W,'booths',d and len(d['B']),'bad',d and len(d['bad']),'columns',d and d['k'],'fits',d and d['B'] and ident(d['B']),L[i-1][3][:14])
    pickle.dump(P,open(S+'b14/par_mh24qt.pkl','wb'),4)
