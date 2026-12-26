# corrected names: name(state, old, votes) ; clean(state, name) for entries that are no names
import sys,re,pickle,collections as C,os
B='./'
_a=sys.argv;sys.argv=['x',B];sys.path[:0]=[B,B+'au'];import ro,v1,pyarrow.parquet as pq,pandas as pd;sys.argv=_a
import tl;from tl2 import spell,okh
R=ro.Ro();R.D=pickle.load(open(B+'out/rod.pkl','rb'));R.dev=v1.rom
DV=re.compile('[\u0900-\u097f]');SP=re.compile(r'[\s.,/()\-:;‘’“”"\'`_|*\u200b-\u200f\xa0]+');DG={0x966+i:str(i) for i in range(10)}
tc=lambda s:' '.join(w[:1].upper()+w[1:].lower() for w in re.sub(r'\s+',' ',str(s).replace('.',' ')).split())
P=pickle.load(open(B+'au/nm1.pkl','rb'));W={}
import ml as _ml,ml2
_k=pd.read_csv(B+'dl2/kl/trend_detailed_results_2025.csv',dtype=str,usecols=['LB_Type','LB_Code','Ward_No','Candidate_Name','Votes']);_k=_k[_k.LB_Type.isin(['Grama Panchayat','Municipality','Corporation'])];_k['v']=pd.to_numeric(_k.Votes,errors='coerce').fillna(0).astype(int);_k=_k.sort_values('v',ascending=False).drop_duplicates(['LB_Type','LB_Code','Ward_No'])
P['kl']=C.defaultdict(set);KLV=C.defaultdict(set)
for _n,_v in zip(_k.Candidate_Name,_k.v):P['kl'][_ml.name(_n)].add(_n);KLV[_ml.name(_n),int(_v)].add(_n)
P['kl']=dict(P['kl'])
def toks(h):
    h=h.translate(DG).replace('\u200d','').replace('\u200c','');h=re.sub('([\u0900-\u097f])[0oO॰](?=[\u0900-\u097f])',r'\g<1>0 ',h);h=re.sub('([\u0900-\u097f]) +0(?= |$)',r'\g<1>0 ',h)
    return [t for t in SP.split(h) if t]
# how often each Hindi word is used, and which common words an English spelling can stand for
FQ=C.Counter()
for _s,_d in P.items():
    if _s=='kl':continue
    for _h in {h for H in _d.values() for h in H}:FQ.update(set(toks(_h)))
INV=C.defaultdict(set)
for _s,_d in P.items():
    if _s=='kl':continue
    for _n,_H in _d.items():
        _a=_n.lower().split()
        for _h in _H:
            _b=toks(_h)
            if len(_a)==len(_b):
                for _x,_y in zip(_a,_b):
                    if FQ[_y]>=20:INV[re.sub('[^a-z]','',_x)].add(_y)
NAS=re.compile('[ंँ]|[नम]\u094d')
def lev(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,z in enumerate(b,1):q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=z)))
        p=q
    return p[-1]
def slip(y,x):
    """the source word is a rare misspelling of a common name that x spells properly"""
    for w in INV.get(re.sub('[^a-z]','',x.lower()),()):
        if NAS.sub('',w)==NAS.sub('',y) and spell(w,x)[1]==False:return True
        if w[0]==y[0] and FQ[y]*8<=FQ[w] and lev(y,w)<=(1 if len(w)<5 else 2) and spell(w,x)[1]==False:return True
    return False
def sp(y,x):
    k=(x.lower(),y)
    if k not in W:
        n,c=spell(y,x);n=re.sub('[0-9]','',n) if c else n
        if c and n and slip(y,x):n,c=x,False
        W[k]=(n,c)
    return W[k]
