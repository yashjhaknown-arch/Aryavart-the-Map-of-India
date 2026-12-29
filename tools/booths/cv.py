# every source → raw/<state><election>.pkl, the form the packing scripts read. election: 2014 or 2010v (v = Vidhan Sabha)
import sys,csv,glob,re,pickle,json,collections,os
sys.path[:0]=['work/b14','work/booth']
import numpy as np,off,mt,kd,hdr
from rapidfuzz import fuzz
B='work/';RAW=B+'booth/raw/';LS=mt.LS;NM=mt.NM;STN=mt.STN
FULL,INV=pickle.load(open(B+'b14/party.pkl','rb'))
EX={'IND':'Independent','PRAP':'Praja Rajyam Party','KJP':'Karnataka Janata Paksha','MNM':'Makkal Needhi Maiam','JNJP':'Jannayak Janta Party','MUL':'Indian Union Muslim League','HAMS':'Hindustani Awam Morcha (Secular)','AUDF':'Assam United Democratic Front','ADS':'Apna Dal (Soneylal)','BDJS':'Bharath Dharma Jana Sena','NINSHAD':'Nirbal Indian Shoshit Hamara Aam Dal','VSIP':'Vikassheel Insaan Party','AMMK':'Amma Makkal Munnettra Kazagam','JCC(J)':'Janta Congress Chhattisgarh (J)','BTP':'Bharatiya Tribal Party','JAPL':'Jan Adhikar Party (Loktantrik)','GPP':'Gujarat Parivartan Party','JSS':'Jan Surajya Shakti','KNMK':'Kongunadu Munnetra Kazhagam','RaLtP':'Rashtriya Loktantrik Party','RLTP':'Rashtriya Loktantrik Party','BSRCP':'Badavara Shramikara Raitara Congress Party','RLSP':'Rashtriya Lok Samta Party','AJP':'Asom Jatiya Parishad','LIP':'Lok Insaaf Party','PPOP':"People's Party of Punjab",'GOJAM':'Gorkha Janmukti Morcha','AAP':'Aam Aadmi Party','SUCI(C)':'Socialist Unity Centre of India (Communist)','SUCI':'Socialist Unity Centre of India (Communist)','INL':'Indian National League','KEC(J)':'Kerala Congress (Jacob)','KEC(B)':'Kerala Congress (B)','KEC(M)':'Kerala Congress (M)','LJD':'Loktantrik Janata Dal','MAG':'Maharashtrawadi Gomantak Party','HSPDP':"Hill State People's Democratic Party",'ASDC':'Autonomous State Demand Committee','UKKD':'Uttarakhand Kranti Dal','PDF':"People's Democratic Front",'LJP':'Lok Jan Shakti Party','LJNSP':'Lok Jan Shakti Party','HJCBL':'Haryana Janhit Congress (BL)','PDA':"People's Democratic Alliance",'INPT':'Indigenous Nationalist Party of Twipra','JASPA':'Jai Samaikyandhra Party','MCPI':'Marxist Communist Party of India (United)'}
def party(a):
    a=a.strip()
    if a in EX:return EX[a]
    if a in INV:return INV[a]
    if a in FULL:return re.sub(r'\s+',' ',FULL[a][0]).strip()
    return a
def nice(s):
    s=re.sub(r'\s+',' ',s.replace('_',' ')).strip(' .,');return s.title().replace("'S","'s") if s.isupper() else s
def put(st,key,S,src):# S: ac → (candidates official, votes booths×candidates, booths [(no,name)], rows left out)
    o=[];mp={}
    for ac in sorted(S):
        C,V,b,bad=S[ac];i=f'{st}-{ac}';n=NM.get(i,f'Seat {ac}')
        ot=[j for j,c in enumerate(C) if c[1]=='OTH']
        if ot:# only the first three are known by name: the others go into one column
            ke=[j for j in range(len(C)) if j not in ot];V=np.asarray(V);V=np.column_stack([V[:,ke],V[:,ot].sum(1)]);C=[C[j] for j in ke]+[('Other candidates','',0)]
        o.append(dict(n=f'{n}|{ac}',c=[(nice(c[0]),party(c[1])) for c in C],b=[(str(x),nm or None,None,None,None,None) for x,nm in b],v=np.asarray(V,np.int32),dup=0,bad=int(bad),t='x'));mp[f'{key}|{st}|{n}|{ac}']=dict(ac=i,pc=f'{st}-ls-{LS[i]}')
    pickle.dump(o,open(RAW+f'{st}{key}.pkl','wb'),4);f=B+'booth/map2_b14.json';M=json.load(open(f)) if os.path.exists(f) else {};M.update(mp);json.dump(M,open(f,'w'))
    print(key,st,'segments',len(o),'booths',sum(len(x['b']) for x in o),'votes',sum(int(x['v'].sum()) for x in o),'named',sum(1 for x in o for y in x['b'] if y[1]),flush=True)
