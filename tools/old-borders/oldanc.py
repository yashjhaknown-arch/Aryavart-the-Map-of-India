# oldanc.py : where an old seat must lie: polling places, towns and today's seats that carry its name -> out12/old/anc.pkl
import pickle,sys,re,os,io,csv,zipfile,collections,time,numpy as np
from multiprocessing import Pool
B='./';sys.path.insert(0,B)
SN={'andhra pradesh':'ap','telangana':'ts','assam':'as','bihar':'br','goa':'ga','gujarat':'gj','haryana':'hr','himachal pradesh':'hp','jammu & kashmir':'jk','jammu and kashmir':'jk','karnataka':'ka','kerala':'kl','madhya pradesh':'mp','maharashtra':'mh','meghalaya':'ml','mizoram':'mz','odisha':'od','orissa':'od','punjab':'pb','rajasthan':'rj','sikkim':'sk','tamil nadu':'tn','tripura':'tr','uttar pradesh':'up','west bengal':'wb','chhattisgarh':'cg','uttarakhand':'uk','uttaranchal':'uk','nct of delhi':'dl','delhi':'dl','puducherry':'py','pondicherry':'py'}
SF=r'\b(north|south|east|west|central|rural|urban|city|town|cantonment|cantt|mufassil|sadar|uttar|dakshin|purba|paschim|purva|madhya|[ivx]+|[0-9]+|sc|st|assembly|constituency)\b'
def nz(s):
    s=re.sub(r'\(.*?\)',' ',str(s).lower());s=re.sub(r'[^a-z ]+',' ',s)
    for a,b in(('aa','a'),('ee','i'),('oo','u'),('ou','u'),('ph','f'),('chh','ch'),('sh','s'),('th','t'),('dh','d'),('bh','b'),('kh','k'),('gh','g'),('jh','j'),('w','v'),('y','i'),('z','j'),('q','k'),('ck','k')):s=s.replace(a,b)
    return re.sub(r'(.)\1+',r'\1',s)
j0=lambda s:nz(s).replace(' ','')
def base(n):return re.sub(r'\s+',' ',re.sub(SF,' ',re.sub(r'[-.]',' ',n),flags=re.I)).strip() or n
def split():
    P=collections.defaultdict(list);miss=collections.Counter()
    r=csv.reader(io.TextIOWrapper(zipfile.ZipFile(B+'dl13/ps/out.zip').open('out.csv'),encoding='utf8',errors='replace'));next(r)
    for q in r:
        s=SN.get(q[0].strip().lower())
        if not s:miss[q[0]]+=1;continue
        try:P[s].append((float(q[4]),float(q[3]),q[6]))
        except ValueError:pass
    print({k:len(v) for k,v in P.items()},miss);os.makedirs(B+'out12/old/ps',exist_ok=True)
    for k,v in P.items():pickle.dump(v,open(B+f'out12/old/ps/{k}.pkl','wb'))
