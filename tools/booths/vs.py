# Vidhan Sabha elections in the SAGE dataset → raw/<state><year>v.pkl. every seat carries its number
import pyarrow.parquet as pq,sys,pickle,numpy as np,json,os,re,collections
B='work/booth/';sys.path[:0]=[B,B+'../b14/']
from sc import SC
import mt,off
COL=['NAME1','NAME2','NAME3','NAME3_b','NAME3_c','party','candidate','votes','special_type_b','polygon_id']
for a in sys.argv[1:]:
    st,Y=a[:2],int(a[2:]);d=pq.read_table(B+f'sage/SAGE_India_{Y}.parquet',columns=COL,filters=[('NAME1','in',[k for k,v in SC.items() if v==st])]).to_pandas()
    d['no']=d.special_type_b.fillna('').str.extract(r'^\s*(\d+)')[0];print(a,'rows',len(d),'without number',int(d.no.isna().sum()),d[d.no.isna()].NAME2.unique()[:5]);d['key']=d.NAME3.fillna('')+'|'+d.polygon_id.fillna(-1).astype('int64').astype(str)
    S=[];mp={};bad=tot=0;pct=[]
    for no,g in d[d.no.notna()].groupby('no',sort=False):
        ac=int(no);i=f'{st}-{ac}';ck=list(dict.fromkeys(zip(g.candidate.fillna(''),g.party.fillna(''))));ci={c:k for k,c in enumerate(ck)};bk=g.drop_duplicates('key');bi={k:j for j,k in enumerate(bk.key)}
        v=np.zeros((len(bk),len(ck)));np.add.at(v,([bi[k] for k in g.key],[ci[x] for x in zip(g.candidate.fillna(''),g.party.fillna(''))]),g.votes.fillna(0).to_numpy())
        ok=(v==np.floor(v)).all(1)&(v>=0).all(1);bad+=int((~ok).sum());tot+=len(ok);nm=re.sub(r'^\s*\d+\s*','',g.special_type_b.iloc[0]) if st=='as' else mt.NM.get(i,g.NAME2.iloc[0]);n=f'{nm}|{ac}'
        s=lambda x:x if isinstance(x,str) else None
        S.append(dict(n=n,c=ck,b=[(p,s(x),s(y),None,None,None) for p,x,y,o in zip(bk.NAME3,bk.NAME3_b,bk.NAME3_c,ok) if o],v=v[ok].astype(np.int32),dup=0,bad=int((~ok).sum()),t='x'))
        mp[f'{Y}v|{st}|{n}']=dict(ac=None if st=='as' else i,pc=None if st=='as' else f'{st}-ls-{mt.LS[i]}')
        o=off.AE.get((mt.STN[st],Y,ac,'0'));T=v[ok].sum(0)
        if o:
            of=[c for c in o if c[1]!='NOTA'];pct.append((round(sum(T)/max(1,sum(c[2] for c in of)),2),ac))
    pickle.dump(S,open(B+f'raw/{st}{Y}v.pkl','wb'),4);f=B+'map2_b14v.json';M=json.load(open(f)) if os.path.exists(f) else {};M.update(mp);json.dump(M,open(f,'w'))
    pct.sort();print('   seats',len(S),'booths',tot,'unreadable',bad,'votes',sum(int(x['v'].sum()) for x in S),'share of the official count, lowest',pct[:12],'highest',pct[-6:],'median',pct[len(pct)//2] if pct else '')
