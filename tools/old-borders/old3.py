# old3.py : the seats before the last redrawing, with their winners and with the people they gave to today's seats -> site/data/old/<st>.json
import pickle,sys,os,json,collections,numpy as np,shapely,scipy.sparse as sp,re
from multiprocessing import Pool
B='./';sys.path.insert(0,B)
import pkarc
from fam import fam
OUT='./site/data/old/';os.makedirs(OUT,exist_ok=True)
CODE=dict(ap='S01',ts='S01',**{'as':'S03'},br='S04',ga='S05',gj='S06',hr='S07',hp='S08',jk='S09',ka='S10',kl='S11',mp='S12',mh='S13',ml='S15',mz='S16',od='S18',pb='S19',rj='S20',sk='S21',tn='S22',tr='S23',up='S24',wb='S25',cg='S26',uk='S28',dl='U05',py='U07')
def names():
    import importlib.util
    sys.argv=['x',B[:-1]];sp_=importlib.util.spec_from_file_location('b4','../tools/seats/b4.py');b4=importlib.util.module_from_spec(sp_);sys.modules['b4']=b4;sp_.loader.exec_module(b4);return b4
def shares(st):
    import rd2,pandas as pd,relab
    o=pickle.load(open(B+f'out12/old/{st}_o.pkl','rb'));O=o['O'].astype(np.int32);M=o['M'].astype(np.int32);h,w=O.shape;ids=o['ids'];n=len(o['og']);D=pickle.load(open(B+f'out12/rd/{st}_u.pkl','rb'));U=D['u'];N=len(U);lm=np.unpackbits(o['lm'])[:h*w].reshape(h,w)>0
    PT=pickle.load(open(B+'out12/pt13.pkl','rb'));C=pd.read_pickle(B+'out/cen.pkl');C=C[~C.index.duplicated()] if C.index.name=='tv' or 'tv' not in C else C.drop_duplicates('tv').set_index('tv');K=C.kp.fillna(0).to_dict();K.update(relab.PEOPLE)
    g=shapely.make_valid(np.array(U.g.values,dtype=object));R=rd2.ras(g,np.arange(N),o['x0'],o['y1'],o['r'],w,h);v=(R>=0)&(O>=0)&lm;m=len(ids)
    key=(np.where(M<0,m,M)[v].astype(np.int64)*(n))+O[v];T=sp.coo_matrix((np.ones(int(v.sum())),(R[v],key)),shape=(N,(m+1)*n)).tocsr()   # cells of each place by today's seat and old seat
    S=D['s'];st_=collections.defaultdict(collections.Counter);ix={i:k for k,i in enumerate(ids)}
    if len(S):
        x=((S.x.values-o['x0'])/o['r']).astype(int);y=((o['y1']-S.y.values)/o['r']).astype(int);ok=(x>=0)&(y>=0)&(x<w)&(y<h);xx,yy=np.clip(x,0,w-1),np.clip(y,0,h-1);u_=np.where(ok,R[yy,xx],-1);m_=np.where(ok,M[yy,xx],-1);o_=np.where(ok,O[yy,xx],-1)
        for a,b,c in zip(u_,m_,o_):
            if a>=0 and b>=0 and c>=0:st_[a,b][c]+=1
    tv,_=relab.codes(st,U.tv.values,U.x.values,U.y.values);Z=np.zeros((m,n));lost=0;rows=collections.defaultdict(list)
    for u in range(N):rows[tv[u]].append(u)
    for q,us in rows.items():
        k=K.get(q,0)
        if not k:continue
        for i,wt in PT.get(q,[]):
            b=ix.get(i)
            if b is None:continue
            c=collections.Counter()
            for u in us:
                if q>='800000' or k>9000:
                    s=st_.get((u,b))
                    if s and sum(s.values())>=3:
                        for a,z in s.items():c[a]+=z
            if not c:
                for u in us:
                    a,e=T.indptr[u],T.indptr[u+1];kk=T.indices[a:e];dd=T.data[a:e];f=kk//n==b
                    if not f.any():f=np.ones(len(kk),bool)
                    for x_,z in zip(kk[f]%n,dd[f]):c[int(x_)]+=z
                if not c:
                    u=us[0];x_,y_=int((U.x.values[u]-o['x0'])/o['r']),int((o['y1']-U.y.values[u])/o['r'])
                    if 0<=x_<w and 0<=y_<h and O[y_,x_]>=0:c[int(O[y_,x_])]=1
                if c and k<9000 and q<'800000':c=collections.Counter(dict([c.most_common(1)[0]]))
            t=sum(c.values())
            if not t:lost+=k*wt;continue
            for a,z in c.items():Z[b,a]+=k*wt*z/t
    a=np.bincount(M[(M>=0)&(M<m)&(O>=0)&lm]*n+O[(M>=0)&(M<m)&(O>=0)&lm],minlength=m*n).reshape(m,n).astype(float)
    for b in range(m):
        if Z[b].sum()<500:Z[b]=a[b]/max(a[b].sum(),1)*1e-6   # nobody counted there: by land
    return Z,a,ids,lost
