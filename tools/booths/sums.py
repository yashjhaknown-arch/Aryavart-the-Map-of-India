# Lok Sabha: votes of all booths together per candidate against the official result of the seat
import sys,pickle,json,re,collections,numpy as np;sys.path.insert(0,'work/b14')
import off
from rapidfuzz import fuzz
B='work/booth/raw/';AP=json.load(open(B+'../acpoly.json'));nz=lambda s:re.sub('[^a-z]','',s.split('|')[0].lower())
NM=dict(off._N);NM.update(cg='Chhattisgarh',an='Andaman_&_Nicobar_Islands',ch='Chandigarh',ld='Lakshadweep')
def go(y,sts):
    for st in sts:
        try:R=pickle.load(open(B+f'{st}{y}.pkl','rb'))
        except Exception:continue
        G=collections.defaultdict(list);tot=collections.Counter(c for i,n,c,*_ in AP if i[:3]==st+'-')
        for x in R:
            m=re.search(r'\|(\d+)$',x['n']);q=next(((i,c) for i,n,c,*_ in AP if m and i==f'{st}-{m[1]}'),None) or max(((fuzz.ratio(nz(x['n']),nz(n)),(i,c)) for i,n,c,*_ in AP if i[:3]==st+'-'),default=(0,(None,None)))[1];G[q[1]].append(x)
        for g,L in sorted(G.items(),key=lambda t:t[0] or 0):
            o=off.GE.get((NM[st],y,g,'0'))
            if not o:continue
            of=[c for c in o if c[1]!='NOTA'];T=[0]*len(of)
            for x in L:
                V=np.array(x['v'],float).sum(0)
                for j,c in enumerate(x['c']):
                    if j>=len(V):break
                    q=[(fuzz.token_set_ratio(c[0].lower(),d[0].lower()),i) for i,d in enumerate(of)];s,i=max(q)
                    if s>=70:T[i]+=V[j]
            r=[round(float(T[i]/max(1,of[i][2])),3) for i in range(min(3,len(of)))];a=sum(T)/sum(c[2] for c in of);full=len(L)>=tot[g]
            if max(r)>1.015 or (max(r)-min(r)>.06 and full) or (full and a<.9):print(st,y,'seat',g,f'{len(L)}/{tot[g]}',round(float(a),3),r,[c[1][:6] for c in of[:3]])
if __name__=='__main__':
    S='ap ar as br cg ch dl ga gj hp hr jh jk ka kl mh ml mn mp mz nl od pb py rj sk tn tr ts uk up wb'.split();a,b=map(int,sys.argv[1].split('/'));go(2019,S[a::b])
