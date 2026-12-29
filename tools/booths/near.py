# typed sheets whose rows stand on uneven lines: every number goes to the nearest booth number of the first column. near.py KEY seats… → replaces them in par_KEY.pkl when more rows add up
import sys,re,pickle,collections,numpy as np;S='work/b14/';sys.path.insert(0,S)
from f20 import pages
import off,json
K=sys.argv[1];st=off._N[K[:2]];yy=int('20'+K[2:4]);AE_=yy not in(2009,2014,2019,2024) or 'v' in K[4:];OF=off.AE if AE_ else off.GE;LS={i:c for i,n,c,*_ in json.load(open(S+'../booth/acpoly.json'))}
P=pickle.load(open(S+f'par_{K}.pkl','rb'))
for a in sys.argv[2:]:
    a,_,wo=a.partition(':');a=int(a)# seat or seat:number of candidate columns
    o=OF.get((st,yy,a if AE_ else LS.get(f'{K[:2]}-{a}'),'0')) or [];W=int(wo) if wo else sum(1 for c in o if c[1]!='NOTA');B=[];bad=[];L=[]
    for pn,p in enumerate(pages(S+f'f/{K}/{a}.pdf')):
        w=[((q[0]+q[2])/2,(q[1]+q[3])/2,q[4].strip()) for q in p if re.fullmatch(r'\d{1,6}[A-Za-z]?|\d{1,3}\([A-Za-z]\)|[-–oO]',q[4].strip())]
        for q in p:# a village name running into the first number
            m=re.fullmatch(r'[A-Za-z.,()/-]*[A-Za-z.)](\d{1,4})',q[4].strip())
            if m:w.append((q[2]-3,(q[1]+q[3])/2,m[1]))
        if len(w)<W:continue
        xs=sorted(x for x,_,t in w);best=None
        for x0 in sorted({round(x) for x in xs[:max(20,len(xs)//W)]}):# the column of the booth numbers: the leftmost whose numbers rise
            c=sorted((y,t) for x,y,t in w if abs(x-x0)<9);n=[int(re.sub(r'\D','',t) or 0) for _,t in c];r=sum(0<b-a_<=3 for a_,b in zip(n,n[1:]))
            if len(c)>=3 and r>=.7*(len(c)-1) and (best is None or len(c)>len(best[1])+2):best=(x0,c)
        if not best:continue
        x0,c=best;Y=np.array([y for y,_ in c]);R=collections.defaultdict(list);pi=float(np.median(np.diff(Y))) if len(Y)>1 else 20
        for x,y,t in w:
            if x<x0-12:continue
            i=int(np.argmin(abs(Y-y)))
            if abs(Y[i]-y)<.62*pi:R[i].append((x,t))
        for i in sorted(R):
            q=[t for _,t in sorted(R[i])];v=[int(t) if t.isdigit() else 0 if t in '-–oO' else None for t in q];hit=None
            for s in(1,2):
                if len(v)>s+W and None not in v[s:s+W+1] and sum(v[s:s+W])==v[s+W]>0:hit=(s,v[s:s+W],v[s+W],v[s+W+1:]);break
            if hit:m=re.match(r'(\d+)\W*([A-Za-z]?)',q[hit[0]-1]);B.append({'p':pn,'y':float(Y[i]),'h':q[:hit[0]],'v':hit[1],'t':hit[2],'e':hit[3],'fix':0,'lab':'','ps':int(m[1]) if not m[2] else m[1]+m[2].upper()})
            else:bad.append((pn,float(Y[i]),q[:3],q[3:]))
    d=P.get(a);n0=len(d['B']) if d else 0;print(a,'candidates',W,'before',n0,'now',len(B),'not proven',len(bad),bad[:2]);
    if len(B)>n0:P[a]={'B':B,'T':d['T'] if d else [],'bad':bad,'k':W,'SH':[(0,)],'pages':pn+1,'un':0,'fx':0,'nn':0,'f':f'{a}.pdf'}
pickle.dump(P,open(S+f'par_{K}.pkl','wb'),4)