def label(s,ok=True):# the words of a row that are the name of the booth
    s=re.sub(r'\s+',' ',s or '').strip(' .,-|:/');s=re.sub(r'^\(?\d+(?:\s*[/\-.]\s*\d+)?\)?\s*[-–./)]*\s*','',s)
    if not s or not ok:return None
    if re.search('[\u0900-\u0dff]',s):
        return s if len(re.findall('[\u0900-\u0dff]',s))>4 else None
    a=re.sub(r'[^A-Za-z]','',s);return s if len(a)>=4 and len(a)>.5*len(s.replace(' ','')) and not re.search(r'total|initial|returning|officer|sheet|create pdf',s,re.I) else None
CNT=None
def expect(i):# polling stations of the seat in the list of 2017
    global CNT
    if CNT is None:CNT=collections.Counter((s,a) for s,a,*_ in pickle.load(open(B+'out12/ps.pkl','rb')))
    s,a=i.split('-');return CNT[(s,int(a))]
def frommt(d,key,names=False,low=.8,cut=False):
    st=d[:2];O=pickle.load(open(B+f'b14/mt_{d}.pkl','rb'));P=pickle.load(open(B+f'b14/par_{d}.pkl','rb'));S={};no=[]
    for g,x in O.items():
        of,m,T=x['of'],x['map'],x['T'];inv={j:i for i,j in m.items()};rt=[T[inv[j]]/max(1,of[j][2]) if j in inv else 0 for j in range(min(3,len(of)))];whole=T.sum()/max(1,sum(c[2] for c in of))
        # a seat counts when the first three fit the official result, or, if some sheets are missing, fall short by the same share
        if not all(q<=1.03 for q in rt[:2]) or 'v' in key and min(rt[:2])<.35 or rt[-1]>1.07 or max(rt[:2])-min(rt[:2])>(.12 if d not in CUT else .5):no.append((g,[round(float(q),3) for q in rt]));continue
        part=[a for a,(p,V,nota) in x['S'].items() if cut and len(p['B'])<.72*expect(f'{st}-{a}')]
        if part:no.append((g,'cut',part))
        cols=sorted(m,key=lambda i:-of[m[i]][2]);C=[of[m[i]] for i in cols];big=np.array([of[m[i]][2] for i in cols])/sum(c[2] for c in of)
        for a,(p,V,nota) in x['S'].items():
            if a in part:continue
            W=V[:,cols];t=W.sum();sh=W.sum(0)/max(1,t)
            if len(x['S'])>1 and ((sh>.3)&(big<.02)).any():no.append((a,'odd column',[(round(float(s),2),round(float(b),3)) for s,b in zip(sh,big) if s>.3 and b<.02]));continue
            S[a]=(C,W,[(b['ps'] if b.get('ps') is not None else j+1,label(b['lab'],names)) for j,b in enumerate(p['B'])],len(p['bad']) if p['SH'] and p['SH'][0]!='fronts' else 0)
    F=collections.defaultdict(list)
    for a,q in P.items():
        if q and q['SH'] and q['SH'][0]=='fronts':F[LS[f'{st}-{a}']].append(a)
    for g,acs in F.items():# only three columns are printed: Left, Congress and BJP fronts
        of=[c for c in off.GE[(STN[st],int(key[:4]),g,'0')] if c[1]!='NOTA'];T=sum(np.array([b['v'] for b in P[a]['B']]).sum(0) for a in acs);m,r=mt.match(T,[c[2] for c in of[:4]]);print('   fronts',g,[(of[m[i]][1],round(float(T[i]/of[m[i]][2]),3)) for i in range(3)],len(acs))
        for a in acs:S[a]=([of[m[i]] for i in range(3)],np.array([b['v'] for b in P[a]['B']]),[(b['ps'],label(b['lab'],True)) for b in P[a]['B']],0)
    if d=='au14':# a scan that could not be read to more than a third is left out
        for a in list(S):
            if len(S[a][1])<.35*expect(('ts-%d'%a) if a<120 else 'ap-%d'%(a-119)):no.append((a,'little read',len(S[a][1])));del S[a]
    for a in list(S):# every candidate with the same number of votes: a trial sheet, no result
        sh=S[a][1].sum(0)/max(1,S[a][1].sum())
        if len(sh)>5 and sh.min()*len(sh)>.6:no.append((a,'trial sheet'));del S[a]
    if st=='au':# Telangana's seats were 1 to 119 of Andhra Pradesh
        put('ts',key,{a:x for a,x in S.items() if a<120},d);put('ap',key,{a-119:x for a,x in S.items() if a>=120},d)
    else:put(st,key,S,d)
    print('   left out',no[:14]);return S