def one(st):
    from scipy.spatial import cKDTree
    import pandas as pd
    o=pickle.load(open(B+f'out12/old/{st}_o.pkl','rb'));O=o['O'];h,w=O.shape;og=o['og'];Z,A,ids,_=pickle.load(open(B+f'out12/old/{st}_z.pkl','rb'));P=np.load(B+f'out12/old/{st}_p.npy');cl=np.cos(np.radians(o['y1']-o['r']*h/2));km=o['r']*111.2
    S=pickle.load(open(B+f'out12/old/ps/{st}.pkl','rb')) if os.path.exists(B+f'out12/old/ps/{st}.pkl') else []
    if st in('ap','ts') and os.path.exists(B+f"out12/old/ps/{'ts' if st=='ap' else 'ap'}.pkl"):S=S+pickle.load(open(B+f"out12/old/ps/{'ts' if st=='ap' else 'ap'}.pkl",'rb'))
    full=collections.defaultdict(set);bs=collections.defaultdict(set)
    for k,g in enumerate(og):
        a=j0(re.sub(r'[-.]',' ',g[2]));b=j0(base(g[2]))
        if len(a)>3:full[a].add(k)
        if len(b)>3:bs[b].add(k)
    HF=collections.defaultdict(list);HB=collections.defaultdict(list)
    for x,y,n in S:
        t=nz(n).split()[:16];seen=set()
        for i in range(len(t)):
            for L in(1,2,3):
                if i+L<=len(t):
                    q=''.join(t[i:i+L])
                    if q in seen:continue
                    seen.add(q)
                    if q in full:
                        for k in full[q]:HF[k].append((x,y))
                    if q in bs:
                        for k in bs[q]:HB[k].append((x,y))
    ras=lambda p:((np.array([q[0] for q in p])-o['x0'])/o['r'],(o['y1']-np.array([q[1] for q in p]))/o['r'])
    ys,xs=np.nonzero(O>=0);v=O[ys,xs];c=np.maximum(np.bincount(v,minlength=len(og)),1);cx=np.bincount(v,xs,minlength=len(og))/c;cy=np.bincount(v,ys,minlength=len(og))/c;pp=np.bincount(v,P[ys,xs],minlength=len(og))
    # today's seats of the same name, by people
    M=o['M'];ym,xm=np.nonzero(P>0);mv=M[ym,xm];pw=P[ym,xm];ok=mv>=0;m1=np.bincount(mv[ok],pw[ok],minlength=len(ids))+1e-9;mx=np.bincount(mv[ok],pw[ok]*xm[ok],minlength=len(ids))/m1;my=np.bincount(mv[ok],pw[ok]*ym[ok],minlength=len(ids))/m1
    NOW=pickle.load(open(B+'out12/old/nownames.pkl','rb'));nb=collections.defaultdict(list);nf=collections.defaultdict(list)
    for a,i in enumerate(ids):
        n=NOW.get(i,'');nb[j0(base(n))].append(a);nf[j0(re.sub(r'[-.]',' ',n))].append(a)
    U=pickle.load(open(B+f'out12/rd/{st}_u.pkl','rb'))['u'];T=U[U.tv.values>='800000'];tn=collections.defaultdict(list)
    for n,x,y in zip(T.tv_name.values,T.x.values,T.y.values):tn[j0(re.sub(r'\s*\(.*','',str(n)))].append((x,y))
    V=U[U.tv.values<'800000'];vn=collections.defaultdict(list)
    for n,x,y in zip(V.tv_name.values,V.x.values,V.y.values):vn[j0(re.sub(r'\s*\(.*','',str(n)))].append((x,y))
    R=[]
    for k,g in enumerate(og):
        d=dict(k=k,no=g[1],name=g[2],people=float(pp[k]),cx=float(o['x0']+cx[k]*o['r']),cy=float(o['y1']-cy[k]*o['r']),rad=float(np.sqrt(c[k]/np.pi)*km*np.sqrt(cl)))
        for nm,H in(('sf',HF),('sb',HB)):
            p=H.get(k,[])
            if len(p)<2:continue
            X,Y=ras(p);near=np.hypot((X-cx[k])*cl,Y-cy[k])*km<max(35,2.5*d['rad']);X,Y=X[near],Y[near]
            if len(X)<2:continue
            Q=np.c_[X*cl*km,Y*km];t=cKDTree(Q);cnt=np.array([len(z) for z in t.query_ball_point(Q,2.5)]);i=int(np.argmax(cnt));z=t.query_ball_point(Q[i],2.5);mx_=np.median(X[z]);my_=np.median(Y[z]);xi,yi=X[z].astype(int).clip(0,w-1),Y[z].astype(int).clip(0,h-1)
            d[nm]=(float(o['x0']+mx_*o['r']),float(o['y1']-my_*o['r']),len(z),len(X),float(np.mean(O[yi,xi]==k)))
        for nm,N_,q in(('nf',nf,j0(re.sub(r'[-.]',' ',g[2]))),('nb',nb,j0(base(g[2])))):
            a=[a for a in N_.get(q,[]) if np.hypot((mx[a]-cx[k])*cl,my[a]-cy[k])*km<max(45,2.5*d['rad'])] if q else []
            if a:d[nm]=[(ids[z],float(o['x0']+mx[z]*o['r']),float(o['y1']-my[z]*o['r']),float(Z[z,k]/max(Z[z].sum(),1)),float(Z[z,k]/max(pp[k],1))) for z in a]
        q=j0(base(g[2]));t=[(x,y) for x,y in tn.get(q,[]) if np.hypot((x-d['cx'])*cl,y-d['cy'])*111.2<max(35,2.5*d['rad'])]
        if t:
            x,y=min(t,key=lambda z:np.hypot((z[0]-d['cx'])*cl,z[1]-d['cy']));xi,yi=int((x-o['x0'])/o['r']),int((o['y1']-y)/o['r']);d['tn']=(x,y,bool(0<=xi<w and 0<=yi<h and O[yi,xi]==k))
        fq=j0(re.sub(r'[-.]',' ',g[2]));t=[(x,y) for x,y in vn.get(fq,[]) if np.hypot((x-d['cx'])*cl,y-d['cy'])*111.2<max(30,2.2*d['rad'])]
        if len(t)==1 and len(fq)>4:d['vn']=t[0]
        R.append(d)
    return st,R
if __name__=='__main__':
    t0=time.time();from old3 import CODE
    if not os.path.exists(B+'out12/old/ps/up.pkl'):split()
    if not os.path.exists(B+'out12/old/nownames.pkl'):pickle.dump({f"{x['st']}-{x['no']}":x['name'] for x in pickle.load(open(B+'out/s3.pkl','rb'))[1]},open(B+'out12/old/nownames.pkl','wb'))
    with Pool(4) as p:R=dict(p.imap_unordered(one,sorted(CODE,key=lambda s:-os.path.getsize(B+f'out12/old/{s}_o.pkl')),chunksize=1))
    pickle.dump(R,open(B+'out12/old/anc.pkl','wb'));n=collections.Counter()
    for st,L in R.items():
        for d in L:
            for q in('sf','sb','nf','nb','tn','vn'):n[q]+=q in d
            n['all']+=1
    print(n,round(time.time()-t0),'s')
