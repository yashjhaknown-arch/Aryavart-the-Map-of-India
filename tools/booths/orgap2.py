# second step: the seats read by Orgpedia into the three stages of ap2014 (bk3, pre, raw)
import pickle,re,json,difflib,numpy as np
S='work/';N=pickle.load(open(S+'n75/orgap.pkl','rb'));AP={i:(n,'ap-ls-'+str(c)) for i,n,c,d,_ in json.load(open(S+'booth/acpoly.json')) if i.startswith('ap-')}
nm=lambda s:' '.join(sorted(re.sub(r'[^a-z ]',' ',s.lower()).split()));f2=S+'booth/map2_b14.json';M=json.load(open(f2))
for st in('raw/bk3','raw/pre','raw'):
    f=S+f'booth/{st}/ap2014.pkl';R=pickle.load(open(f,'rb'));H={int(x['n'].split('|')[1]):x for x in R}
    for a in(18,107,162,173,22,25,152):
        B,V,cc,m,of=N[a];pc=AP[f'ap-{a}'][1];sis=H.get(a) or max((x for b,x in H.items() if AP[f'ap-{b}'][1]==pc),key=lambda x:len(x['c']));C=list(sis['c']);W=np.zeros((len(B),len(C)),np.int32);left=[]
        P=sorted(((difflib.SequenceMatcher(None,nm(re.sub(r'\(([^()]*(\([^()]*\))?[^()]*)\)$','',c)),nm(x[0])).ratio(),j,i) for j,c in enumerate(cc) for i,x in enumerate(C)),reverse=True);ju=set();iu=set()
        for r,j,i in P:
            if j in ju or i in iu or r<.55:continue
            ju.add(j);iu.add(i);W[:,i]=V[:,j]
        for j,c in enumerate(cc):
            if j not in ju:
                n=re.sub(r'\s*\(([^()]*(\([^()]*\))?[^()]*)\)$','',c).title().strip();left.append((n,int(V[:,j].sum())));C.append((n,'Independent' if '(IND)' in c else ''));W=np.c_[W,V[:,j].astype(np.int32)]
        assert W.sum()==V.sum()
        def lab(s,n):# "235 | 228": running number and booth number; "1 | Chukkavaripalli": booth number and village
            k=re.match(r'^(\d+)\s*\(?([A-Z]?)\)?$',n.strip())
            if k:return k[1]+k[2],None
            return re.sub(r'^\s*(\d+)\s*\(?([A-Z]?)\)?.*',r'\1\2',s),n.strip() or None
        b=[lab(s,n)+(None,)*4 for s,n in B]
        x=dict(n=f"{AP[f'ap-{a}'][0]}|{a}",c=C,b=b,v=W,dup=0,bad=0,t='x')
        if a in H:x['n']=H[a]['n'];R[R.index(H[a])]=x
        else:R.append(x)
        M[f"2014|ap|{x['n']}"]={'ac':f'ap-{a}','pc':pc}
        if st=='raw':print(a,x['n'],pc,len(b),W.sum(),'top',[C[i][0][:16] for i in np.argsort(-W.sum(0))[:2]],'not in the seat’s list',left,b[:2],b[-1][:2])
    pickle.dump(R,open(f,'wb'),4)
json.dump(M,open(f2,'w'));print(len(R))
