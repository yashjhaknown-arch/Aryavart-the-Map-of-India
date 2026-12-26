# rebuild every district file that gives or gets places -> out/w13/<slug>.gz , out/key13/<slug>.pkl
import sys,os,time
B='.';ARG=sys.argv[1:];sys.argv=['../tools/villages/w4.py',B,'./site']
exec(open('../tools/villages/w4.py').read().split("if __name__=='__main__':")[0].replace('/out/w/','/out/w13/'))
MV=pickle.load(open(B+'/out12/moves.pkl','rb'));K=pickle.load(open(B+'/out/key.pkl','rb'));TO=collections.defaultdict(dict)
for tv,a,b in MV:TO[a][tv]=b
IN=collections.defaultdict(list)
for tv,a,b in MV:IN[b].append((tv,a))
rd=lambda s:json.loads(gzip.open(f'{B}/out/w/{s}.gz').read())
def deco(t):
    sc=np.array(t['transform']['scale']);tr=np.array(t['transform']['translate']);A=[np.cumsum(np.array(q),0)*sc+tr for q in t['arcs']]
    def ring(r):
        o=[A[i] if i>=0 else A[~i][::-1] for i in r];return np.vstack([o[0]]+[x[1:] for x in o[1:]])
    def g_(g):
        if not g.get('type'):return None
        P=g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']];o=[]
        for p in P:
            R=[ring(r) for r in p];R=[r for r in R if len(r)>3]
            if R:o.append(shapely.Polygon(R[0],R[1:]))
        return shapely.make_valid(shapely.multipolygons(o)) if o else None
    return [g_(g) for g in t['objects']['v']['geometries']]
def poly(g):
    if g is None:return None
    P=[p for p in shapely.get_parts(g) if p.geom_type in('Polygon','MultiPolygon')];return shapely.union_all(P) if P else None
def upbr(s):   # UP and Bihar: the records of the file stay as they are, places move with council, town and ward records
    src=[(s,None)]+[(a,{tv for tv,x in IN[s] if x==a}) for a in sorted({a for _,a in IN[s]})];F=[];tvs=[];G=[];gc=[];BL=[];U_=[];W_=[];D=None;st=collections.Counter()
    for a,only in src:
        t=rd(a);d=t['d'];V=t['objects']['v']['geometries'];tv,gk=K[a];P=deco(t);gk=list(gk)+[None]*(len(d['g'])-len(gk));at={};gi={};dup={q for q,n in collections.Counter(tv).items() if n>1}
        if only is None:
            D=d;BL=list(d['b']);use=[i for i,q in enumerate(tv) if q not in TO[a]];had={g['properties']['g'] for g in V if g['properties'].get('g') is not None};now={V[i]['properties']['g'] for i in use if V[i]['properties'].get('g') is not None}
            for j,g in enumerate(d['g']):
                if j in had and j not in now:st['rows out']+=1;continue
                gi[j]=len(G);G.append(g);gc.append(gk[j])
        else:use=[i for i,q in enumerate(tv) if q in only]
        for i in use:
            p=dict(V[i]['properties']);j=p.get('g');g=OG.get(tv[i]) if tv[i] not in dup else None;own=poly(P[i])
            if g is not None and own is not None and own.area>0:
                x=shapely.intersection(shapely.make_valid(g),own).area
                if x<.5*max(own.area,g.area):g=None;st['own shape']+=1
            if g is None:g=own
            if j is not None:
                if j not in gi:
                    c=gk[j];k=next((n for n,x in enumerate(gc) if x and x==c and c not in('0','nan')),None)
                    if k is None:
                        r=json.loads(json.dumps(d['g'][j]));b=d['b'][r[2]] if r[2] is not None and r[2]<len(d['b']) else ''
                        if b not in BL:BL.append(b)
                        r[2]=BL.index(b);k=len(G);G.append(r);gc.append(c);st['rows in']+=1
                    gi[j]=k
                p['g']=gi[j]
            at[i]=len(F);F.append((p,g));tvs.append(tv[i])
        for u in d['u']:
            if u.get('t') is None or u['t']<0:
                if only is None:U_.append(u)
            elif u['t'] in at:U_.append({**u,'t':at[u['t']],**({} if only is None else {'from':d['n']})})
        for w in d['w']:
            if w.get('t') is None or w['t']<0:
                if only is None:W_.append(w)
            elif w['t'] in at:W_.append({**w,'t':at[w['t']]})
    # blocks that lost all their councils
    was={g[2] for g in D['g']};nu={g[2] for g in G};names={o[1] for o in D['o']};keep=[i for i,b in enumerate(BL) if i in nu or b in names or i<len(D['b']) and i not in was];ni={b:i for i,b in enumerate(keep)}
    for g in G:g[2]=ni[g[2]]
    BL=[BL[i] for i in keep];FT=[dict(type='Feature',properties=p,geometry=mapping(g) if g is not None else None) for p,g in F]
    for i,f in enumerate(FT):f['properties']['_']=i
    t=topo(s,dict(type='FeatureCollection',features=FT));V=t['objects']['v']['geometries']
    if len(V)!=len(FT):print('LOST',s,len(FT),len(V))
    assert [g['properties'].pop('_') for g in V]==list(range(len(V)))
    t['d']=dict(n=D['n'],s=D['s'],b=BL,g=G,u=U_,o=D['o'],w=W_);return save(s,t,{}),(tvs,gc),dict(st)