def corr(site,h):
    if re.search('[\u0d00-\u0d7f]',h):return ml2.name(h)
    a=site.split();b=toks(h)
    if len(a)!=len(b):b=[t for t in b if DV.search(t) and not re.fullmatch('[\u093e-\u094d\u0900-\u0903\u093c]+',t)]
    if len(a)!=len(b):
        w,l=''.join(b),''.join(a)
        if tl.good(tl.fix(w),l) and okh(w,l):return re.sub('(?<=[a-z])aa','a',site)
        a=[R.w(t) for t in b]
    o=[]
    for x,y in zip(a,b):
        n,c=sp(y,x)
        if n:o.append(n[:1].upper()+n[1:] if c or not x[:1].isupper() else x)
    r=' '.join(o);r=re.sub('(?<=[a-z])aa','a',r);site=re.sub('(?<=[a-z])aa','a',site);return site if re.sub('[^a-z]','',r.lower())==re.sub('[^a-z]','',site.lower()) else r
IX={}
def index(s):
    I=C.defaultdict(set)
    def ad(n,l,v):
        if isinstance(n,str) and DV.search(n):
            v=int(v) if v==v and v is not None and str(v)!='' else 0
            for k in {R(n)}|({tc(l),R(l)} if isinstance(l,str) and l else set()):I[k,v].add(n)
    if s=='up':
        for L in pickle.load(open(B+'out/v1a.pkl','rb'))[1].values():
            for x in L:
                if x['w']:ad(x['w'][0],x['w'][1],float(x['v'] or 0))
                for y in(x.get('r'),x.get('o')):
                    if y:
                        try:v=int(float(str(y[1]).replace(',','')))
                        except Exception:v=0
                        ad(y[0],None,v)
    elif s=='br':
        w,_,o=pickle.load(open(B+'out/v2.pkl','rb'))
        def rr(r):
            if r:
                ad(r.get('w'),None,r.get('v') or 0)
                if r.get('r'):ad(r['r'][0],None,r['r'][1])
        for L in w.values():
            for x in L:
                rr(x.get('r21'));rr(x.get('sar'));[rr(z[1]) for z in x['wards']]
                if x.get('o'):ad(x['o'][0],None,x['o'][1])
        for L in o.values():
            for z in L:rr(z[3])
    else:
        n={'rj':'rajasthan','jh':'jharkhand','uk':'uttarakhand','hr':'haryana'}[s];f=B+f'dl/in-rolls__local_elections/data/master/master_{n}.parquet';c=[x for x in('winner','winner_latin','votes','runner_up','runner_up_votes') if x in pq.ParquetFile(f).schema_arrow.names]
        d=pd.read_parquet(f,columns=c)
        for a,b,v in zip(d.winner,d.winner_latin,d.votes if 'votes' in d else [0]*len(d)):ad(a,b,v)
        if 'runner_up' in d:
            for a,v in zip(d.runner_up,d.runner_up_votes if 'runner_up_votes' in d else [0]*len(d)):ad(a,None,v)
    return I
ST=C.Counter();CH=C.Counter();LEFT=C.Counter();MEMO={}
def name(s,n,v=0):
    if s not in P or not n:return n
    if (s,n) in MEMO and MEMO[s,n] is not None:r=MEMO[s,n]
    else:
        H=P[s].get(n)
        if not H:ST[s,'other source']+=1;return n
        z={corr(n,h) for h in H}-{''}
        if len(z)==1:r=MEMO[s,n]=next(iter(z))
        elif not z:r=n
        else:
            MEMO[s,n]=None
            if s not in IX:IX[s]=KLV if s=='kl' else index(s)
            h=IX[s].get((n,int(v or 0)),set());y={corr(n,q) for q in h}-{''}
            if len(y)==1:r=next(iter(y))
            else:
                # the commoner reading, when nearly every use of this spelling has it
                ST[s,'undecided']+=1;LEFT[s,n]+=1;r=n
    if r!=n:ST[s,'corrected']+=1;CH[s,n,r]+=1
    else:ST[s,'kept']+=1
    return r