def csvs(st,key,A,kind):# A: ac → (column names, booths [(no,name)], votes): columns named by the official sums of the seat
    yy=int(key[:4]);OF=off.AE if kind=='AE' else off.GE;G=collections.defaultdict(list);S={};no=[]
    for a in A:G[LS[f'{st}-{a}'] if kind=='GE' else a].append(a)
    good=0
    for g,acs in sorted(G.items()):
        o=OF.get((STN[st],yy,g,'0'))
        if not o:no.append((g,'no official'));continue
        of=[c for c in o if c[1]!='NOTA'];k=max(A[a][2].shape[1] for a in acs);T=np.zeros(k)
        for a in acs:T[:A[a][2].shape[1]]+=A[a][2].sum(0)
        N=next((A[a][0] for a in acs if A[a][0] and len(A[a][0])==k),None);Q=None
        if N:Q=np.array([[fuzz.token_set_ratio(hdr.nz(n[0] if isinstance(n,tuple) else n),hdr.nz(c[0])) for c in of] for n in N])
        m,r=mt.match(T,[c[2] for c in of],Q,not N);inv={j:i for i,j in m.items()};rt=[T[inv[j]]/max(1,of[j][2]) if j in inv else 0 for j in range(min(3,len(of)))]
        if N:
            w=[(N[i],of[j][0],int(T[i]),of[j][2]) for i,j in m.items() if Q[i,j]<60 and Q[i].max()>=80]
            if w:print('   name differs',g,w[:3])
        if not all(.3<q<=1.03 for q in rt[:2]) or max(rt[:2])-min(rt[:2])>.12:no.append((g,[round(float(q),2) for q in rt]));continue
        good+=all(q>.97 for q in rt[:2]);cols=sorted(m,key=lambda i:-of[m[i]][2])
        for a in acs:
            V=A[a][2];c=[i for i in cols if i<V.shape[1]];S[a]=([of[m[i]] for i in c],V[:,c],A[a][1],0)
    put(st,key,S,'csv');print('   seats right',good,'of',len(G),'left out',no[:20]);return S
R='work/india-religion-politics/';G=B+'b14/git/datameet_india-election-data/'
def hindi(s):
    s=(s or '').strip();s=kd.uni(s) if kd.krutidev(s) else s;return re.sub(r'^\d+\s*[-–.,/)]+\s*(?=\D)','',s)
def up_wide(f):# the hand-made list: s,p,v by candidate number
    A=collections.defaultdict(dict)
    for r in csv.DictReader(open(f,encoding='utf-8',errors='replace')):
        try:ac=int(r['constituency_id'])
        except Exception:continue
        b=(r['booth_id'] or '').strip()
        if not b:continue
        v={}
        for j in range(1,42):
            s,x=r.get(f's{j}'),r.get(f'v{j}')
            if x and re.fullmatch(r'\s*\d+\s*',x):v[int(s) if s and re.fullmatch(r'\s*\d+\s*',s) else j]=int(x)
        if v:
            x=(hindi(r['booth_name']),v);k=b
            while k in A[ac] and A[ac][k]!=x:k+=' '# two booths under one number
            A[ac][k]=x
    o={}
    for a,d in A.items():
        k=max(max(v) for _,v in d.values());V=np.zeros((len(d),k+1),int);b=[]
        for i,(n,(nm,v)) in enumerate(d.items()):
            b.append((n.strip(),nm))
            for s,x in v.items():V[i,s]=x
        o[a]=(None,b,V[:,1:])
    return o
