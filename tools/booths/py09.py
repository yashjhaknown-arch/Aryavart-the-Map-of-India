# Puducherry 2009: typed lists with the votes polled in front of the candidates → par_py09.pkl
import sys,re,pickle,collections
S='work/b14/';sys.path.insert(0,S)
from f20 import pages
o={}
for a in range(1,31):
    B=[];bad=[]
    for pn,p in enumerate(pages(S+f'f/py09/{a}.pdf')):
        R=collections.defaultdict(list)
        for w in p:
            if w[3]-w[1]<12.5:R[round((w[1]+w[3])/2/6)].append(w)
        ks=sorted(R)
        for k in ks:# words of one line can fall on two sides of a rounding step
            if k+1 in R and k in R:R[k]+=R.pop(k+1)
        for k in sorted(R):
            q=[w[4] for w in sorted(R[k])];m=re.fullmatch(r'(\d\d)/0*(\d+)\s*([A-Z]?)',q[0]) if q else None
            if not m or int(m[1])!=a:continue
            i=next((i for i,x in enumerate(q) if '%' in x),None);n=[int(x) for x in q[i+1:] if x.isdigit()] if i else [];h=[x for x in q[1:i] if re.fullmatch(r'\d+',x)] if i else []
            t=int(h[1]) if len(h)>1 else None;r={'p':pn,'y':float(k),'h':[q[0]],'v':n,'t':sum(n),'e':[],'fix':0,'lab':'','ps':int(m[2]) if not m[3] else m[2]+m[3]}
            (B if n and t==sum(n) else bad).append(r if n and t==sum(n) else (pn,k,q[:4],q[4:],t))
    c=collections.Counter(len(b['v']) for b in B).most_common(1)[0][0];o[a]={'B':[b for b in B if len(b['v'])==c],'T':[],'bad':bad,'k':c,'SH':[(0,)],'pages':pn+1,'un':0,'fx':0,'nn':0,'f':f'{a}.pdf'}
    if bad or len({len(b['v']) for b in B})>1:print(a,len(B),'bad',len(bad),bad[:1],collections.Counter(len(b['v']) for b in B))
pickle.dump(o,open(S+'par_py09.pkl','wb'),4);open(S+'scan_py09','w').close();print('seats',len(o),'booths',sum(len(d['B']) for d in o.values()),'bad',sum(len(d['bad']) for d in o.values()),{d['k'] for d in o.values()})
