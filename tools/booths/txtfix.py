# txtfix.py [-w]: puts the names of the sheets' headings (txtnames.py) into the finished booth files, wherever names and sums allow the same order.
# The column of a finished file is found by its numbers in the table that was read, not by its present name.
import sys,re,pickle,glob,os,shutil,numpy as np
W='-w' in sys.argv;sys.argv=['x'];sys.path.insert(0,__file__.rsplit('/',1)[0]);import txtnames as t
from rapidfuzz import fuzz
B='work/';R=B+'booth/raw/';BK=B+'n75/bk_names/';os.makedirs(BK,exist_ok=True)
RAW=dict(br10='br2010v',hr09v='hr2009v',hr14v='hr2014v',ml13='ml2013v',ml18='ml2018v',od19v='od2019v',py09='py2009',rj18v='rj2018v',tn11v='tn2011v',tn16v='tn2016v',tn21v='tn2021v',hr19v='hr2019v')
EYE=dict(tn16v={27:{'UJAGAR SINGH':1,'PANEER DOSS R':5}},mz13v={27:{'ER. LALRINAWMA':0,'K. LIANZUALA':1}},hr19v={71:{'RAJA RAM':2,'SUMAN DEVI':3}},hr24v={54:{'JAI PARKASH DALAL':2,'RAJBIR FARTIA':4}},mh24v={151:{'MANDA VIJAY MHATRE':1,'SANDEEP GANESH NAIK':3}},ap19v={80:{'BONDA UMAMAHESWARA RAO':2,'MALLADI VISHNU':3},158:{'PURROLLA NARASIMHAPPA':2,'PEDDI REDDY GARI VARALAKSHMI':5}})
RAW.update(mz13v='mz2013v',hr24v='hr2024v',mh24v='mh2024v',ap19v='ap2019v')
norm=lambda s:re.sub('[^a-z]','',s.lower())
def plans(k):
    f=B+f'n75/txt_{k}.log';o={}
    if os.path.exists(f) and "'PLAUSIBLE'" in open(f).read():
        n,L=t.look(k)
        for x in L:
            if x[1]=='PLAUSIBLE':o[x[0]]={q:(nm,tot,sm) for (nm,sm,tot_,ar,new,(c,d)) in [] for q in ()} or [(z[0],z[1],z[5][1]) for z in x[3]]
    M=pickle.load(open(B+f'b14/mt_{k}.pkl','rb'))
    for a,h in EYE.get(k,{}).items():
        l=[]
        for nm,c in h.items():
            q=max((c for c in M[a]['of']),key=lambda c:fuzz.token_sort_ratio(norm(c[0]),norm(nm)));l.append((q[0],q[2],c))
        o[a]=l
    return M,o
def par(k,M,a):# the table as it was read: votes by column
    P=pickle.load(open(B+f'b14/par_{k}.pkl','rb')) if os.path.exists(B+f'b14/par_{k}.pkl') else {};par.c=getattr(par,'c',{});par.c[k]=P;return P
def main():
    for k,r in RAW.items():
        M,o=plans(k)
        if not o:continue
        P=par(k,M,0);files=[f for f in (R+r+'.pkl',R+r+'l.pkl',R+'bk3/'+r+'.pkl',R+'pre/'+r+'.pkl') if os.path.exists(f)];n=0
        for f in files:
            D=pickle.load(open(f,'rb'));ch=0
            for a,l in o.items():
                x=[z for z in D if z['n'].split('|')[-1]==str(a)] or [z for z in D if str(z.get('ac','')).split('-')[-1]==str(a)]
                if len(x)!=1:print(k,a,'seat not found',len(x));continue
                x=x[0];V=np.asarray(x['v'],int);T=np.asarray(M[a]['T']);T=T if T.ndim==1 else T.sum(0)
                rows=[b['v'] for b in P[a]['B']] if a in P and P[a] and P[a].get('B') else None
                def col(c):# which column of the finished file is column c of the table
                    s=int(T[c]);e=[abs(int(V[:,i].sum())-s) for i in range(V.shape[1])]
                    if rows and min(map(len,rows))>c:
                        w=np.sort(np.array([v[c] or 0 for v in rows]));m=min(len(w),len(V));e=[np.abs(np.sort(V[:,i])[-m:]-w[-m:]).sum()+(.001 if e[i] else 0) for i in range(V.shape[1])]
                    return int(np.argmin(e)),float(min(e))
                C=list(x['c']);new=dict();ok=True
                for nm,tot,c in l:
                    i,e=col(c);q=[j for j,z in enumerate(C) if norm(z[0])==norm(nm)] or [j for j,z in enumerate(C) if fuzz.token_sort_ratio(norm(z[0]),norm(nm))>84]
                    if len(q)>1:q=[j for j in q if abs(V[:,j].sum()-tot)<=max(60,.15*tot)][:1] or q[:1]
                    if not q or i in new:ok=False;break
                    new[i]=q[0]
                if not ok or sorted(new)!=sorted(new.values()):print(k,a,'not done',ok,[(C[i][0][:14],C[j][0][:14]) for i,j in new.items()]);continue
                if all(i==j for i,j in new.items()):continue
                x['c']=type(x['c'])([C[new.get(i,i)] for i in range(len(C))]) if isinstance(x['c'],(list,tuple)) else x['c'];ch+=1
                if f==files[0]:print(k,a,[(C[j][0][:16],int(V[:,j].sum()),'→',int(V[:,i].sum())) for i,j in new.items() if i!=j])
            if ch and W:
                b=BK+f[len(R):].replace('/','_')
                if not os.path.exists(b):shutil.copy(f,b)
                pickle.dump(D,open(f,'wb'))
            n=max(n,ch)
        print('==',r,'seats changed',n)
main()