def rest(s):
    idx=NT[s];g=M.loc[idx][C0];d=json.loads(gzip.open(f'{B}/out/w/{s}.gz').read())['d'];r=new((s,s[:2],d['n'],g))
    t=json.loads(gzip.open(f'{B}/out/w13/{s}.gz').read());V=t['objects']['v']['geometries'];q=M.loc[idx].drop_duplicates('tv');tv=q.tv.tolist();gp=q[['gp','gp2']].values;assert len(tv)==len(V),(s,len(tv),len(V))
    C=[collections.Counter() for _ in t['d']['g']]
    for x,y in zip(V,gp):
        k=x['properties'].get('g')
        if k is not None:
            for i,c in enumerate(y):
                if c and c not in('nan','None'):C[k][c]+=2-i
    return r,(tv,[c.most_common(1)[0][0] if c else None for c in C]),{}
def go(s):
    try:
        r,k,st=(upbr if s[:2] in('up','br') else rest)(s);pickle.dump((r[1],k),open(f'{B}/out/key13/{s}.pkl','wb'));return s,len(k[0]),r[2],st,r[3],r[4]
    except Exception as e:
        import traceback;return s,0,0,{'ERR':traceback.format_exc()[-700:]},[],0
if __name__=='__main__':
    os.makedirs(B+'/out/key13',exist_ok=True);T=time.time();M=pd.read_pickle(B+'/out/w1.pkl');W=pickle.load(open(B+'/out/w2.pkl','rb'));CW,GW=pickle.load(open(B+'/out/w3.pkl','rb'));WIN={}
    for (b,y),v in GW.items():
        c={'Greater Mumbai':'802794','Chennai':'803339','Coimbatore':'803984','Kolkata':'801742','Chandigarh':'800286','Bhubaneswar Municipal Corporation':'801859','Bhopal':'802312','Delhi':'800441'}.get(b)
        if c:WIN[c]=(y,v)
    C0=['tv','tv_name','vilname','t_pop2011','gp','gp2','gp_name','GP_NAME','block_name','sdtname','g'];tag=dict(pickle.load(open(B+'/out/tag.pkl','rb')));TVA=M.tv.to_dict();NT={s:[i for i in x if TVA[i] not in TO[s]] for s,x in tag.items()};miss=[]
    byt={}
    for a in TO:
        if a in tag:
            for i in tag[a]:
                q=TVA[i]
                if q in TO[a]:NT[TO[a][q]].append(i);byt[q,a]=1
    miss=[(q,a) for a in TO if a in tag for q in TO[a] if (q,a) not in byt];NT={s:sorted(x) for s,x in NT.items()};print('not found',miss[:5],'cross-state',[(q,a,b) for q,a,b in MV if a[:2]!=b[:2]][:9],round(time.time()-T),flush=True)
    U1=M[M.st.isin(['up','br'])].drop_duplicates('tv');OG=dict(zip(U1.tv,U1.g));pickle.dump(NT,open(B+'/out/tag13.pkl','wb'))
    S=sorted(set(TO)|set(IN));S=[s for s in S if s not in('',None)]
    if ARG:S=[s for s in S if s in ARG or s[:2] in ARG]
    S.sort(key=lambda s:-len(K[s][0]));n=0;print(len(S),'districts',flush=True);old=0;nw=0
    with Pool(4) as p:
        for i,(s,v,z,st,bad,e) in enumerate(p.imap_unordered(go,S,chunksize=1)):
            n+=v;nw+=z;old+=os.path.getsize(f'{B}/out/w/{s}.gz')
            if 'ERR' in st or bad or len(S)<9:print(s,v,z,os.path.getsize(f'{B}/out/w/{s}.gz'),st,bad,e,flush=True)
            elif i%100==0:print(i,s,round(time.time()-T),flush=True)
    print('places',n,'before',sum(len(K[s][0]) for s in S),'bytes',nw,old,round(time.time()-T))
