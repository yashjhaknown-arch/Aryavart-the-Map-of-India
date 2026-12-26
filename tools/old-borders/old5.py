# old5.py : the old seats as the site needs them: people shared between old and new seats (assembly and Lok Sabha), old Lok Sabha winners,
# earlier winners where a state had other seats before (Uttarakhand until 2002, Goa until 1989) -> site/data/old/<st>.json and out12/old/won.json for the ruler of years
import pickle,json,os,collections,re,numpy as np
B='./';OUT='./site/data/old/'
from old3 import CODE
from fam import fam
PC=pickle.load(open(B+'out12/old/pc4.pkl','rb'));LS=pickle.load(open(B+'out12/old/ls_h.pkl','rb'));LM=pickle.load(open(B+'out12/old/ls_m.pkl','rb'));HE=json.load(open(B+'out12/held.json'));tot=0
S=json.load(open(B+'re13/data/seats.json'));LC={g['properties']['i']:g['properties'].get('c') for g in S['objects']['ac']['geometries']}
import shapefile
P_=shapefile.Reader(B+'dl/skthewimp__india-constituency-maps/pre2008/parliamentary/india_parliamentary.shp',encoding='latin1');print([f[0] for f in P_.fields])
TY={}
for r in P_.iterRecords():
    d=r.as_dict();TY[d['ST_CODE'],int(d['PC_NO'])]=str(d.get('PC_TYPE') or d.get('Res') or '')
Zs={st:pickle.load(open(B+f'out12/old/{st}_z.pkl','rb')) for st in CODE}
won={'oa':{},'ol':{}}
def pairs(M,left,right,rb,lo=.03,hi=.05):
    X=[];ra=M.sum(1)
    for a in range(len(left)):
        if left[a] is None:continue
        for b in np.argsort(-M[a]):
            p,q=M[a,b]/max(ra[a],1e-12),M[a,b]/max(rb[b],1e-12)
            if M[a,b]>0 and (p>=lo or q>=hi):X+=[left[a],right[b],max(1,round(100*float(p))),max(1,round(100*float(q)))]
    return X
def hist(i):
    r=[]
    for y,p,era,by,m,nm in HE['ac'].get(i,[]):
        q=fam(p,y,i.split('-')[0])
        if r and r[-1][0]==y:r[-1]=(y,q)
        else:r.append((y,q))
    return r
for st,c in CODE.items():
    d=json.load(open(B+f'out12/old/{st}.json'));R,Pn=PC[c];Z,A,ids,og=Zs[st];pi={p:i for i,p in enumerate(d['p'])}
    def pid(p):
        if p not in pi:pi[p]=len(d['p']);d['p'].append(p)
        return pi[p]
    big=Z.max()>1;rb=Z.sum(0)
    if st in('ap','ts'):rb=rb+Zs['ts' if st=='ap' else 'ap'][0].sum(0)
    no=[int(o[1]) for o in og];left=[None if i.endswith('-900') else int(i.split('-')[1]) for i in ids]
    d['x']=pairs(Z,left,no,rb)
    # Lok Sabha
    lsn=sorted({int(LC[i]) for i in ids if LC.get(i)});oln=sorted(set(R[n] for n in no if n in R));M=np.zeros((len(lsn),len(oln)));ia={n:k for k,n in enumerate(lsn)};ib={n:k for k,n in enumerate(oln)}
    for a,i in enumerate(ids):
        if not LC.get(i):continue
        for b,n in enumerate(no):
            if Z[a,b]>0 and n in R:M[ia[int(LC[i])],ib[R[n]]]+=Z[a,b]
    rl=np.zeros(len(oln))
    for b,n in enumerate(no):
        if n in R:rl[ib[R[n]]]+=rb[b]
    d['y']=pairs(M,lsn,oln,rl)
    y1={'uk':2002,'ga':1989}.get(st);rows=[];use=set()
    G=d['objects']['o']['geometries'];k_={n:k for k,n in enumerate(no)}
    for g in G:
        q=g['properties'];q['c']=R[q['i']];use.add(q['c']);h=q['h']
        if st=='dl':h=[v for k in range(0,len(h),2) if h[k]>92 for v in h[k:k+2]]
        if y1:
            t=ids[int(np.argmax(Z[:,k_[q['i']]]))];h=[v for y,p in hist(t) if 1971<y<y1 for v in(y-1900,pid(p))]+[v for k in range(0,len(h),2) if h[k]+1900>=y1 for v in h[k:k+2]]
        q['h']=h
        if not q.get('p'):q.pop('p',None)
        if q.get('m') is None:q.pop('m',None)
        rows.append([q['i']]+[v if k%2 else v for k,v in enumerate(h)])
    if st in('ap','ts'):   # one old seat lies in both states of today: it is counted where most of its people live
        o_='ts' if st=='ap' else 'ap';mine=Z.sum(0);oth=Zs[o_][0].sum(0)
        for g in G:
            k=k_[g['properties']['i']]
            if oth[k]>mine[k]:g['properties']['w']=1;print(st,'counted in the other state:',g['properties']['n'])
    L={}
    for j in sorted(use):
        nm,h=LS[st].get(j,(Pn[j],[]));t=TY.get((c,j),'');L[j]=[nm,t if t in('SC','ST') else '',[v for y,p in h for v in(y-1900,pid(p))],int(round(rl[ib[j]]/100)*100) if j in ib and big else 0,round(LM.get((st,j)) or 0,1)]
        if st in('ap','ts') and j in ib:
            o_=Zs['ts' if st=='ap' else 'ap'][0].sum(0);me=Z.sum(0);a=sum(me[k] for k,n in enumerate(no) if R.get(n)==j);b=sum(o_[k] for k,n in enumerate(no) if R.get(n)==j)
            if b>a:L[j].append(1);print(st,'Lok Sabha seat counted in the other state:',nm)
    d['l']=L;f=OUT+st+'.json';json.dump(d,open(f,'w'),separators=(',',':'),ensure_ascii=False);tot+=os.path.getsize(f)
    nmp=lambda h:[(1900+h[k],d['p'][h[k+1]]) for k in range(0,len(h),2)]
    won['oa'][st]=[[g['properties']['i'],nmp(g['properties']['h'])] for g in G if not g['properties'].get('w')];won['ol'][st]=[[j,nmp(v[2])] for j,v in L.items() if len(v)<6]
    print(st,len(G),len(L),'pairs',len(d['x'])//4,len(d['y'])//4,os.path.getsize(f),'people',[g['properties'].get('p') for g in G[:3]],'margin',[g['properties'].get('m') for g in G[:3]])
json.dump(won,open(B+'out12/old/won.json','w'));print(tot,sum(len(v) for v in won['oa'].values()),sum(len(v) for v in won['ol'].values()))