def up14():
    o={}
    for f in glob.glob(G+'parliament-elections/election2014/booth-wise-results/uttar-pradesh/*.csv'):
        a=int(re.sub(r'\D','',f.split('/')[-1]));r=list(csv.reader(open(f,encoding='utf-8-sig',errors='replace')));h=next(i for i,x in enumerate(r) if x and x[0]=='Part No');c=[j for j,x in enumerate(r[h]) if re.match(r'\s*\d+\s*-',x) and not re.search(r'none of',x,re.I)];b=[];V=[]
        for x in r[h+1:]:
            if len(x)>max(c) and re.fullmatch(r'\d+\w?',x[0].strip()):b.append((x[0].strip(),x[1].strip()));V.append([int(x[j]) if x[j].strip().isdigit() else 0 for j in c])
        if V:o[a]=([re.sub(r'^\s*\d+\s*-\s*','',r[h][j]) for j in c],b,np.array(V))
    return o
def gj14():
    import tarfile,io
    t=tarfile.open(G+'parliament-elections/election2014/booth-wise-results/gujarat.csv.tgz');A=collections.defaultdict(lambda:collections.defaultdict(dict))
    for r in csv.DictReader(io.TextIOWrapper(t.extractfile(t.getmembers()[0]),encoding='utf-8',errors='replace')):
        if re.search('none of',r['candidate'],re.I):continue
        try:A[int(r['ac'])][r['booth']][(r['candidate'],r['party'])]=int(float(r['votes'] or 0))
        except ValueError:pass
    o={}
    PCs=collections.defaultdict(set)
    for a,d in A.items():
        for v in d.values():PCs[LS.get(f'gj-{a}')]|=set(v)
    PCs={k:sorted(v) for k,v in PCs.items()}
    for a,d in A.items():
        c=PCs[LS[f'gj-{a}']];o[a]=(c,[(b,None) for b in d],np.array([[v.get(x,0) for x in c] for v in d.values()]))
    return o
