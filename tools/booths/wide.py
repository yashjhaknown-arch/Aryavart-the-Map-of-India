# sheets printed over several pages side by side: the halves are put together row by row. wide.py KEY seats… → par_KEY.pkl
import sys,re,pickle,collections,json;S='work/b14/';sys.path.insert(0,S)
from f20 import pages,rows
import off
K=sys.argv[1];st=off._N[K[:2]];yy=int('20'+K[2:4]);AE_=yy not in(2009,2014,2019,2024) or 'v' in K[4:];OF=off.AE if AE_ else off.GE;LS={i:c for i,n,c,*_ in json.load(open(S+'../booth/acpoly.json'))}
P=pickle.load(open(S+f'par_{K}.pkl','rb'));NU=re.compile(r'\d{1,6}[A-Za-z]?$')
def table(p):
    o=[]
    for y,l in rows(p):
        v=[]
        for w in sorted(l,key=lambda w:w[0]):
            t=w[4].strip()
            if NU.match(t):v.append(t)
            else:
                m=re.fullmatch(r'[A-Za-z.,()/-]*[A-Za-z.)](\d{1,4})',t)
                if m:v.append(m[1])
        if len(v)>=5:o.append((y,v))
    return o
for a in map(int,sys.argv[2:]):
    o=OF.get((st,yy,a if AE_ else LS.get(f'{K[:2]}-{a}'),'0')) or [];W=sum(1 for c in o if c[1]!='NOTA');T=[table(p) for p in pages(S+f'f/{K}/{a}.pdf')];n=len(T);best=None
    for nm,G in [(f'alternating {m}',[[T[i+j] for j in range(m)] for i in range(0,n-m+1,m)]) for m in(2,3)]+[(f'blocks {m}',[[T[i+j*(n//m)] for j in range(m)] for i in range(n//m)]) for m in(2,3) if n%m==0]:
        B=[];bad=[]
        for g,ps in enumerate(G):
            for y,v in ps[0]:
                r=list(v);ok=True
                for q in ps[1:]:
                    c=min(q,key=lambda t:abs(t[0]-y),default=None)
                    if c is None or abs(c[0]-y)>5:ok=False;break
                    r+=c[1]
                x=[int(re.sub(r'\D','',t)) for t in r];hit=None
                for s in(1,2,0):
                    if len(x)>s+W and x[s+W]>0 and sum(x[s:s+W])==x[s+W]:hit=s;break
                if ok and hit is not None:B.append({'p':g,'y':y,'h':[x[0]] if hit else [],'v':x[hit:hit+W],'t':x[hit+W],'e':x[hit+W+1:],'fix':0,'lab':'','ps':(x[0] if r[0].isdigit() else r[0].upper()) if hit else None})
                else:bad.append((g,y,r[:2],r[2:]))
        if best is None or len(B)>len(best[1]):best=(nm,B,bad)
    nm,B,bad=best;d=P.get(a);n0=len(d['B']) if d else 0;print(a,'candidates',W,nm,'before',n0,'now',len(B),'not proven',len(bad),[(b[2],b[3][:32]) for b in bad if b[2]!=['1','2']][:2])
    if len(B)>n0 or d and d['k']!=W and len(B)>20:P[a]={'B':B,'T':[],'bad':bad,'k':W,'SH':[(0,)],'pages':n,'un':0,'fx':0,'nn':0,'f':f'{a}.pdf'}
pickle.dump(P,open(S+f'par_{K}.pkl','wb'),4)