VAC=re.compile(r"(?i)^(vacant|rikt|ri thum|ri kta|rikta|seat vacent|vacent|yet to be elected|to be elected|not elected|no candidate|no elected|non elected seats|no election|khali|nota)$",re.I)
NO=re.compile(r"(?i)^(nan|na|nil|none|null|other panchayat|wardmember|memberv?|panchayat|dereservation|1 cym|vacant or not listed|panchayat \w+|\w+ ?taluka ?panchayat|tdo\b.*|talati\b.*|vahivatdar.*|administrator.*|prashas\w*.*|\W*)$",re.I)
def clean(s,n,role=''):
    """'' = no name known, 'Vacant' = the list says the seat is empty"""
    if not isinstance(n,str):return n
    m=n.strip()
    if VAC.match(m):return 'Vacant'
    if NO.match(m) and not(role!='office' and re.match(r'(?i)talati|panchayat \w+$',m)):return ''
    if s!='mh' and re.match(r'(?i)late ',m) or (s=='as' and re.search(r'(?i) late$',m)):return ''
    m=re.sub(r'\s*\((?:uncontest\w*|continuing[^)]*|unopposed)\)','',m,flags=re.I);m=re.sub(r'(?i) gramn? panchayat .*$','',m)
    m=re.sub(r'(?i)^(?:m[oau]{0,2}u?|moh) ?0 ?(?=[A-Za-z])','Mohd ',m) if re.match(r'(?i)^m[oau]{0,2} ?0',m) else m
    m=re.sub(r'(?i)(?<= )m[ou] ?0 ?(?=[A-Za-z])','Mohd ',m);m=re.sub(r'(?i)^ku ?0 ?(?=[a-z])','Ku ',m);m=re.sub(r'(?i)^pro0 ','Prof ',m);m=re.sub(r'(?<=[a-z])0(?=[a-z])','o',m)
    m=re.sub(r'^\d+ +','',m);m=re.sub(r'\s*[-(]?\s*\d+\s*\)?\s*$','',m);m=re.sub(r'(?<=[a-z])\d(?=[a-z])','',m);m=re.sub(r'\s*[-(]+\s*$','',m)
    return ' '.join(w[:1].upper()+w[1:] for w in m.split())
if __name__=='__main__':
    part=int(sys.argv[1]);import random
    CL=C.Counter()
    for i in range(3):
        for s,v in pickle.load(open(B+f'au/cvx{i}.pkl','rb')).items():
            if (s in('up',),s in('br','jh','hr'),s not in('up','br','jh','hr'))[part]:
                for d,g,b,e,e2,m,my,o in v:
                    for r in(e,e2):
                        if r:
                            for a,z in((1,2),(4,5)):
                                if len(r)>a and isinstance(r[a],str) and r[a]:
                                    n=name(s,r[a],r[z] if len(r)>z and isinstance(r[z],int) else 0);q=clean(s,n)
                                    if q!=n:CL[s,n,q]+=1
                    for x in m or []:
                        if len(x)>1 and isinstance(x[1],str) and x[1]:
                            n=name(s,x[1],x[2] if len(x)>2 and isinstance(x[2],int) else 0);q=clean(s,n)
                            if q!=n:CL[s,n,q]+=1
                    if isinstance(o,list) and isinstance(o[0],str) and o[0]:
                        q=clean(s,o[0],'office')
                        if q!=o[0]:CL[s,o[0],q]+=1
    print(part,dict(ST));print('undecided',LEFT.most_common(12));random.seed(5);L=list(CH.items());print('sample',[(a[1],a[2],k) for a,k in random.sample(L,min(60,len(L)))]);print('cleaned',len(CL),sum(CL.values()),[(a,k) for a,k in CL.most_common(12)],random.sample(list(CL),min(40,len(CL))))
    pickle.dump((dict(CH),dict(CL),dict(LEFT)),open(B+f'au/nm4_{part}.pkl','wb'))