def shares2(st):
    # people by cell (oldbal.py) summed by today's seat and old seat
    o=pickle.load(open(B+f'out12/old/{st}_o.pkl','rb'));O=o['O'].astype(np.int64);M=o['M'].astype(np.int64);h,w=O.shape;ids=o['ids'];n=len(o['og']);m=len(ids);P=np.load(B+f'out12/old/{st}_p.npy');lm=np.unpackbits(o['lm'])[:h*w].reshape(h,w)>0
    v=(M>=0)&(M<m)&(O>=0);k=M[v]*n+O[v];Z=np.bincount(k,P[v].astype(float),minlength=m*n).reshape(m,n);a=np.bincount(k,minlength=m*n).reshape(m,n).astype(float);lost=float(P[~v].sum())
    for b in range(m):
        if Z[b].sum()<500:Z[b]=a[b]/max(a[b].sum(),1)*1e-6
    return Z,a,ids,lost
def mg(x):
    c=x['c'];return 100.*(c[0][2]-c[1][2])/x['vv'] if len(c)>1 and x.get('vv') else (100. if len(c)==1 else None)
XN={'Shangus':'Shawngas','Billawar':'Bhillawar','Idgah':'Eidgah','Dooru':'Doru','Rafiabad':'Refibad','Tlabung':'Demagiri','Amira Kadal':'Amirakadal','Chadoora':'Chadura','Bhaderwah':'Bhadarwah'}
def fixal(st,AL,BY):          # elections before the seats of 1996 (Jammu and Kashmir) and 1987 (Mizoram): the seats of the same name
    from same12 import same
    if st not in('jk','mz'):return
    r=max((k for k in AL if k[1]<=2008),key=lambda k:k[1]);nm={no:BY[r][j]['name'] for no,j in AL[r][0].items() if j in BY[r]}
    for k,v in AL.items():
        if v[1]!='order':continue
        if st=='jk':v[0].pop(23,None)
        got=set(v[0].values());add=[]
        for no,n in nm.items():
            if no in v[0]:continue
            c=[(max(same(n,x['name']),same(XN.get(n,n),x['name'])),j) for j,x in BY[k].items() if j not in got];c=max(c,default=(0,0))
            if c[0]>=.86:v[0][no]=c[1];got.add(c[1]);add.append((n,BY[k][c[1]]['name']))
        print(k,'by name',len(add),add)