CUT={'wb14s','dl14'}
def each(st,key,A,kind,low=.3,lead=None,byp=False):# A: ac → (candidate names, booths, votes): every sheet has its own column order, so every sheet is matched by its names and sums
    yy=int(key[:4]);OF=off.AE if kind=='AE' else off.GE;S={};no=[];T=collections.defaultdict(collections.Counter);off_={}
    NOTA=re.compile(r'^\s*nota\b|none of (the )?a[bv]o?[bv]e|^none\b|rejected|tendered',re.I)
    for a,(N,b,V) in sorted(A.items()):
        g=LS[f'{st}-{a}'] if kind=='GE' else a;o=OF.get((STN[st],yy,g,'0')) or (lead and lead(a))
        if not o:no.append((a,'no official'));continue
        of=[c for c in o if c[1]!='NOTA'];off_[g]=of;k=[j for j,n in enumerate(N) if not NOTA.search(n)];V=np.array(V)[:,k];n=[N[j] for j in k]
        if not n:no.append((a,'no columns'));continue
        Q=np.array([[max(fuzz.token_set_ratio(hdr.nz(x),hdr.nz(c[0])),fuzz.token_sort_ratio(hdr.nz(x),hdr.nz(c[0]))) if len(x)>3 else 0 for c in of] for x in n]) if not byp else np.array([[100 if x==c[1] and c[1]!='IND' else 0 for c in of] for x in n]);m,r=mt.match(V.sum(0),[c[2] for c in of],Q,False)
        if not byp:# some sheets of the source carry the names in the order of the result, not of the ballot: sums that all agree decide
            O=np.array([c[2] for c in of],float);T1=V.sum(0).astype(float);m2,_=mt.match(T1,O);mis=lambda m:sum(abs(T1[i]-r*O[j]) for i,j in m.items())/max(1,T1.sum())
            if mis(m2)<.02 and mis(m2)<.5*mis(m) and any(m2.get(i)!=j for i,j in m.items() if T1[i]>.004*T1.sum()):
                no.append((a,'named by sums',round(mis(m),3),round(mis(m2),3)));m=m2
        lost=V.sum()-V[:,list(m)].sum()
        if lost>.02*V.sum():no.append((a,'columns without a candidate',int(lost)));continue
        w=[] if byp else [(n[i],of[j][0]) for i,j in m.items() if Q[i,j]<45 and V[:,i].sum()>.05*V.sum()]
        c=sorted(m,key=lambda i:-of[m[i]][2]);S[a]=([of[m[i]] for i in c],V[:,c],b,0)
        for i,j in m.items():T[g][j]+=int(V[:,i].sum())
        if w:no.append((a,'other name',w[:2]))
    dr=set();rt={}
    for g,of in off_.items():
        q=[T[g][j]/max(1,of[j][2]) for j in range(min(2,len(of)))];rt[g]=[round(x,3) for x in q];z=np.array([[T[g][j],of[j][2]] for j in range(len(of))],float);cs=float((z[:,0]*z[:,1]).sum()/np.sqrt((z[:,0]**2).sum()*(z[:,1]**2).sum()+1e-9))
        if not all(low<x<=1.03 for x in q) or max(q)-min(q)>.12 or cs<.985:dr.add(g)
    for a in list(S):
        if (LS[f'{st}-{a}'] if kind=='GE' else a) in dr:del S[a]
    put(st,key,S,'each');print('   seats',len(off_),'right',sum(1 for g,q in rt.items() if all(.985<=x<=1.003 for x in q)),'dropped',[(g,rt[g]) for g in sorted(dr)][:20],'notes',len(no),no[:8],'BY SUMS',[x for x in no if x[1]=='named by sums']);return S
