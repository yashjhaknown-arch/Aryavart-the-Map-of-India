# sheets of one election → which column is which candidate, by comparing the sums with the official result of the seat
import sys,glob,os,pickle,collections,json,re,math
sys.path.insert(0,'work/b14')
from multiprocessing import Pool
import numpy as np,f20b,f20c,off
from rapidfuzz import fuzz
from scipy.optimize import linear_sum_assignment as LSA
D='work/b14/';AP=json.load(open(D+'../booth/acpoly.json'));LS={i:c for i,n,c,*_ in AP};NM={i:n for i,n,*_ in AP}
LS['wb-84'],LS['wb-85']=13,12# the older table had these two the wrong way round
STN=dict(br='Bihar',uk='Uttarakhand',kl='Kerala',mn='Manipur',mz='Mizoram',ml='Meghalaya',up='Uttar_Pradesh',gj='Gujarat',wb='West_Bengal',tn='Tamil_Nadu',ap='Andhra_Pradesh',ts='Telangana',ka='Karnataka',od='Odisha',mp='Madhya_Pradesh',rj='Rajasthan',cg='Chhattisgarh',jh='Jharkhand',hr='Haryana',pb='Punjab',hp='Himachal_Pradesh',dl='Delhi',mh='Maharashtra')
STN['as']='Assam';STN.update(sk='Sikkim',nl='Nagaland',tr='Tripura',ga='Goa',ar='Arunachal_Pradesh',jk='Jammu_&_Kashmir',py='Puducherry',an='Andaman_&_Nicobar_Islands',ch='Chandigarh',dn='Dadra_&_Nagar_Haveli',ld='Lakshadweep')
# before 2014 the seats of Andhra Pradesh and Telangana were counted together: 1–119 are Telangana's
for n in range(1,295):
    i=f'ts-{n}' if n<120 else f'ap-{n-119}';LS[f'au-{n}']=LS[i]+(0 if n<120 else 17);NM[f'au-{n}']=NM[i]
STN['au']='Andhra_Pradesh'
def one(a):
    f,want,nota=a
    try:
        d=f20c.read(f,want or 0,nota)
        if not d or not d['rows']:return f,None
        if d['SH'] and d['SH'][0] in('rounds','parts','fronts'):B,T=d['rows'],[]
        else:B,T=f20b.booths(d)
        if d['SH'] and d['SH'][0] in('rounds','parts','fronts'):
            for r in B:r['ps']=r['h'][0]
        return f,dict(B=B,T=T,bad=d['bad'],k=d['k'],SH=d['SH'],pages=d['pages'])
    except Exception as e:return f,None
def num(f):return int(re.sub(r'\D','',f.split('/')[-1].split('_')[0]) or 0)
MULTI={'wb14s':[('f/wb14m/7.pdf',7),('f/wb14m/8.pdf',8)]}
def load(d,want,nota):
    c=D+f'par_{d}.pkl';
    if d=='tn09' or os.path.exists(D+f'scan_{d}'):o=pickle.load(open(c,'rb'));o.update(pickle.load(open(D+f'pair_{d}.pkl','rb')) if os.path.exists(D+f'pair_{d}.pkl') else {});return o# read by tn9.py, or from scans by ocr/sheets.py
    F=sorted(glob.glob(D+f'f/{d}/*.pdf'))
    with Pool(4) as p:R=dict(p.map(one,[(f,want(num(f)),nota) for f in F],chunksize=4))
    o={}
    for f,x in R.items():o[num(f)]=x
    if os.path.exists(D+f'pair_{d}.pkl'):o.update(pickle.load(open(D+f'pair_{d}.pkl','rb')))
    for f,g in MULTI.get(d,[]):# one sheet for a whole seat: the first column is the number of the segment
        q=one((D+f,want(('g',g)),nota))[1]
        if not q:print('unread',f);continue
        by=collections.defaultdict(list)
        for r in q['B']:by[r['h'][0]].append(r)
        for a,B in by.items():
            if LS.get(f'{d[:2]}-{a}')==g and len(B)>20:o[a]=dict(B=B,T=[],bad=[],k=q['k'],SH=q['SH'],pages=q['pages'])
        print(f,'segments',{a:len(B) for a,B in by.items()})
    if int(d[2:4])>=19:# the Election Commission's own program: numbers hidden under "Page 1", lines for postal votes
        import fillps;N=[fillps.fill(x) for x in o.values() if x and x.get('B')];print('   numbers filled in %d, postal lines out %d, still without %d'%tuple(sum(n[i] for n in N) for i in range(3)))
    pickle.dump(o,open(c,'wb'),4);return o