def one(st):
    b4=names();c=CODE[st];Z,A,ids,lost=shares2(st);o=pickle.load(open(B+f'out12/old/{st}_o.pkl','rb'));og=o['og'];t=json.load(open(B+f'out12/old/{st}.topo.json'))
    AL=pickle.load(open(B+'out12/ali.pkl','rb')).get(c,{});CON=pickle.load(open(B+'out12/con12.pkl','rb'));BY=collections.defaultdict(dict);BE=collections.defaultdict(list)
    for x in CON:
        if not x['by']:BY[x['st'],x['y'],x['a']][x['no']]=x
        else:BE[x['st'],x['a']].append(x)
    fixal(st,AL,BY)
    import shapefile
    f=B+('dl12/jk/S09_AC.shp' if st=='jk' else 'dl/skthewimp__india-constituency-maps/pre2008/assembly/india_assembly.shp');TY={};PC={}
    for r in shapefile.Reader(f,encoding='latin1').iterRecords():
        if r['ST_CODE']==c:TY[int(r['AC_NO'])]=r['AC_TYPE'];PC[int(r['AC_NO'])]=(int(r['PC_NO']),r['PC_NAME'])
    rom=lambda s:re.sub(r'(?<=[\s-])(Ii|Iii|Iv|Vi|Vii|Viii|Ix)\b',lambda m:m[0].upper(),s)
    H=collections.defaultdict(list);NM=collections.defaultdict(collections.Counter);last={};ty={}
    for (s_,y,a),v in sorted(AL.items(),key=lambda e:(e[0][1],e[0][2] or 0)):
        inv={j:k for k,j in v[0].items()}
        for no,j in v[0].items():
            x=BY[s_,y,a].get(j)
            if not x or not x['c']:continue
            H[no].append((y,x.get('m') or 0,fam(x['c'][0][1],y,st),mg(x)));NM[no][x['name']]+=1;last[x['name']]=max(last.get(x['name'],0),y);ty[no]=x['ty']
            if y>=1996 or st!='jk':pass
            else:NM[no][x['name']]-=1
        for x in BE.get((s_,a),[]):
            no=inv.get(x['no'])
            if no is not None and x['c'] and b4.sim(b4.N(x['name']),b4.N(BY[s_,y,a][x['no']]['name']))>.6:H[no].append((x['y'],x.get('m') or 0,fam(x['c'][0][1],x['y'],st),mg(x)))
    P=[];pi={}
    def pid(p):
        if p not in pi:pi[p]=len(P);P.append(p)
        return pi[p]
    G=t['objects']['o']['geometries'];GE=[];nohist=[]
    for q in G:
        k=q['properties']['k'];_,no,nm=og[k];n_=rom(max(NM[no],key=lambda v:(NM[no][v],last[v]))) if NM[no] else nm;h={};lm=None
        for y,m_,p,g_ in sorted(H[no],key=lambda e:e[:3]):h[y]=p;lm=g_ if g_ is not None else lm
        if not h:nohist.append((no,nm))
        w=ty.get(no) or TY.get(no) or 'GEN';w=w if w in('SC','ST') else 'GEN'
        GE.append(dict(type=q['type'],arcs=q.get('arcs'),properties=dict(i=no,n=n_,**({} if w=='GEN' else {'t':w}),c=PC.get(no,(0,''))[0],p=int(round(float(Z[:,k].sum())/100)*100),m=round(float(lm),1) if lm else None,h=[v for y in sorted(h) for v in(y-1900,pid(h[y]))])))
    X=[];ra=Z.sum(1,keepdims=True);rb=Z.sum(0,keepdims=True)
    for b in range(len(ids)):
        if ids[b].endswith('-900'):continue
        for a in np.argsort(-Z[b]):
            p,q=Z[b,a]/max(ra[b,0],1e-12),Z[b,a]/max(rb[0,a],1e-12)
            if p>=.03 or q>=.05:X+=[int(ids[b].split('-')[1]),int(og[a][1]),max(1,round(100*float(p))),max(1,round(100*float(q)))]
    LN={}
    for no,(pc_,nm) in PC.items():LN.setdefault(pc_,nm)
    d=dict(type='Topology',transform=t['transform'],arcs=pkarc.pack(t['arcs']),objects=dict(o=dict(type='GeometryCollection',geometries=GE)),p=P,x=X,l=LN)
    json.dump(d,open(B+f'out12/old/{st}.json','w'),separators=(',',':'),ensure_ascii=False);pickle.dump((Z,A,ids,og),open(B+f'out12/old/{st}_z.pkl','wb'))
    y0=collections.Counter(y for no in H for y,*_ in H[no]);return st,'seats',len(G),'bytes',os.path.getsize(B+f'out12/old/{st}.json'),'people without old seat',round(lost),'pairs',len(X)//4,'no results',nohist[:5],len(nohist),'years',{y:v for y,v in sorted(y0.items()) if v>len(G)*.3}
if __name__=='__main__':
    S=sys.argv[1:] or sorted(CODE)
    with Pool(int(os.environ.get('NP','3')),maxtasksperchild=1) as p:
        for x in p.imap_unordered(one,S,chunksize=1):print(*x,flush=True)