NOTA=re.compile(r'^\s*nota\b|none of (the )?a[bv]o?[bv]e|^none\b|rejected|tendered',re.I)
def ballot(st,key,A,own=()):# Lok Sabha: the candidates stand in the same order in every segment of a seat. A: ac → (names, booths, votes, numbers of the columns)
    yy=int(key[:4]);S={};no=[];G=collections.defaultdict(list);rt={};chk={}
    for a in A:G[LS[f'{st}-{a}']].append(a)
    cos=lambda x,y:float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()+1e-9))
    for g,acs in sorted(G.items()):
        of=[c for c in off.GE[(STN[st],yy,g,'0')] if c[1]!='NOTA'];O=np.array([c[2] for c in of],float);kk=len(of);W=np.zeros((60,kk));Z={}
        for a in acs:
            N,b,V,nr=A[a];k=[j for j,n in enumerate(N) if not NOTA.search(n)];V=np.array(V)[:,k];n=[N[j] for j in k];r=[nr[j] for j in k]
            Q=np.array([[max(fuzz.token_set_ratio(hdr.nz(x),hdr.nz(c[0])),fuzz.token_sort_ratio(hdr.nz(x),hdr.nz(c[0]))) if len(x)>3 and not re.match(r'candidate \d',x,re.I) else 0 for c in of] for x in n]);Z[a]=(V,Q,r,n,b)
            i,j=mt.LSA(-Q)
            for x,y in zip(i,j):
                if Q[x,y]>=75 and r[x]<60:W[r[x],y]+=1 if len(n)>=.8*kk else .01 # a sheet with few columns may carry the names of its second page
        i,j=mt.LSA(-W);ord_={int(x):int(y) for x,y in zip(i,j) if W[x,y]>0}
        if len(ord_)<.5*kk:# no names at all in this seat: the sums of the columns decide
            T=np.zeros(60)
            for V,Q,r,n,b in Z.values():
                for q,x in zip(r,V.sum(0)):
                    if q<60:T[q]+=x
            m,_=mt.match(T,O);ord_={int(x):int(y) for x,y in m.items() if T[x]>0};no.append((g,'by sums'))
        T=np.zeros(kk)
        for a,(V,Q,r,n,b) in Z.items():
            i,j=mt.LSA(-Q);m1={int(x):int(y) for x,y in zip(i,j) if Q[x,y]>=70};m2={x:ord_[q] for x,q in enumerate(r) if q in ord_};sm=V.sum(0);f=[]
            for m in((m1,) if a in own else (m2,m1)):
                if len(set(m.values()))<len(m) or not m:continue
                z=np.zeros(kk)
                for x,y in m.items():z[y]=sm[x]
                f.append((sm[list(m)].sum()/max(1,sm.sum()),cos(z,O),m))
            f=[x for x in f if x[0]>.97]
            if not f:no.append((a,'columns without a candidate'));continue
            c=max(f,key=lambda x:x[1]) if len(f)==2 and abs(f[0][1]-f[1][1])>.25 else f[0] if len(f)==1 or f[0][2]==f[1][2] else max(f,key=lambda x:x[1])
            if sm.sum()<.35*O.sum()/7*(7/max(1,sum(1 for v in LS if v.startswith(st+'-') and LS[v]==g))):no.append((a,'few booths',len(b)));continue
            if c[1]<(.6 if a in own else .8):no.append((a,'unlike the seat',round(c[1],2)));continue
            m=c[2];cs=sorted(m,key=lambda x:-O[m[x]]);S[a]=([of[m[x]] for x in cs],V[:,cs],b,0)
            for x,y in m.items():T[y]+=sm[x]
        if T.sum()>0:
            m2,r2=mt.match(T[T>0],O);iz=np.where(T>0)[0];e1=np.abs(T-T.sum()/O.sum()*O).sum()/T.sum();e2=sum(abs(T[iz[i_]]-T.sum()/O.sum()*O[j_]) for i_,j_ in m2.items())/T.sum();chk[g]=(round(float(T.sum()/O.sum()),2),round(float(e1),3),round(float(e2),3),[(of[iz[i_]][1],of[j_][1]) for i_,j_ in m2.items() if iz[i_]!=j_ and O[j_]>.02*O.sum()][:3])
            if e2<.8*e1 and chk[g][3]:# the names of the source stand in the order of the result; the sums say whose column it is
                if e2>.035:
                    no.append((g,'seat dropped, names unsure'))
                    for a in acs:S.pop(a,None)
                    continue
                mv={int(iz[i_]):int(j_) for i_,j_ in m2.items()};T2=np.zeros(kk)
                for x,y in mv.items():T2[y]=T[x]
                T=T2;ix={id(c):k for k,c in enumerate(of)}
                for a in acs:
                    if a in S:
                        C,V,b,bad=S[a];nc=[mv.get(ix[id(c)]) for c in C];k=[j for j,x in enumerate(nc) if x is not None];k.sort(key=lambda j:-O[nc[j]]);S[a]=([of[nc[j]] for j in k],V[:,k],b,bad)
                no.append((g,'names put right by the sums'))
        ex=sum(1 for a in acs if a in S)/max(1,sum(1 for i in LS if i.startswith(st+'-') and LS[i]==g));q=[T[y]/O[y] for y in range(min(2,kk))];rt[g]=[round(float(x),3) for x in q]
        if not all(.55*ex<x<=1.03 for x in q) or max(q)-min(q)>.18:
            no.append((g,'seat dropped',rt[g]))
            for a in acs:S.pop(a,None)
    print('   check',{g:x for g,x in chk.items() if x[2]<.8*x[1]});put(st,key,S,'ballot');print('   seats',len(rt),'right',sum(1 for q in rt.values() if all(.985<=x<=1.003 for x in q)),rt,'notes',no[:30]);return S
def gjge(yy):
    A={a:(N,b,V,list(range(1,len(N)+1))) for a,(N,b,V) in gj(f'gujarat-{yy}-parliament-general').items()};own=set()
    if yy==2014:
        for a,(N,b,V) in gj14().items():
            if a not in A or LS[f'gj-{a}']!=1 and V.sum()>=.99*np.array(A[a][2]).sum():A[a]=([n[0] for n in N],b if a not in A or len(b)!=len(A[a][1]) else A[a][1],V,[99]*len(N));own.add(a)
    ballot('gj',str(yy),A,own)
