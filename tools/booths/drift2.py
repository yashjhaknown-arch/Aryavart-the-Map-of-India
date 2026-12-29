# the rows of drift.py into the set: drift2.py KEY FOLDER seat[:clean] …
import sys,pickle,shutil,os;sys.path.insert(0,'work/ocr')
import drift
B=drift.B;K,X=sys.argv[1:3];P=pickle.load(open(B+f'par_{K}.pkl','rb'))
if not os.path.exists(B+f'par_{K}_0.pkl'):shutil.copy(B+f'par_{K}.pkl',B+f'par_{K}_0.pkl')
for a in sys.argv[3:]:
    n,c=(a+':0').split(':')[:2];n=int(n);R,mis=drift.read(B+f'f/{X}/{n}.pdf',clean=int(c));O=[];bad=[];seen=set()
    for p,y,r in R:
        v=[drift.V(t) for t in r]
        if drift.adds(r) and r[0][0].isdigit():
            z=[x or 0 for x in v];s=z[0]
            O.append(dict(p=p,y=y,h=[r[0][0]],v=z[1:21],t=z[22] or z[24],e=[s,z[21],z[23]],fix=0,lab='',x0=0,seq=len(O)+1,hc=[r[0][1]],ps=s))
        elif sum(t[0]!='' for t in r)>=18:bad.append((p,y,[],[t[0] for t in r],len(O)))
    q=[b['ps'] for b in O];print(n,'booths',len(O),'not proven',len(bad),'pages missing',mis,'numbers twice',sorted({x for x in q if q.count(x)>1}),'gaps',[x for x in range(1,max(q)+1) if x not in q][:30],'max',max(q));P[n]=dict(B=O,T=[],bad=bad,k=20,SH=[('scan',26,1,21,22)],pages=8,un=len(mis),fx=0,f=f'{n}.pdf')
pickle.dump(P,open(B+f'par_{K}.pkl','wb'),4)
