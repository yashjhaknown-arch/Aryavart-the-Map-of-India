# the same for the districts that could not be read the first time -> au/wg2.pkl
import json,pickle,re,subprocess,time,urllib.parse,sys,collections as C,os
import pandas as pd
B='./'
src=open('../tools/census/wg.py').read();exec(src[src.index('def ask'):src.index('import os')])
F=[(g['properties']['i'],g['properties']['n']) for g in json.load(open('./site/data/local.json'))['objects']['d']['geometries']];N={i[2:]:n for i,n in F}
keep,G,out=pickle.load(open(B+'au/g3.pkl','rb'));inv={o[4] for o in out.values()}|{518,519}
key=pickle.load(open(B+'out/key13.pkl','rb'));di={v:s for s,(tv,_) in key.items() for v in tv}
AC,X,TT,FL=pickle.load(open(B+'out12/ac_m.pkl','rb'));X=X[~X.index.duplicated()]
R=pd.read_parquet(B+'shrug/pca.parquet',columns=['shrid2']);D=pd.Series(R.shrid2.str[6:9].astype(int).values,index=R.shrid2.str[-6:].values);D=D[~D.index.duplicated()].reindex(X.index)
S=C.defaultdict(C.Counter)
for v,q,p in zip(X.index,D,X.p):
    if q==q and int(q) not in inv and v in di:S[int(q)][di[v]]+=p
P=pd.read_csv(B+'shrug/pca11/pc11_pca_clean_pc11dist.csv').set_index('pc11_district_id').pc11_pca_tot_p
Q={q:[d for d,_ in c.most_common(3) if _>.08*P[q]] for q,c in S.items()};print(len(Q))
old={'Warangal district','Bardhaman district','Jaintia Hills district','Thane district','Tirap district','Lohit district','Karbi Anglong district','Kancheepuram district','Vellore district','Tirunelveli district','Viluppuram district'}
L=sorted({N[d]+' district' for v in Q.values() for d in v}|old);pages={}
if os.path.exists(B+'au/wg2.pkl'):pages=pickle.load(open(B+'au/wg2.pkl','rb'))[1]
L=[t for t in L if t not in pages];print('to ask',len(L))
for k in range(0,len(L),50):
    for tr in range(4):
        try:j=ask(L[k:k+50]);break
        except Exception:print('told to wait',flush=True);time.sleep(60)
    else:break
    q=j['query'];mv={x['from']:x['to'] for x in q.get('normalized',[])+q.get('redirects',[])};pg={p['title']:(p['revisions'][0]['slots']['main']['content'] if 'revisions' in p else None) for p in q['pages']}
    for t in L[k:k+50]:
        u=t
        for _ in range(3):u=mv.get(u,u)
        if pg.get(u) or u in pg:pages[t]=(u,pg.get(u))
    print(k,len(pg),flush=True);pickle.dump((Q,pages),open(B+'au/wg2.pkl','wb'));time.sleep(25)
pickle.dump((Q,pages),open(B+'au/wg2.pkl','wb'));print('done',len(pages))