def gj(el):
    import pandas as pd
    d=pd.read_pickle(B+'b14/hf/gj.pkl');d=d[d.election_id==el];o={}
    for a,g in d.groupby('ac_no'):
        nm=g.drop_duplicates('candidate_number').set_index('candidate_number').candidate.fillna('').astype(str);g=g.assign(k=g.serial_no.astype(str)+'|'+g.booth_id.fillna('').astype(str));bk=g.drop_duplicates('k');p=g.pivot_table(index='k',columns='candidate_number',values='votes',aggfunc='first',sort=False).reindex(bk.k).fillna(0)
        o[int(a)]=([nm.get(c,'') for c in p.columns],[(str(b),label(re.sub(r'\s*-\s*\d+$',lambda m:m[0],n)) if isinstance(n,str) else None) for b,n in zip(bk.booth_id,bk.station_name)],p.to_numpy().astype(int))
    return o
def mumbai():
    import pandas as pd
    d=pd.read_csv(G+'assembly-elections/booth-wise-results/mumbai2014.csv');o={}
    for a,g in d.groupby('ac'):
        bk=list(dict.fromkeys(g.booth.astype(str)));c=list(dict.fromkeys(g.candidate.fillna('').astype(str)));c=[x for x in c if not re.search(r'^(valid|total|rejected|tendered|nota|none|electors|turnout)',x.strip(),re.I)];p=g.assign(b=g.booth.astype(str)).pivot_table(index='b',columns='candidate',values='votes',aggfunc='sum',sort=False).reindex(index=bk,columns=c).fillna(0)
        o[int(a)]=(c,[(b,None) for b in bk],p.to_numpy().astype(int))
    return o
def up17():# the columns carry party names; independents are numbered
    import pandas as pd
    d=pd.read_csv(B+'b14/up17/upvidhansabha2017.csv');c=[x for x in d.columns if re.fullmatch(r'votes_\w+_17',x) and 'percent' not in x];o={}
    d=d[d.booth_id_17.notna()]
    for a,g in d.groupby('ac_id_09'):
        k=[x for x in c if g[x].notna().any()];V=g[k].fillna(0).to_numpy();t=g.turnout_17.fillna(0).to_numpy();ok=np.abs(V.sum(1)+g.nota_17.fillna(0).to_numpy()-t)<=np.maximum(5,.05*t);O=[c for c in off.AE.get(('Uttar_Pradesh',2017,int(a),'0'),[]) if c[1] not in('NOTA','IND')][:3];fit=lambda V:min((1-abs(1-V[:,k.index(f'votes_{c[1].lower()}_17')].sum()/c[2]) for c in O if f'votes_{c[1].lower()}_17' in k),default=0)
        if ok.any() and fit(V[ok])>fit(V)+.002:g=g[ok];V=V[ok] # rows that do not add up to the turnout were misread
        V=V.astype(int);o[int(a)]=([x[6:-3].upper() for x in k],[(str(b),None) for b in g.booth_id_17],V)
    return o
if __name__=='__main__':
    for w in sys.argv[1:]:
        if w=='up14':csvs('up','2014',up14(),'GE')
        elif w=='gj14':csvs('gj','2014',gj14(),'GE')
        elif w=='up17v':each('up','2017v',up17(),'AE',byp=True)
        elif w=='mh14v':each('mh','2014v',mumbai(),'AE')
        elif w in('gjx09','gjx14'):gjge(2000+int(w[3:]))
        elif w[:3]=='gjx':each('gj','20'+w[3:],gj(f"gujarat-20{w[3:5]}-{'assembly' if w.endswith('v') else 'parliament'}-general"),'AE' if w.endswith('v') else 'GE')
        elif w=='up09':csvs('up','2009',up_wide(R+'uploksabha2009/results.csv'),'GE')
        elif w=='up12v':csvs('up','2012v',up_wide(R+'upvidhansabha2012/results.csv'),'AE')
        else:frommt(w,'20'+w[2:4]+('v' if w[4:]=='v' or w[2:4] not in('09','14','19','24') else ''),names=w[:2] in('ml','mz','sk','au'),cut=w in CUT)