def match(T,O,Q=None,lock=True):# columns to candidates; T sums, O official votes, Q likeness of the names printed over each column
    T=np.array(T,float);O=np.array(O,float);r=min(1.05,T.sum()/max(1,O.sum()));E=O*r
    c=np.abs(T[:,None]-E[None,:])/np.sqrt(E[None,:]+30)
    if Q is not None:c=np.minimum(c,40)+np.where(Q.max(1,keepdims=True)>=70,60*(1-Q/100),0)
    if lock and r>.97:c=c-100*(np.abs(T[:,None]-O[None,:])<=np.maximum(3,.0006*O[None,:]))# the sums agree to the vote
    i,j=LSA(c)
    if Q is None and r>.96:# all but every booth is there: no candidate can have more votes in the booths than in the final result
        d=T[:,None]-O[None,:];c2=np.where(d>0,3*d,-d)/np.sqrt(O[None,:]+30);i2,j2=LSA(c2)
        if c2[i2,j2].sum()<c2[i,j].sum()-3:i,j=i2,j2
    return dict(zip(i.tolist(),j.tolist())),r
if __name__=='__main__':
    for d in sys.argv[1:]:
        st,yy=d[:2],int('20'+d[2:4]);kind='AE' if (yy not in(2009,2014,2019,2024) or 'v' in d[4:]) else 'GE';OF=getattr(off,kind)
        def want(n):
            o=OF.get((STN[st],yy,n[1] if isinstance(n,tuple) else LS.get(f'{st}-{n}') if kind=='GE' else n,'0'));return o and sum(1 for c in o if c[1]!='NOTA')
        P=load(d,want,yy>2013 or yy==2013)
        G=collections.defaultdict(list)
        for ac in P:
            if f"{st}-{ac}" in LS or kind=="AE":G[LS.get(f'{st}-{ac}') if kind=='GE' else ac].append(ac)
        res=[];OUT={};import hdr
        J=[(a,b) for acs in G.values() for a in [x for x in acs if P[x] and P[x]['B']][:5] for b in [next((q for q in(D+f'f/{d}/{a}.pdf',) if os.path.exists(q)),None) or next((q for q in glob.glob(D+f'f/{d}/*.pdf') if num(q)==a),None)] if b]
        with Pool(4) as pl:HD=dict(zip([a for a,_ in J],pl.map(hdr.one,[(f,P[a]['B'],P[a]['k']) for a,f in J],chunksize=8)))
        if yy==2009 and st=='rj' and P.get(40):# this file holds the whole seat: the first segment ends where the numbers begin again
            q=P[40]['B'];n=next((i for i in range(1,len(q)) if (q[i]['ps'] or 0)<(q[i-1]['ps'] or 0)-20),len(q));P[40]['B']=q[:n];print('segment 40:',n,'of',len(q))
        if st=='au' and yy==2014:# pages that were scanned twice
            if P.get(217) and P[217].get('SH')!=[(17,1,12,12)]:P[217]=None # the file as it is holds the sheets of two different segments: skmerge.py takes them apart
            for a,p in P.items():
                if not p or not p['B']:continue
                u={};o=[]
                for b in p['B']:
                    k=b.get('ps');same=[q for q in u.get(k,[]) if np.abs(np.array(q['v'])-np.array(b['v'])).sum()<=.02*b['t']+2] if k is not None else [q for l in u.values() for q in l if q['v']==b['v'] and b['t']>60]
                    if same:continue
                    u.setdefault(k,[]).append(b);o.append(b)
                if len(o)<len(p['B']):print('   twice',a,len(p['B']),'→',len(o));p['B']=o
            pickle.dump(P,open(D+f'par_{d}.pkl','wb'),4)
        for g,acs in sorted(G.items()):
            o=OF.get((STN[st],yy,g,'0'))
            if not o:res.append((g,'no official'));continue
            of=[c for c in o if c[1]!='NOTA'];no=[c[2] for c in o if c[1]=='NOTA'];kr=len(of);T=np.zeros(kr);N=0;S={};odd=[];KP={}
            for a in acs:
                p=P[a]
                if not p:odd.append((a,'unread'));continue
                if not p['B']:odd.append((a,'empty'));continue
                V=np.array([b['v'] for b in p['B']]);k=V.shape[1]
                if p['SH'] and p['SH'][0]=='fronts':odd.append((a,'fronts'));continue
                S[a]=(p,V);KP[a]=list(range(k))
            q=collections.Counter(V.shape[1] for p,V in S.values());sh=0
            if S and q.most_common(1)[0][0]<kr and sum(n for k,n in q.items() if k>=kr)<.3*len(S):# the sheets list only some of the candidates
                kk=q.most_common(1)[0][0];sh=kr-kk;T=np.zeros(kk)
            kc=len(T)
            whole=False
            if len(S)>=4 and all(V.shape[1]>=kc for p,V in S.values()):# all segments together give the official result: then none of them is laid out differently, however unlike it votes
                Z=sum(V.sum(0)[:kc] for p,V in S.values());_,rw=match(Z,[c[2] for c in of]);mw=_;iw={j:i for i,j in mw.items()};q3=lambda Z:[Z[iw[j]]/max(1,of[j][2]) if j in iw else 0 for j in range(min(3,len(of)))];whole=all(.985<=q<=1.003 for q in q3(Z))
            for a in list(S):
                if S[a][1].shape[1]<kc:odd.append((a,'k',S[a][1].shape[1],'of',kc));del S[a]
            # a sheet whose columns do not fit the others of the seat was laid out in another way
            if len(S)>=4:
                U={a:V.sum(0)[:kc]/max(1,V.sum()) for a,(p,V) in S.items()};cos=lambda a,b:float(a@b/np.sqrt((a@a)*(b@b)+1e-12))
                for a in list(S):
                    r=np.median([U[b] for b in U if b!=a],0);c=cos(U[a],r)
                    if not whole and c<(.6 if S[a][0]['SH'] and S[a][0]['SH'][0]=='plain' else .3):odd.append((a,'unlike',round(c,2)));del S[a]
            if odd and len(S)>=4 and any(o_[1]=='unlike' for o_ in odd) and not whole and all(V.shape[1]>=kc for p,V in S.values()):# the seat's official result is met better with them than without: they vote differently, their columns are the same
                ot=[o_[0] for o_ in odd if o_[1]=='unlike'];Zo=sum(V.sum(0)[:kc] for p,V in S.values());Zw=Zo+sum(np.array([b['v'] for b in P[a_]['B']]).sum(0)[:kc] for a_ in ot);qo,qw=q3(Zo),q3(Zw)
                if max(qw)<=1.003 and min(qw)>.9 and min(qw)>min(qo)+.02:
                    print('  kept, though they vote differently:',g,ot,[round(x,3) for x in qo],'→',[round(x,3) for x in qw]);odd=[o_ for o_ in odd if o_[1]!='unlike']
                    for a_ in ot:S[a_]=(P[a_],np.array([b['v'] for b in P[a_]['B']]))
            # columns nobody uses (sheets with a fixed number of columns), then NOTA as the last one
            if S:
                kk={a:V.shape[1] for a,(p,V) in S.items()}
                for a,(p,V) in list(S.items()):
                    k=V.shape[1];nota=None
                    if k>kc:
                        z=[j for j in range(k) if V[:,j].sum()==0]
                        if no and k==kc+1:nota=V[:,-1];V=V[:,:-1];KP[a]=KP[a][:-1]
                        elif len(z)>=k-kc:# drop unused ones from the right
                            dr=set(sorted(z,reverse=True)[:k-kc]);KP[a]=[j for j in range(k) if j not in dr];V=V[:,KP[a]]
                        elif no and sum(j<k-1 for j in z)>=k-kc-1:nota=V[:,-1];V=V[:,:-1];z=[j for j in range(k-1) if V[:,j].sum()==0];dr=set(sorted(z,reverse=True)[:k-1-kc]);KP[a]=[j for j in range(k-1) if j not in dr];V=V[:,KP[a]]
                        elif kind=='AE' and k<=kc+3:# rejected votes, NOTA … among the candidates: told apart by the official totals
                            m_,r_=match(V.sum(0),[c[2] for c in of]);re_=[j for j in range(k) if j not in m_]
                            if any(V[:,j].sum()>max(60,.03*V.sum()) and not (no and abs(V[:,j].sum()-no[0]*r_)<.15*no[0]*r_) for j in re_):odd.append((a,'k',k,'of',kc));del S[a];continue
                            if no:nota=V[:,min(re_,key=lambda j:abs(V[:,j].sum()-no[0]*r_))]
                            KP[a]=sorted(m_);V=V[:,KP[a]]
                        else:odd.append((a,'k',k,'of',kc));del S[a];continue
                    if no and nota is None:# among the numbers after the candidates
                        L=min((len(b['e']) for b in p['B']),default=0)
                        if L:
                            E=np.array([b['e'][:L] for b in p['B']]);sh=no[0]/sum(c[2] for c in of)*V.sum();q=[abs(E[:,j].sum()-sh) for j in range(L)];j=int(np.argmin(q));nota=E[:,j] if E[:,j].sum()<6*sh+30 and (E[:,j]<=p['B'][0]['t']+3000).all() else None
                    S[a]=(p,V,nota);T+=V.sum(0);N+=0 if nota is None else int(nota.sum())
            if not S:res.append((g,'nothing',odd));continue
            NQ=[hdr.nz(c[0]) for c in of];QS=[]
            for a in S:
                h=HD.get(a)
                if h and sum(len(z)>3 for z in h)>=.6*len(h):
                    h=[h[j] for j in KP[a]];x=np.array([[fuzz.token_set_ratio(hdr.nz(z),n) if len(z)>3 else 0 for n in NQ] for z in h])
                    if x.shape[0]==len(T):QS.append(x)
            Q=np.median(QS,0) if QS else None;m,r=match(T,[c[2] for c in of],Q);
            if Q is not None:# names printed on a scan can sit over the wrong column: then one of the first three would have next to no votes
                m2,_=match(T,[c[2] for c in of]);lowest=lambda m:min((T[i]/max(1,of[j][2])/max(r,.01) for i,j in m.items() if j<3 and of[j][2]>.05*sum(c[2] for c in of)),default=0)
                if lowest(m)<.1 and lowest(m2)>.5:m=m2;QS=[];Q=None
            seen=None if Q is None else round(float(np.mean([Q[i,j]>=70 for i,j in m.items()])),2)
            inv={j:i for i,j in m.items()};rt=[round(float(T[inv[j]]/max(1,c[2])),3) if j in inv else 0 for j,c in enumerate(of[:3])]
            # does every segment follow the same order: how far its shares are from the seat's
            OUT[g]=dict(of=of,no=no,map=m,S=S,T=T,N=N,read=seen);res.append((g,kr if not sh else f'{kc} of {kr}',round(float(T.sum()/sum(c[2] for c in of)),3),rt,'NOTA %.2f'%(N/no[0]) if no else '',odd,'names '+str(seen),{a:len(S[a][0]['B']) for a in S} if kind=='GE' else ''))
        pickle.dump(OUT,open(D+f'mt_{d}.pkl','wb'),4)
        good=lambda x:len(x)>5 and all(.985<=q<=1.0008 for q in x[3]) and not x[5]
        ok=[x for x in res if good(x)];print('==',d,kind,'seats',len(res),'fully right',len(ok),'booths',sum(len(p['B']) for p in P.values() if p))
        for x in res:
            if not good(x):print('  ',*[(str(q)[:130]) for q in x])
